import AppKit

// cta.swift <outDir> <icon.png> <name> <button> <buttonPressed>
// Two transparent 1080x1920 PNGs: cta-0.png (button white) and cta-1.png (button pressed, blue, with a tap ring),
// like the reference's "Follow -> Followed" pill.
let a = CommandLine.arguments
let outDir = a[1], icon = NSImage(contentsOfFile: a[2]), name = a[3], btn = a[4], btnDone = a[5]
let W: CGFloat = 1080, H: CGFloat = 1920
func font(_ s: CGFloat) -> NSFont { NSFont(name: "thmanyah sans", size: s) ?? .boldSystemFont(ofSize: s) }
func text(_ s: String, _ size: CGFloat, _ c: NSColor, bold: Bool = true) -> NSAttributedString {
    var at: [NSAttributedString.Key: Any] = [.font: font(size), .foregroundColor: c]
    if bold { at[.strokeColor] = c; at[.strokeWidth] = -5.0 }
    return NSAttributedString(string: s, attributes: at)
}
for state in 0...1 {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W), pixelsHigh: Int(H), bitsPerSample: 8, samplesPerPixel: 4,
                               hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState(); NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let pill = CGRect(x: 170, y: H * 0.22, width: 740, height: 130)
    NSColor.black.withAlphaComponent(0.78).setFill(); NSBezierPath(roundedRect: pill, xRadius: 65, yRadius: 65).fill()
    NSColor.white.withAlphaComponent(0.35).setStroke(); let b = NSBezierPath(roundedRect: pill, xRadius: 65, yRadius: 65); b.lineWidth = 2; b.stroke()
    // icon on the right (RTL)
    let ir = CGRect(x: pill.maxX - 115, y: pill.minY + 15, width: 100, height: 100)
    NSGraphicsContext.saveGraphicsState(); NSBezierPath(ovalIn: ir).addClip(); NSColor.white.setFill(); ir.fill()
    icon?.draw(in: ir.insetBy(dx: 6, dy: 6)); NSGraphicsContext.restoreGraphicsState()
    let n = text(name, 46, .white); n.draw(at: CGPoint(x: ir.minX - 20 - n.size().width, y: pill.midY - n.size().height / 2))
    // button on the left
    let br = CGRect(x: pill.minX + 22, y: pill.minY + 25, width: 250, height: 80)
    (state == 0 ? NSColor.white : NSColor(srgbRed: 0.10, green: 0.47, blue: 0.95, alpha: 1)).setFill()
    NSBezierPath(roundedRect: br, xRadius: 40, yRadius: 40).fill()
    let t = text(state == 0 ? btn : btnDone, 40, state == 0 ? .black : .white)
    t.draw(at: CGPoint(x: br.midX - t.size().width / 2, y: br.midY - t.size().height / 2))
    if state == 1 {
        let ring = CGRect(x: br.midX + 30, y: br.minY - 40, width: 70, height: 70)
        NSColor(srgbRed: 0.10, green: 0.47, blue: 0.95, alpha: 0.85).setFill(); NSBezierPath(ovalIn: ring).fill()
    }
    NSGraphicsContext.restoreGraphicsState()
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(outDir)/cta-\(state).png"))
}
print("cta done")
