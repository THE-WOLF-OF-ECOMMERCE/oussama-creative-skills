import AVFoundation
import Foundation
import Vision

// scantext <video> [from] [to] [every]
// Reads every piece of text Vision can see in a video (signs, logos with letters, shop names, burned-in captions,
// channel names), sampling one frame every `every` seconds (default 0.5) between `from` and `to` (default: all).
// Arabic and Latin. Groups the same text in the same place across frames into one span.
// Prints JSON: [{"text": "...", "from": s, "to": s, "box": [x, y, w, h], "boxes": [[t, x, y, w, h], ...]}, ...]
// Boxes in pixels of the upright picture, top-left origin; "box" is the union of all the span's boxes.
// It can't see a logo with no letters: check those on the contact sheet.

func fail(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }

let args = CommandLine.arguments
guard args.count >= 2 else { fail("usage: scantext <video> [from] [to] [every]") }
let asset = AVURLAsset(url: URL(fileURLWithPath: args[1]))
let length = try await asset.load(.duration).seconds
let from = args.count > 2 ? Double(args[2]) ?? 0 : 0
let to = min(args.count > 3 ? Double(args[3]) ?? length : length, length)
let every = args.count > 4 ? Double(args[4]) ?? 0.5 : 0.5

let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = CMTime(seconds: 0.05, preferredTimescale: 600)
gen.requestedTimeToleranceAfter = CMTime(seconds: 0.05, preferredTimescale: 600)

let probe = VNRecognizeTextRequest()
probe.recognitionLevel = .accurate
let supported = (try? probe.supportedRecognitionLanguages()) ?? []
let langs = ["ar-SA", "en-US", "fr-FR"].filter { supported.contains($0) }

final class Span { var texts: [String: Int] = [:]; var boxes: [[Double]] = [] }
var spans: [Span] = []

func iou(_ a: [Double], _ b: [Double]) -> Double {
    let x1 = max(a[1], b[1]), y1 = max(a[2], b[2]), x2 = min(a[1] + a[3], b[1] + b[3]), y2 = min(a[2] + a[4], b[2] + b[4])
    let inter = max(0, x2 - x1) * max(0, y2 - y1)
    return inter / (a[3] * a[4] + b[3] * b[4] - inter + 1e-9)
}

var t = from
while t <= to + 1e-6 {
    let cg: CGImage
    do { cg = try await gen.image(at: CMTime(seconds: t, preferredTimescale: 600)).image } catch { t += every; continue }
    let W = Double(cg.width), H = Double(cg.height)
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.minimumTextHeight = 0.012
    if !langs.isEmpty { req.recognitionLanguages = langs }
    try VNImageRequestHandler(cgImage: cg).perform([req])
    for o in req.results ?? [] {
        guard let c = o.topCandidates(1).first, c.confidence >= 0.3 else { continue }
        let text = c.string.trimmingCharacters(in: .whitespaces)
        guard text.count >= 2 else { continue }
        let b = o.boundingBox
        let box = [(t * 100).rounded() / 100, (b.minX * W).rounded(), ((1 - b.maxY) * H).rounded(), (b.width * W).rounded(), (b.height * H).rounded()]
        // same place (moving with the camera) within ~2 samples, or the same words nearby -> same span
        if let s = spans.last(where: { s in
            let p = s.boxes.last!
            guard t - p[0] <= every * 2.5 else { return false }
            let near = abs((p[1] + p[3] / 2) - (box[1] + box[3] / 2)) < max(p[3], box[3]) && abs((p[2] + p[4] / 2) - (box[2] + box[4] / 2)) < max(p[4], box[4]) * 1.5
            return iou(p, box) > 0.15 || (near && s.texts[text] != nil)
        }) {
            s.boxes.append(box); s.texts[text, default: 0] += 1
        } else {
            let s = Span(); s.boxes = [box]; s.texts[text] = 1; spans.append(s)
        }
    }
    t += every
}

let result: [[String: Any]] = spans.map { s in
    let x1 = s.boxes.map { $0[1] }.min()!, y1 = s.boxes.map { $0[2] }.min()!
    let x2 = s.boxes.map { $0[1] + $0[3] }.max()!, y2 = s.boxes.map { $0[2] + $0[4] }.max()!
    return ["text": s.texts.max { $0.value < $1.value }!.key, "from": s.boxes.first![0], "to": s.boxes.last![0],
            "box": [x1, y1, x2 - x1, y2 - y1], "boxes": s.boxes]
}
let data = try JSONSerialization.data(withJSONObject: result)
print(String(data: data, encoding: .utf8)!)
