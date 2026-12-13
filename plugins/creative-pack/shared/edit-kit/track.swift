import AVFoundation
import Foundation
import Vision

// track <video> <x> <y> <w> <h>
// Follows one object (a sign, a logo, a product on a shelf) through a clip with Vision's object tracker, from the
// clip's first frame to its end. The starting box is where the object is in the FIRST frame, in pixels of the upright
// picture (what ffmpeg and players show), top-left origin.
// Prints JSON: [[t, x, y, w, h, confidence], ...], one row per frame, t in seconds from the clip's start, same pixels.
// When the tracker loses the object (confidence < 0.3) the row repeats the last good box, so a cover stays in place.
// To track backwards (the object is fully visible only later in the shot), reverse the clip with ffmpeg first.

func fail(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }

let args = CommandLine.arguments
guard args.count == 6, let bx = Double(args[2]), let by = Double(args[3]), let bw = Double(args[4]), let bh = Double(args[5]) else {
    fail("usage: track <video> <x> <y> <w> <h>   (box in the first frame, upright pixels, top-left origin)")
}

let asset = AVURLAsset(url: URL(fileURLWithPath: args[1]))
guard let vt = try await asset.loadTracks(withMediaType: .video).first else { fail("no video track in \(args[1])") }
let natural = try await vt.load(.naturalSize)
let tf = try await vt.load(.preferredTransform)

// Vision reads the stored (sideways) pixels; tell it how to turn them upright, and measure the upright size.
var orient = CGImagePropertyOrientation.up
if tf.b == 1 && tf.c == -1 { orient = .right } else if tf.b == -1 && tf.c == 1 { orient = .left } else if tf.a == -1 && tf.d == -1 { orient = .down }
let upright = natural.applying(tf)
let W = abs(upright.width), H = abs(upright.height)

let reader = try AVAssetReader(asset: asset)
let out = AVAssetReaderTrackOutput(track: vt, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
out.alwaysCopiesSampleData = false
reader.add(out)
guard reader.startReading() else { fail("can't read \(args[1]): \(reader.error?.localizedDescription ?? "?")") }

func clampRect(_ r: CGRect) -> CGRect { r.intersection(CGRect(x: 0, y: 0, width: 1, height: 1)) }
var last = VNDetectedObjectObservation(boundingBox: clampRect(CGRect(x: bx / W, y: 1 - (by + bh) / H, width: bw / W, height: bh / H)))
let seq = VNSequenceRequestHandler()
var rows: [[Double]] = []
var t0: Double? = nil

func row(_ t: Double, _ b: CGRect, _ c: Double) -> [Double] {
    let r = { (v: Double) in (v * 100).rounded() / 100 }
    return [r(t), r(b.minX * W), r((1 - b.maxY) * H), r(b.width * W), r(b.height * H), r(c)]
}

while let sb = out.copyNextSampleBuffer() {
    guard let pb = CMSampleBufferGetImageBuffer(sb) else { continue }
    let pts = CMSampleBufferGetPresentationTimeStamp(sb).seconds
    if t0 == nil { t0 = pts; rows.append(row(0, last.boundingBox, 1)); continue }
    let req = VNTrackObjectRequest(detectedObjectObservation: last)
    req.trackingLevel = .accurate
    do { try seq.perform([req], on: pb, orientation: orient) } catch { rows.append(row(pts - t0!, last.boundingBox, 0)); continue }
    var conf = 0.0
    if let r = req.results?.first as? VNDetectedObjectObservation {
        conf = Double(r.confidence)
        if conf >= 0.3 { last = r }
    }
    rows.append(row(pts - t0!, last.boundingBox, conf))
}
if reader.status == .failed { fail("reading stopped: \(reader.error?.localizedDescription ?? "?")") }
let data = try JSONSerialization.data(withJSONObject: rows)
print(String(data: data, encoding: .utf8)!)
