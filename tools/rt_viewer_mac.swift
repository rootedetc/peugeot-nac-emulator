import AppKit

let app = NSApplication.shared
app.setActivationPolicy(.regular)
let scale = max(1, Int(CommandLine.arguments.dropFirst().first ?? "1") ?? 1)
let testInput = ProcessInfo.processInfo.environment["NAC_VIEWER_TEST_INPUT"] == "1"
let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 520, height: 270),
                      styleMask: [.titled, .closable, .miniaturizable, .resizable],
                      backing: .buffered, defer: false)
window.title = "NAC real-time emulation (QEMU sabrelite)"
window.contentMinSize = NSSize(width: 240, height: 120)
window.center()
window.acceptsMouseMovedEvents = true

// Keep this formula identical to tools/input_coords.py content_rect().  The
// integer content rectangle is the single source of truth for both drawing and
// pointer mapping, so a resize/letterbox can never shift clicks by a pixel.
func contentRect(viewWidth: Int, viewHeight: Int, imageWidth: Int, imageHeight: Int)
    -> (x: Int, y: Int, width: Int, height: Int) {
    guard viewWidth > 0, viewHeight > 0, imageWidth > 0, imageHeight > 0 else {
        return (0, 0, max(1, viewWidth), max(1, viewHeight))
    }
    let cw: Int
    let ch: Int
    if viewWidth * imageHeight <= viewHeight * imageWidth {
        cw = viewWidth
        ch = max(1, cw * imageHeight / imageWidth)
    } else {
        ch = viewHeight
        cw = max(1, ch * imageWidth / imageHeight)
    }
    return ((viewWidth - cw) / 2, (viewHeight - ch) / 2, cw, ch)
}

func appendWord(_ value: Int, to packet: inout Data) {
    var word = UInt32(clamping: value).littleEndian
    withUnsafeBytes(of: &word) { packet.append(contentsOf: $0) }
}

final class Display: NSView {
    var image: CGImage?
    var message = "Waiting for guest — no frame received"
    var held = false
    override var isFlipped: Bool { true }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }

    private var imageSize: (width: Int, height: Int) {
        (max(1, Int(bounds.width)), max(1, Int(bounds.height) - 25))
    }

    override func draw(_ dirtyRect: NSRect) {
        NSColor.black.setFill()
        bounds.fill()
        let area = imageSize
        if let image = image, let context = NSGraphicsContext.current?.cgContext {
            let rect = contentRect(viewWidth: area.width, viewHeight: area.height,
                                   imageWidth: image.width, imageHeight: image.height)
            context.saveGState()
            // The explicit flip keeps the CGImage upright in this top-left
            // origin view; convert the top-down content rect back through it.
            context.translateBy(x: 0, y: CGFloat(area.height))
            context.scaleBy(x: 1, y: -1)
            context.interpolationQuality = .none
            context.draw(image, in: CGRect(x: CGFloat(rect.x),
                                           y: CGFloat(area.height - rect.y - rect.height),
                                           width: CGFloat(rect.width),
                                           height: CGFloat(rect.height)))
            context.restoreGState()
        }
        (message as NSString).draw(at: CGPoint(x: 8, y: CGFloat(area.height) + 4),
                                   withAttributes: [.foregroundColor: NSColor.white, .font: NSFont.systemFont(ofSize: 12)])
    }

    func pointer(_ event: NSEvent, _ kind: UInt8) {
        guard let image = image else { return }
        let p = convert(event.locationInWindow, from: nil)
        let area = imageSize
        let insideView = p.x >= 0 && p.y >= 0
            && p.x < CGFloat(area.width) && p.y < CGFloat(area.height)
        if kind == 1 { guard insideView else { return }; held = true }
        if kind == 2 { guard held else { return }; held = false }
        if kind == 0 {
            // The synthetic regression hook must not pick up the operator's
            // real pointer crossing the window. Real sessions still forward
            // hover moves inside the frame.
            if testInput { return }
            if !insideView && !held { return }
        }
        let x = max(0, min(area.width - 1, Int(p.x)))
        let y = max(0, min(area.height - 1, Int(p.y)))
        // NACV: kind, view-local x/y, view size, displayed image size. The
        // Python transport maps this to guest pixels; a guest never sees it.
        var packet = Data([78, 65, 67, 86, kind])
        appendWord(x, to: &packet)
        appendWord(y, to: &packet)
        appendWord(area.width, to: &packet)
        appendWord(area.height, to: &packet)
        appendWord(image.width, to: &packet)
        appendWord(image.height, to: &packet)
        try? FileHandle.standardOutput.write(contentsOf: packet)
    }
    override func mouseDown(with event: NSEvent) { pointer(event, 1) }
    override func mouseUp(with event: NSEvent) { pointer(event, 2) }
    override func mouseMoved(with event: NSEvent) { pointer(event, 0) }
    override func mouseDragged(with event: NSEvent) { pointer(event, 0) }
}
let display = Display()
window.contentView = display
final class Delegate: NSObject, NSWindowDelegate {
    func windowWillClose(_ notification: Notification) { NSApplication.shared.terminate(nil) }
}
let delegate = Delegate()
window.delegate = delegate
func foreground() {
    window.makeKeyAndOrderFront(nil)
    if #available(macOS 14.0, *) { app.activate() }
    else { app.activate(ignoringOtherApps: true) }
}
foreground()

