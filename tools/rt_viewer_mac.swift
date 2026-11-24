import AppKit

let app = NSApplication.shared
app.setActivationPolicy(.regular)
let scale = max(1, Int(CommandLine.arguments.dropFirst().first ?? "1") ?? 1)
let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 520, height: 270),
                      styleMask: [.titled, .closable, .miniaturizable], backing: .buffered, defer: false)
window.title = "NAC real-time emulation (QEMU sabrelite)"
window.center()
window.acceptsMouseMovedEvents = true

final class Display: NSView {
    var image: CGImage?
    var message = "Waiting for guest — no frame received"
    var held = false
    override var isFlipped: Bool { true }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
    override func draw(_ dirtyRect: NSRect) {
        NSColor.black.setFill()
        bounds.fill()
        if let image = image, let context = NSGraphicsContext.current?.cgContext {
            context.saveGState()
            context.translateBy(x: 0, y: bounds.height - 25)
            context.scaleBy(x: 1, y: -1)
            context.interpolationQuality = .none
            context.draw(image, in: CGRect(x: 0, y: 0, width: bounds.width, height: bounds.height - 25))
            context.restoreGState()
        }
        (message as NSString).draw(at: CGPoint(x: 8, y: bounds.height - 21),
                                   withAttributes: [.foregroundColor: NSColor.white, .font: NSFont.systemFont(ofSize: 12)])
    }
    func pointer(_ event: NSEvent, _ kind: UInt8) {
        guard let image = image else { return }
        let p = convert(event.locationInWindow, from: nil)
        let h = bounds.height - 25
        let inside = p.x >= 0 && p.y >= 0 && p.x < bounds.width && p.y < h
        if kind == 1 { guard inside else { return }; held = true }
        if kind == 2 { guard held else { return }; held = false }
        if kind == 0 && !inside && !held { return }
        var x = UInt32(max(0, min(image.width - 1, Int(p.x * CGFloat(image.width) / bounds.width)))).littleEndian
        var y = UInt32(max(0, min(image.height - 1, Int(p.y * CGFloat(image.height) / h)))).littleEndian
        var packet = Data([78, 65, 67, 73, kind])
        withUnsafeBytes(of: &x) { packet.append(contentsOf: $0) }
        withUnsafeBytes(of: &y) { packet.append(contentsOf: $0) }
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

// Opt-in regression hook: synthesize a real NSWindow mouseDown/mouseUp pair
// after the first frame, so the whole viewer -> Python -> guest socket input
// path can be tested without HID/Accessibility or Stage Manager interference.
if ProcessInfo.processInfo.environment["NAC_VIEWER_TEST_INPUT"] == "1" {
    DispatchQueue.main.asyncAfter(deadline: .now() + 1.2) {
        let point = NSPoint(x: 100, y: 100)
        for type in [NSEvent.EventType.leftMouseDown, NSEvent.EventType.leftMouseUp] {
            if let event = NSEvent.mouseEvent(with: type, location: point, modifierFlags: [],
                                             timestamp: ProcessInfo.processInfo.systemUptime,
                                             windowNumber: window.windowNumber, context: nil,
                                             eventNumber: 1, clickCount: 1, pressure: 1) {
                window.postEvent(event, atStart: false)
            }
        }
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
        }
    }
}
app.run()
