import AppKit

// card.swift <cards.json>
// Renders full-frame 1080x1920 PNG "cards" and overlays:
//  - founder style: off-white paper with a faint grid, small text over a big heavy word, framed images, watermark glyph
//  - doctor v2 style (second reference): keyword labels in a coloured box with a drop shadow, circle "bubble" images
//    with a thick ring, big sticker words with a white outline, framed b-roll with a white border, striped paper.
// cards.json: {"cards":[{"out":"/abs.png","bg":"paper"|"stripes"|"none","bgColor":"#DDEBE0","lineColor":"#CFE2D4",
//   "watermark":"؟",
//   "texts":[{"t":"..","size":40,"y":0.20,"x":0.5,"color":"#1d4a5a","bold":false,"box":"#F9C21A"|"#00000073",
//             "outline":"#FFFFFF","outlineWidth":22,"shadow":true,"radius":10}],
//   "images":[{"path":"/abs.jpg","x":0.5,"y":0.45,"w":0.7,"h":0.35,"frame":true,"label":"..",
//              "circle":true,"ring":"#1E7A46","ringWidth":14,"border":"#FFFFFF","borderWidth":8,"shadow":true,"contain":false}]}]}
// Colours are #RRGGBB or #RRGGBBAA.
struct T: Decodable {
    let t: String; let size: Double; let y: Double; let color: String?; let bold: Bool?; let box: String?; let x: Double?
    let outline: String?; let outlineWidth: Double?; let shadow: Bool?; let radius: Double?
}
struct I: Decodable {
    let path: String; let x: Double; let y: Double; let w: Double; let h: Double; let frame: Bool?; let label: String?
    let circle: Bool?; let ring: String?; let ringWidth: Double?; let border: String?; let borderWidth: Double?; let shadow: Bool?; let contain: Bool?
}
struct C: Decodable { let out: String; let bg: String?; let bgColor: String?; let lineColor: String?; let watermark: String?; let texts: [T]?; let images: [I]? }
struct Spec: Decodable { let cards: [C] }