// Opt-in regression hook: after the first frame, optionally resize the window
// and synthesize real NSWindow mouseDown/mouseUp pairs at known view-local
// points. This exercises the whole viewer -> mapping -> guest socket path
// without HID/Accessibility or Stage Manager interference.
func parseTestSize(_ spec: String) -> NSSize? {
    let parts = spec.lowercased().split(separator: "x")
    guard parts.count == 2, let w = Double(parts[0]), let h = Double(parts[1]),
          w >= 1, h >= 1 else { return nil }
    return NSSize(width: w, height: h)
}

func parseTestClicks(_ spec: String) -> [NSPoint] {
    var points: [NSPoint] = []
    for item in spec.split(separator: ";") {
        let xy = item.split(separator: ",")
        guard xy.count == 2, let x = Double(xy[0]), let y = Double(xy[1]) else { continue }
        points.append(NSPoint(x: x, y: y))
    }
    return points
}

func postTestClick(at point: NSPoint) {
    let windowPoint = display.convert(point, to: nil)
    for type in [NSEvent.EventType.leftMouseDown, NSEvent.EventType.leftMouseUp] {
        if let event = NSEvent.mouseEvent(with: type, location: windowPoint, modifierFlags: [],
                                          timestamp: ProcessInfo.processInfo.systemUptime,
                                          windowNumber: window.windowNumber, context: nil,
                                          eventNumber: 1, clickCount: 1, pressure: 1) {
            window.postEvent(event, atStart: false)
        }
    }
}

func runTestClicks(_ points: [NSPoint], _ index: Int) {
    guard index < points.count else { return }
    postTestClick(at: points[index])
    DispatchQueue.main.asyncAfter(deadline: .now() + 0.15) {
        runTestClicks(points, index + 1)
    }
}

func startTestInput() {
    let env = ProcessInfo.processInfo.environment
    if let spec = env["NAC_VIEWER_TEST_RESIZE"], let size = parseTestSize(spec) {
        window.setContentSize(size)
        window.center()
        display.needsDisplay = true
        window.displayIfNeeded()
    }
    let clicks = parseTestClicks(env["NAC_VIEWER_TEST_CLICKS"] ?? "")
    let points = clicks.isEmpty ? [NSPoint(x: 100, y: 100)] : clicks
    DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) {
        runTestClicks(points, 0)
    }
}

func readExactly(_ count: Int) throws -> Data? {
    var result = Data()
    while result.count < count {
        guard let part = try FileHandle.standardInput.read(upToCount: count - result.count), !part.isEmpty else { return nil }
        result.append(part)
    }
    return result
}
func word(_ data: Data, _ offset: Int) -> Int {
    (0..<4).reduce(0) { $0 | (Int(data[offset+$1]) << ($1*8)) }
}
DispatchQueue.global(qos: .userInteractive).async {
    defer { DispatchQueue.main.async { app.terminate(nil) } }
    while let header = try? readExactly(20) {
        guard Array(header.prefix(4)) == [78, 65, 67, 70] else { return }
        let w = word(header, 8), h = word(header, 12), n = word(header, 16)
        guard w > 0 && h > 0 && w <= 4096 && h <= 4096 && n == w*h*3,
              let rgb = try? readExactly(n) else { return }
        let black = !rgb.contains { $0 != 0 }
        // Quartz reliably accepts padded four-byte RGBx rows.
        var pixels = Data(count: w*h*4)
        pixels.withUnsafeMutableBytes { (dest: UnsafeMutableRawBufferPointer) in
            rgb.withUnsafeBytes { (src: UnsafeRawBufferPointer) in
                for i in 0..<(w*h) {
                    dest[4*i] = src[3*i]; dest[4*i+1] = src[3*i+1]; dest[4*i+2] = src[3*i+2]; dest[4*i+3] = 255
                }
            }
        }
        guard let provider = CGDataProvider(data: pixels as CFData),
              let image = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: w*4,
                    space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue),
                    provider: provider, decode: nil, shouldInterpolate: false, intent: .defaultIntent) else { return }
        // Backpressure the pipe rather than queueing old frames behind the UI.
        DispatchQueue.main.sync {
            let first = display.image == nil
            if first || display.image?.width != w || display.image?.height != h {
                window.setContentSize(NSSize(width: (w+scale-1)/scale, height: (h+scale-1)/scale+25))
                window.center()
            }
            display.image = image
            display.message = "Frame \(word(header, 4)) — \(w)×\(h)" + (black ? " — black frame received" : "")
            display.needsDisplay = true
            if first { foreground() }
            if first && testInput {
                // Resize/click only once the window has a frame to map against.
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.35) { startTestInput() }
            }
        }
    }
}
app.run()
