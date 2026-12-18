// Usage: handpose <dir_of_jpgs> <out.json>   — per frame: up to 2 hands, each joint (x,y,conf), y from top
import Foundation
import Vision
import ImageIO
let args = CommandLine.arguments
let dir = URL(fileURLWithPath: args[1])
let files = try FileManager.default.contentsOfDirectory(atPath: dir.path).filter { $0.hasSuffix(".jpg") }.sorted()
var out: [String: Any] = [:]
let joints: [VNHumanHandPoseObservation.JointName] = [.wrist, .thumbTip, .indexMCP, .middleMCP, .ringMCP, .littleMCP, .indexTip, .middleTip, .ringTip, .littleTip]
for f in files {
    let url = dir.appendingPathComponent(f)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
    let req = VNDetectHumanHandPoseRequest()
    req.maximumHandCount = 2
    try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
    var hands: [[String: Any]] = []
    for obs in req.results ?? [] {
        var h: [String: Any] = ["chir": obs.chirality == .left ? "L" : (obs.chirality == .right ? "R" : "?")]
        for j in joints {
            if let p = try? obs.recognizedPoint(j) { h[j.rawValue.rawValue] = [Double(p.location.x), 1 - Double(p.location.y), Double(p.confidence)] }
        }
        hands.append(h)
    }
    out[f] = hands
}
let data = try JSONSerialization.data(withJSONObject: out, options: [.sortedKeys])
try data.write(to: URL(fileURLWithPath: args[2]))
print("frames", files.count)
