// Usage: personmask <in_dir_of_pngs> <out_dir>
// Writes a grayscale person matte PNG for every input frame (same file name).
import Foundation
import Vision
import CoreImage
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
let inDir = URL(fileURLWithPath: args[1]), outDir = URL(fileURLWithPath: args[2])
try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
let ctx = CIContext()
let files = try FileManager.default.contentsOfDirectory(atPath: inDir.path).filter { $0.hasSuffix(".jpg") }.sorted()

let request = VNGeneratePersonSegmentationRequest()
request.qualityLevel = .accurate
request.outputPixelFormat = kCVPixelFormatType_OneComponent8

for name in files {
    let url = inDir.appendingPathComponent(name)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
          let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
    let handler = VNImageRequestHandler(cgImage: img, options: [:])
    try handler.perform([request])
    guard let buf = request.results?.first?.pixelBuffer else { continue }
    var mask = CIImage(cvPixelBuffer: buf)
    // scale matte back to the frame size
    mask = mask.transformed(by: CGAffineTransform(scaleX: CGFloat(img.width) / mask.extent.width,
                                                  y: CGFloat(img.height) / mask.extent.height))
    let out = outDir.appendingPathComponent(name.replacingOccurrences(of: ".jpg", with: ".png"))
    guard let cg = ctx.createCGImage(mask, from: CGRect(x: 0, y: 0, width: img.width, height: img.height)),
          let dst = CGImageDestinationCreateWithURL(out as CFURL, UTType.png.identifier as CFString, 1, nil) else { continue }
    CGImageDestinationAddImage(dst, cg, nil)
    CGImageDestinationFinalize(dst)
}
print("masks: \(files.count)")
