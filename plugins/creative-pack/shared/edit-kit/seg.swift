import AppKit
import CoreImage
import Vision

// seg.swift <framesDir> <masksDir>
// Person-segmentation masks (white = person) for every PNG in framesDir, same names and size, via Apple Vision.
// Used to cut the speaker out and put a picture behind him (the reference's background-replace shots).
let a = CommandLine.arguments
let inDir = a[1], outDir = a[2]
let fm = FileManager.default
let files = try! fm.contentsOfDirectory(atPath: inDir).filter { $0.hasSuffix(".png") }.sorted()
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let ctx = CIContext()
let gray = CGColorSpace(name: CGColorSpace.linearGray)!
for f in files {
    let url = URL(fileURLWithPath: "\(inDir)/\(f)")
    guard let src = CIImage(contentsOf: url) else { continue }
    let h = VNImageRequestHandler(ciImage: src)
    try! h.perform([req])
    guard let buf = req.results?.first?.pixelBuffer else { continue }
    var m = CIImage(cvPixelBuffer: buf)
    m = m.transformed(by: CGAffineTransform(scaleX: src.extent.width / m.extent.width, y: src.extent.height / m.extent.height))
    try! ctx.writePNGRepresentation(of: m, to: URL(fileURLWithPath: "\(outDir)/\(f)"), format: .L8, colorSpace: gray)
}
print("masks \(files.count)")