func hex(_ s: String) -> NSColor {
    let h = String(s.dropFirst())
    var v: UInt64 = 0; Scanner(string: h).scanHexInt64(&v)
    if h.count == 8 {
        return NSColor(srgbRed: CGFloat((v >> 24) & 255) / 255, green: CGFloat((v >> 16) & 255) / 255, blue: CGFloat((v >> 8) & 255) / 255, alpha: CGFloat(v & 255) / 255)
    }
    return NSColor(srgbRed: CGFloat((v >> 16) & 255) / 255, green: CGFloat((v >> 8) & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: 1)
}
let W: CGFloat = 1080, H: CGFloat = 1920
let spec = try! JSONDecoder().decode(Spec.self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
func font(_ size: CGFloat) -> NSFont { NSFont(name: "thmanyah sans", size: size) ?? NSFont.boldSystemFont(ofSize: size) }

func withShadow(_ on: Bool, blur: CGFloat = 14, dy: CGFloat = -6, alpha: CGFloat = 0.45, _ body: () -> Void) {
    NSGraphicsContext.saveGraphicsState()
    if on { let s = NSShadow(); s.shadowBlurRadius = blur; s.shadowOffset = NSSize(width: 0, height: dy); s.shadowColor = NSColor.black.withAlphaComponent(alpha); s.set() }
    body()
    NSGraphicsContext.restoreGraphicsState()
}

func drawText(_ t: T) {
    let size = CGFloat(t.size), color = hex(t.color ?? "#16384a")
    let p = NSMutableParagraphStyle(); p.alignment = .center
    p.baseWritingDirection = t.t.unicodeScalars.contains { (0x0600...0x06FF).contains($0.value) } ? .rightToLeft : .leftToRight
    var attrs: [NSAttributedString.Key: Any] = [.font: font(size), .foregroundColor: color, .paragraphStyle: p]
    if t.bold ?? false { attrs[.strokeColor] = color; attrs[.strokeWidth] = -6.0 }
    let a = NSAttributedString(string: t.t, attributes: attrs)
    let sz = a.size()
    let cx = W * CGFloat(t.x ?? 0.5), cy = H * (1 - CGFloat(t.y))
    let r = CGRect(x: cx - sz.width / 2, y: cy - sz.height / 2, width: sz.width, height: sz.height)
    let shadow = t.shadow ?? false
    if let b = t.box {
        let box = r.insetBy(dx: -size * 0.45, dy: -size * 0.2)
        let rad = CGFloat(t.radius ?? 10)
        withShadow(shadow) { hex(b).setFill(); NSBezierPath(roundedRect: box, xRadius: rad, yRadius: rad).fill() }
        a.draw(in: r)
        return
    }
    if let o = t.outline {
        // white outline under the glyphs: draw a wide stroke pass first, then the fill on top
        var oa = attrs; oa[.strokeColor] = hex(o); oa[.foregroundColor] = hex(o); oa[.strokeWidth] = -CGFloat(t.outlineWidth ?? 22)
        withShadow(shadow, blur: 18, dy: -8, alpha: 0.5) { NSAttributedString(string: t.t, attributes: oa).draw(in: r) }
        a.draw(in: r)
        return
    }
    withShadow(shadow) { a.draw(in: r) }
}

for c in spec.cards {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W), pixelsHigh: Int(H), bitsPerSample: 8, samplesPerPixel: 4,
                               hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let bg = c.bg ?? "paper"
    if bg == "paper" {
        hex("#EEF2F1").setFill(); NSRect(x: 0, y: 0, width: W, height: H).fill()
        hex("#DCE4E3").setStroke()
        let grid = NSBezierPath(); grid.lineWidth = 1.5
        stride(from: 0.0, through: Double(W), by: 54).forEach { grid.move(to: NSPoint(x: $0, y: 0)); grid.line(to: NSPoint(x: $0, y: Double(H))) }
        stride(from: 0.0, through: Double(H), by: 54).forEach { grid.move(to: NSPoint(x: 0, y: $0)); grid.line(to: NSPoint(x: Double(W), y: $0)) }
        grid.stroke()
    } else if bg == "stripes" {
        // the reference's striped paper: flat colour with thin horizontal lines
        hex(c.bgColor ?? "#DDEBE0").setFill(); NSRect(x: 0, y: 0, width: W, height: H).fill()
        hex(c.lineColor ?? "#CFE2D4").setStroke()
        let lines = NSBezierPath(); lines.lineWidth = 3
        stride(from: 0.0, through: Double(H), by: 26).forEach { lines.move(to: NSPoint(x: 0, y: $0)); lines.line(to: NSPoint(x: Double(W), y: $0)) }
        lines.stroke()
    }
    if let w = c.watermark {
        let a = NSAttributedString(string: w, attributes: [.font: font(520), .foregroundColor: hex("#16384a").withAlphaComponent(0.06)])
        a.draw(at: NSPoint(x: W * 0.55, y: H * 0.62))
    }
    for i in c.images ?? [] {
        guard let img = NSImage(contentsOfFile: i.path) else { continue }
        let w = W * CGFloat(i.w), h = (i.circle ?? false) ? W * CGFloat(i.w) : H * CGFloat(i.h)
        let r = CGRect(x: W * CGFloat(i.x) - w / 2, y: H * (1 - CGFloat(i.y)) - h / 2, width: w, height: h)
        let circle = i.circle ?? false
        let path = circle ? NSBezierPath(ovalIn: r) : NSBezierPath(roundedRect: r, xRadius: 14, yRadius: 14)
        // drop shadow + border/ring drawn as a filled outer shape behind the picture
        let bw = CGFloat(circle ? (i.ringWidth ?? 14) : (i.borderWidth ?? 0))
        if bw > 0 || (i.shadow ?? false) {
            let outer = r.insetBy(dx: -bw, dy: -bw)
            let op = circle ? NSBezierPath(ovalIn: outer) : NSBezierPath(roundedRect: outer, xRadius: 14 + bw, yRadius: 14 + bw)
            withShadow(i.shadow ?? false, blur: 24, dy: -10, alpha: 0.45) { hex(circle ? (i.ring ?? "#1E7A46") : (i.border ?? "#FFFFFF")).setFill(); op.fill() }
        }
        let s = (i.contain ?? false) ? min(r.width / img.size.width, r.height / img.size.height) : max(r.width / img.size.width, r.height / img.size.height)
        NSGraphicsContext.saveGraphicsState()
        path.addClip()
        if i.contain ?? false {
            let dw = img.size.width * s, dh = img.size.height * s
            img.draw(in: CGRect(x: r.midX - dw / 2, y: r.midY - dh / 2, width: dw, height: dh))
        } else {
            let src = CGRect(x: (img.size.width - r.width / s) / 2, y: (img.size.height - r.height / s) / 2, width: r.width / s, height: r.height / s)
            img.draw(in: r, from: src, operation: .sourceOver, fraction: 1)
        }
        NSGraphicsContext.restoreGraphicsState()
        if !circle && bw == 0 && (i.frame ?? true) {
            hex("#16384a").setStroke(); let b = NSBezierPath(roundedRect: r.insetBy(dx: -10, dy: -10), xRadius: 18, yRadius: 18); b.lineWidth = 2; b.stroke()
        }
        if let l = i.label { drawText(T(t: l, size: 46, y: 1 - (r.minY - 40) / H, color: "#16384a", bold: true, box: nil, x: Double(r.midX / W),
                                       outline: nil, outlineWidth: nil, shadow: nil, radius: nil)) }
    }
    for t in c.texts ?? [] { drawText(t) }
    NSGraphicsContext.restoreGraphicsState()
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: c.out))
}
print("rendered \(spec.cards.count) cards")
