import AppKit
import ScreenCaptureKit
import ImageIO
import UniformTypeIdentifiers

_ = NSApplication.shared
_ = NSScreen.screens
Task { @MainActor in
    do {
        let items = try await SCShareableContent.excludingDesktopWindows(true, onScreenWindowsOnly: false)
        guard let window = items.windows.first(where: { $0.title?.hasPrefix("NAC real-time emulation") == true && $0.owningApplication?.applicationName == "NAC Viewer" }) else { throw NSError(domain: "NAC window not found", code: 1) }
        let filter = SCContentFilter(desktopIndependentWindow: window)
        let cfg = SCStreamConfiguration()
        cfg.width = Int(filter.contentRect.width * Double(filter.pointPixelScale))
        cfg.height = Int(filter.contentRect.height * Double(filter.pointPixelScale))
        print("Window \(window.windowID), capture \(cfg.width)x\(cfg.height)")
        let image = try await SCScreenshotManager.captureImage(contentFilter: filter, configuration: cfg)
        let url = URL(fileURLWithPath: "/tmp/nac-carousel-macos-window.png")
        let target = CGImageDestinationCreateWithURL(url as CFURL, UTType.png.identifier as CFString, 1, nil)!
        CGImageDestinationAddImage(target, image, nil)
        exit(CGImageDestinationFinalize(target) ? 0 : 1)
    } catch {
        print(error)
        exit(1)
    }
}
dispatchMain()
