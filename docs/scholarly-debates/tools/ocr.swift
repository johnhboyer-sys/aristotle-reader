// Text recognition for a scanned PDF, on a Mac: swift ocr.swift in.pdf out.txt (form feeds between pages; wide pages are split in two)
import Foundation
import PDFKit
import Vision
let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!
var out = ""
for i in 0..<doc.pageCount {
  let p = doc.page(at: i)!; let b = p.bounds(for: .mediaBox); let s = 2600.0 / max(b.width, b.height)
  let img = p.thumbnail(of: NSSize(width: b.width*s, height: b.height*s), for: .mediaBox)
  var r = NSRect(origin: .zero, size: img.size)
  let cg = img.cgImage(forProposedRect: &r, context: nil, hints: nil)!
  let mid = cg.width/2; let wide = cg.width > cg.height
  for part in (wide ? [CGRect(x: 0, y: 0, width: mid, height: cg.height), CGRect(x: mid, y: 0, width: cg.width-mid, height: cg.height)] : [CGRect(x: 0, y: 0, width: cg.width, height: cg.height)]) {
    let q = VNRecognizeTextRequest(); q.recognitionLevel = .accurate; q.recognitionLanguages = ["en-US"]
    try! VNImageRequestHandler(cgImage: cg.cropping(to: part)!, options: [:]).perform([q])
    out += (q.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n") + "\u{0C}"
  }
}
try! out.write(toFile: CommandLine.arguments[2], atomically: true, encoding: .utf8)
print("pages", doc.pageCount, "chars", out.count)
