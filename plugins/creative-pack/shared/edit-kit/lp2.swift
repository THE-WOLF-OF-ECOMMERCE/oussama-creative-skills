import AppKit

// lp.swift <spec.json>  (Maral copy of the sugar kit: adds "glow" elements and "strike" text)
// Landing-page section renderer: one PNG per section from a list of layered elements, top-left pixel coordinates.
// Arabic text is laid out right-to-left with wrapping, in Thmanyah (bold = stroke), so the copy is always exact.
// spec: {"sections":[{"out":"/abs.png","W":1080,"H":1440,"bg":"#F7F2E8","els":[ ... ]}]}
// elements (all optional keys shown):
//  {"k":"rect","x":0,"y":0,"w":100,"h":100,"color":"#RRGGBB[AA]","radius":24,"stroke":"#..","sw":2,"shadow":true,
//   "grad":["#top","#bottom"]}
//  {"k":"img","path":"/abs","x":0,"y":0,"w":100,"h":100,"mode":"cover|contain","radius":24,"circle":true,
//   "ring":"#..","rw":10,"shadow":true,"alpha":1,"fade":"left|right|top|bottom"}
//  {"k":"text","t":"..","x":0,"y":0,"w":500,"size":60,"color":"#..","bold":true,"align":"right|center|left",
//   "box":"#..","pad":20,"radius":20,"outline":"#..","ow":16,"shadow":true,"lh":1.1,"valign":"top|center","h":0}
//  {"k":"icon","name":"checkmark","x":0,"y":0,"size":60,"color":"#..","bg":"#..","pad":16}   (SF Symbols)
//  {"k":"line","x":0,"y":0,"x2":100,"y2":0,"color":"#..","sw":2,"dash":true}
struct E: Decodable {
    let k: String
    let x: Double?; let y: Double?; let w: Double?; let h: Double?; let x2: Double?; let y2: Double?
    let color: String?; let radius: Double?; let stroke: String?; let sw: Double?; let shadow: Bool?; let grad: [String]?
    let path: String?; let mode: String?; let circle: Bool?; let ring: String?; let rw: Double?; let alpha: Double?; let fade: String?
    let t: String?; let size: Double?; let bold: Bool?; let align: String?; let box: String?; let pad: Double?
    let outline: String?; let ow: Double?; let lh: Double?; let valign: String?
    let name: String?; let bg: String?; let dash: Bool?; let strike: Bool?
}
struct S: Decodable { let out: String; let W: Double?; let H: Double?; let bg: String?; let els: [E] }
struct Spec: Decodable { let sections: [S] }

