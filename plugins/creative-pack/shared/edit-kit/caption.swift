import AppKit

// caption.swift <states.json>
// states.json: {"W":1080,"H":1920,"centerY":0.60,"size":58,"font":"thmanyah sans",
//               "states":[{"out":"/abs/x.png","words":["..",".."],"spoken":2}, ...]}
// Each state is one transparent full-frame PNG: a yellow box holding one caption line,
// words already spoken in black, the rest dimmed (the reference video's karaoke look). RTL.
struct State: Decodable { let out: String; let words: [String]; let spoken: Int }
struct Spec: Decodable { let W: Double; let H: Double; let centerY: Double; let size: Double; let font: String; let states: [State]
    let boxColor: String?; let spokenColor: String?; let restColor: String? }

let spec = try! JSONDecoder().decode(Spec.self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
let W = CGFloat(spec.W), H = CGFloat(spec.H), size = CGFloat(spec.size)
let font = NSFont(name: spec.font, size: size) ?? NSFont(name: "GeezaPro-Bold", size: size)!
func hex(_ s: String) -> NSColor {
    var v: UInt64 = 0; Scanner(string: String(s.dropFirst())).scanHexInt64(&v)
    return NSColor(srgbRed: CGFloat((v >> 16) & 255) / 255, green: CGFloat((v >> 8) & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: 1)
}
// optional boxColor / spokenColor / restColor ("#RRGGBB") override the default yellow look
let yellow = spec.boxColor.map(hex) ?? NSColor(srgbRed: 0.98, green: 0.76, blue: 0.10, alpha: 1)
let spokenColor = spec.spokenColor.map(hex) ?? NSColor.black
let restColor = spec.restColor.map(hex) ?? NSColor(srgbRed: 0.55, green: 0.40, blue: 0.05, alpha: 1)

for st in spec.states {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W), pixelsHigh: Int(H), bitsPerSample: 8,
                               samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                               bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let p = NSMutableParagraphStyle(); p.baseWritingDirection = .rightToLeft; p.alignment = .center
    let line = NSMutableAttributedString()
    for (i, w) in st.words.enumerated() {
        let c = i < st.spoken ? spokenColor : restColor
        // Negative stroke width = fill + stroke in the same colour: thickens the thin Regular cut into a bold look.
        line.append(NSAttributedString(string: (i == 0 ? "" : " ") + w,
                                       attributes: [.font: font, .foregroundColor: c, .strokeColor: c, .strokeWidth: -5.0, .paragraphStyle: p]))
    }
    let sz = line.size()
    let padX = size * 0.45, padY = size * 0.22
    let box = CGRect(x: (W - sz.width) / 2 - padX, y: H * (1 - CGFloat(spec.centerY)) - sz.height / 2 - padY,
                     width: sz.width + 2 * padX, height: sz.height + 2 * padY)
    yellow.setFill(); NSBezierPath(roundedRect: box, xRadius: 8, yRadius: 8).fill()
    line.draw(in: CGRect(x: box.minX + padX, y: box.minY + padY, width: sz.width, height: sz.height))
    NSGraphicsContext.restoreGraphicsState()
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: st.out))
}
print("rendered \(spec.states.count) states")