func hex(_ s: String) -> NSColor {
    let h = String(s.dropFirst()); var v: UInt64 = 0; Scanner(string: h).scanHexInt64(&v)
    if h.count == 8 { return NSColor(srgbRed: CGFloat((v >> 24) & 255) / 255, green: CGFloat((v >> 16) & 255) / 255, blue: CGFloat((v >> 8) & 255) / 255, alpha: CGFloat(v & 255) / 255) }
    return NSColor(srgbRed: CGFloat((v >> 16) & 255) / 255, green: CGFloat((v >> 8) & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: 1)
}
func font(_ s: CGFloat) -> NSFont { NSFont(name: "thmanyah sans", size: s) ?? .boldSystemFont(ofSize: s) }
func isArabic(_ s: String) -> Bool { s.unicodeScalars.contains { (0x0600...0x06FF).contains($0.value) } }

var H: CGFloat = 1440
func flip(_ x: Double, _ y: Double, _ w: Double, _ h: Double) -> CGRect { CGRect(x: x, y: Double(H) - y - h, width: w, height: h) }
func shadowed(_ on: Bool, blur: CGFloat = 26, dy: CGFloat = -10, a: CGFloat = 0.22, _ f: () -> Void) {
    NSGraphicsContext.saveGraphicsState()
    if on { let s = NSShadow(); s.shadowBlurRadius = blur; s.shadowOffset = NSSize(width: 0, height: dy); s.shadowColor = NSColor.black.withAlphaComponent(a); s.set() }
    f(); NSGraphicsContext.restoreGraphicsState()
}

func attrs(_ e: E, color: NSColor? = nil, strokeColor: NSColor? = nil, strokeW: CGFloat? = nil) -> [NSAttributedString.Key: Any] {
    let size = CGFloat(e.size ?? 40)
    let p = NSMutableParagraphStyle()
    let t = e.t ?? ""
    p.baseWritingDirection = isArabic(t) ? .rightToLeft : .leftToRight
    switch e.align ?? "right" { case "center": p.alignment = .center; case "left": p.alignment = .left; default: p.alignment = .right }
    p.lineHeightMultiple = CGFloat(e.lh ?? 1.0)
    let c = color ?? hex(e.color ?? "#1B2A22")
    var a: [NSAttributedString.Key: Any] = [.font: font(size), .foregroundColor: c, .paragraphStyle: p]
    if e.strike ?? false { a[.strikethroughStyle] = NSUnderlineStyle.thick.rawValue; a[.strikethroughColor] = c }
    if let sc = strokeColor { a[.strokeColor] = sc; a[.strokeWidth] = -(strokeW ?? 5) }
    else if e.bold ?? false { a[.strokeColor] = c; a[.strokeWidth] = -5.0 }
    return a
}

func drawText(_ e: E) {
    let t = e.t ?? ""
    let w = CGFloat(e.w ?? 900)
    let a = NSAttributedString(string: t, attributes: attrs(e))
    var br = a.boundingRect(with: NSSize(width: w, height: 4000), options: [.usesLineFragmentOrigin, .usesFontLeading])
    br.size.height = ceil(br.height); br.size.width = ceil(br.width)
    var top = CGFloat(e.y ?? 0)
    if (e.valign ?? "top") == "center", let h = e.h { top += (CGFloat(h) - br.height) / 2 }
    let rect = flip(e.x ?? 0, Double(top), Double(w), Double(br.height))
    if let b = e.box {
        // pill/chip sized to the text, placed by the alignment inside the given width
        let pad = CGFloat(e.pad ?? 20)
        var bx = rect.minX
        switch e.align ?? "right" { case "center": bx = rect.midX - br.width / 2; case "left": bx = rect.minX; default: bx = rect.maxX - br.width }
        let box = CGRect(x: bx - pad, y: rect.minY - pad * 0.55, width: br.width + 2 * pad, height: br.height + pad * 1.1)
        shadowed(e.shadow ?? false, blur: 18, dy: -6, a: 0.18) { hex(b).setFill(); NSBezierPath(roundedRect: box, xRadius: CGFloat(e.radius ?? 16), yRadius: CGFloat(e.radius ?? 16)).fill() }
        a.draw(with: rect, options: [.usesLineFragmentOrigin, .usesFontLeading])
        return
    }
    if let o = e.outline {
        let oa = NSAttributedString(string: t, attributes: attrs(e, color: hex(o), strokeColor: hex(o), strokeW: CGFloat(e.ow ?? 16)))
        shadowed(e.shadow ?? false, blur: 16, dy: -6, a: 0.3) { oa.draw(with: rect, options: [.usesLineFragmentOrigin, .usesFontLeading]) }
        a.draw(with: rect, options: [.usesLineFragmentOrigin, .usesFontLeading])
        return
    }
    shadowed(e.shadow ?? false, blur: 12, dy: -3, a: 0.35) { a.draw(with: rect, options: [.usesLineFragmentOrigin, .usesFontLeading]) }
}

func drawImage(_ e: E) {
    guard let p = e.path, let img = NSImage(contentsOfFile: p) else { print("missing image", e.path ?? ""); return }
    let r = flip(e.x ?? 0, e.y ?? 0, e.w ?? 100, e.circle ?? false ? (e.w ?? 100) : (e.h ?? 100))
    let rad = CGFloat(e.radius ?? 0)
    let clip = (e.circle ?? false) ? NSBezierPath(ovalIn: r) : NSBezierPath(roundedRect: r, xRadius: rad, yRadius: rad)
    if let ring = e.ring {
        let rw = CGFloat(e.rw ?? 10), o = r.insetBy(dx: -rw, dy: -rw)
        let op = (e.circle ?? false) ? NSBezierPath(ovalIn: o) : NSBezierPath(roundedRect: o, xRadius: rad + rw, yRadius: rad + rw)
        shadowed(e.shadow ?? false) { hex(ring).setFill(); op.fill() }
    } else if (e.shadow ?? false) && (e.mode ?? "cover") == "cover" {
        shadowed(true) { NSColor.white.setFill(); clip.fill() }
    }
    let contain = (e.mode ?? "cover") == "contain"
    let s = contain ? min(r.width / img.size.width, r.height / img.size.height) : max(r.width / img.size.width, r.height / img.size.height)
    NSGraphicsContext.saveGraphicsState()
    if !contain { clip.addClip() }
    let op: CGFloat = CGFloat(e.alpha ?? 1)
    if contain {
        let dw = img.size.width * s, dh = img.size.height * s
        let dr = CGRect(x: r.midX - dw / 2, y: r.minY, width: dw, height: dh)  // bottom-aligned (products stand on things)
        shadowed(e.shadow ?? false, blur: 30, dy: -14, a: 0.28) { img.draw(in: dr, from: .zero, operation: .sourceOver, fraction: op) }
    } else {
        let src = CGRect(x: (img.size.width - r.width / s) / 2, y: (img.size.height - r.height / s) / 2, width: r.width / s, height: r.height / s)
        img.draw(in: r, from: src, operation: .sourceOver, fraction: op)
    }
    NSGraphicsContext.restoreGraphicsState()
}

func drawIcon(_ e: E) {
    let size = CGFloat(e.size ?? 60), pad = CGFloat(e.pad ?? 0)
    let box = flip(e.x ?? 0, e.y ?? 0, Double(size + 2 * pad), Double(size + 2 * pad))
    if let b = e.bg { hex(b).setFill(); NSBezierPath(ovalIn: box).fill() }
    let cfg = NSImage.SymbolConfiguration(pointSize: size * 0.8, weight: .semibold)
    guard let sym = NSImage(systemSymbolName: e.name ?? "checkmark", accessibilityDescription: nil)?.withSymbolConfiguration(cfg) else { print("no symbol", e.name ?? ""); return }
    let tinted = NSImage(size: sym.size, flipped: false) { r in
        sym.draw(in: r); hex(e.color ?? "#1E7A46").set(); r.fill(using: .sourceAtop); return true
    }
    let s = min(size / tinted.size.width, size / tinted.size.height)
    let dw = tinted.size.width * s, dh = tinted.size.height * s
    tinted.draw(in: CGRect(x: box.midX - dw / 2, y: box.midY - dh / 2, width: dw, height: dh))
}

let spec = try! JSONDecoder().decode(Spec.self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
for s in spec.sections {
    let W = CGFloat(s.W ?? 1080); H = CGFloat(s.H ?? 1440)
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W), pixelsHigh: Int(H), bitsPerSample: 8, samplesPerPixel: 4,
                               hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    if let bg = s.bg { hex(bg).setFill(); CGRect(x: 0, y: 0, width: W, height: H).fill() }
    for e in s.els {
        switch e.k {
        case "rect":
            let r = flip(e.x ?? 0, e.y ?? 0, e.w ?? Double(W), e.h ?? Double(H))
            let rad = CGFloat(e.radius ?? 0)
            let p = NSBezierPath(roundedRect: r, xRadius: rad, yRadius: rad)
            if let g = e.grad, g.count == 2 {
                shadowed(e.shadow ?? false) { NSColor.white.withAlphaComponent(0.01).setFill(); p.fill() }
                NSGradient(starting: hex(g[1]), ending: hex(g[0]))?.draw(in: p, angle: 90)
            } else if let c = e.color { shadowed(e.shadow ?? false) { hex(c).setFill(); p.fill() } }
            if let st = e.stroke { hex(st).setStroke(); p.lineWidth = CGFloat(e.sw ?? 2); p.stroke() }
        case "glow":
            // soft radial light: color at the centre fading to transparent at the edge of the oval
            let r = flip(e.x ?? 0, e.y ?? 0, e.w ?? 400, e.h ?? 400)
            let c = hex(e.color ?? "#D23C4499")
            NSGradient(starting: c, ending: c.withAlphaComponent(0))?.draw(in: NSBezierPath(ovalIn: r), relativeCenterPosition: .zero)
        case "img": drawImage(e)
        case "text": drawText(e)
        case "icon": drawIcon(e)
        case "line":
            let p = NSBezierPath()
            p.move(to: NSPoint(x: e.x ?? 0, y: Double(H) - (e.y ?? 0))); p.line(to: NSPoint(x: e.x2 ?? 0, y: Double(H) - (e.y2 ?? 0)))
            p.lineWidth = CGFloat(e.sw ?? 2)
            if e.dash ?? false { p.setLineDash([10, 8], count: 2, phase: 0) }
            hex(e.color ?? "#000000").setStroke(); p.stroke()
        default: break
        }
    }
    NSGraphicsContext.restoreGraphicsState()
    try! (s.out.hasSuffix(".png") ? rep.representation(using: .png, properties: [:])! : rep.representation(using: .jpeg, properties: [.compressionFactor: 0.9])!).write(to: URL(fileURLWithPath: s.out))
}
print("sections \(spec.sections.count)")
