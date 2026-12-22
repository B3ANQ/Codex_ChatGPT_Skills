// Native macOS renderer. No network, external binaries, or machine-learning weights.
import Foundation
import AppKit
import AVFoundation
import CoreGraphics
import CoreVideo

typealias Obj = [String: Any]
struct RenderError: Error, CustomStringConvertible { let description: String; init(_ text: String) { description = text } }
func number(_ o: Obj, _ k: String, _ d: Double = 0) -> Double { (o[k] as? NSNumber)?.doubleValue ?? d }
func object(_ o: Obj, _ k: String) -> Obj { o[k] as? Obj ?? [:] }
func objects(_ o: Obj, _ k: String) -> [Obj] { o[k] as? [Obj] ?? [] }
func text(_ o: Obj, _ k: String, _ d: String = "") -> String { o[k] as? String ?? d }
func log(_ message: String) { FileHandle.standardError.write(Data((message + "\n").utf8)) }
func time(_ frame: Int, _ fps: Int32) -> CMTime { CMTime(value: Int64(frame), timescale: fps) }
func color(_ hex: String, alpha: Double = 1) -> CGColor {
    var s = hex.trimmingCharacters(in: CharacterSet(charactersIn: "#"))
    if s.count == 3 { s = s.map { "\($0)\($0)" }.joined() }
    let value = UInt64(s, radix: 16) ?? 0
    return CGColor(red: Double((value >> 16) & 255) / 255, green: Double((value >> 8) & 255) / 255,
                   blue: Double(value & 255) / 255, alpha: alpha)
}
func waitUntil(_ timeout: Double, _ complete: () -> Bool) throws {
    let deadline = Date().addingTimeInterval(timeout)
    while !complete() {
        if Date() > deadline { throw RenderError("Native operation timed out; no successful render claimed.") }
        RunLoop.current.run(until: Date().addingTimeInterval(0.01))
    }
}
func label(_ value: String, rect: CGRect, size: Double, foreground: String, backing: String?, maxLines: Int = 3, family: String = "") {
    var font = NSFont(name: family, size: size) ?? NSFont.systemFont(ofSize: size, weight: .semibold)
    let p = NSMutableParagraphStyle(); p.alignment = .center; p.lineBreakMode = .byWordWrapping
    var attrs: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: NSColor(cgColor: color(foreground))!, .paragraphStyle: p]
    var bounds = (value as NSString).boundingRect(with: CGSize(width: rect.width - 30, height: 10000), options: [.usesLineFragmentOrigin, .usesFontLeading], attributes: attrs)
    while bounds.height > min(rect.height - 20, Double(maxLines) * font.pointSize * 1.3) && font.pointSize > 24 {
        font = NSFont(name: family, size: font.pointSize - 2) ?? NSFont.systemFont(ofSize: font.pointSize - 2, weight: .semibold)
        attrs[.font] = font
        bounds = (value as NSString).boundingRect(with: CGSize(width: rect.width - 30, height: 10000), options: [.usesLineFragmentOrigin, .usesFontLeading], attributes: attrs)
    }
    if let backing = backing {
        NSColor(cgColor: color(backing, alpha: 0.94))!.setFill()
        NSBezierPath(roundedRect: rect, xRadius: 16, yRadius: 16).fill()
    }
    let drawRect = CGRect(x: rect.minX + 15, y: rect.midY - bounds.height / 2, width: rect.width - 30, height: bounds.height + 4)
    (value as NSString).draw(with: drawRect, options: [.usesLineFragmentOrigin, .usesFontLeading], attributes: attrs)
}
func drawLayers(_ visual: Obj, _ context: CGContext, _ progress: Double, _ width: Int, _ height: Int) {
    context.setFillColor(color(text(visual, "background", "#101827")))
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))
    let t = progress * progress * (3 - 2 * progress)
    for layer in objects(visual, "layers") {
        context.saveGState()
        let motion = object(layer, "motion")
        let x = number(layer, "x") + number(motion, "dx") * t
        let y = number(layer, "y") + number(motion, "dy") * t
        let w = number(layer, "width"), h = number(layer, "height")
        context.translateBy(x: x + w / 2, y: y + h / 2)
        let rotation = number(layer, "rotation") + number(motion, "rotation") * t
        context.rotate(by: rotation * Double.pi / 180)
        let scale = 1 + (number(motion, "scale", 1) - 1) * t
        context.scaleBy(x: scale, y: scale)
        context.translateBy(x: -w / 2, y: -h / 2)
        let opacity = number(layer, "opacity", 1) * (1 + (number(motion, "opacity", 1) - 1) * t)
        context.setAlpha(opacity)
        let fill = text(layer, "fill", "#FFFFFF")
        context.setFillColor(color(fill)); context.setStrokeColor(color(fill))
        let rect = CGRect(x: 0, y: 0, width: w, height: h)
        switch text(layer, "type") {
        case "ellipse": context.fillEllipse(in: rect)
        case "line": context.setLineWidth(number(layer, "stroke_width", 4)); context.move(to: .zero); context.addLine(to: CGPoint(x: w, y: h)); context.strokePath()
        case "triangle": context.move(to: CGPoint(x: w / 2, y: 0)); context.addLine(to: CGPoint(x: w, y: h)); context.addLine(to: CGPoint(x: 0, y: h)); context.closePath(); context.fillPath()
        case "text": label(text(layer, "text"), rect: rect, size: number(layer, "font_size", 56), foreground: fill, backing: nil)
        default:
            let radius = number(layer, "radius")
            context.addPath(CGPath(roundedRect: rect, cornerWidth: radius, cornerHeight: radius, transform: nil)); context.fillPath()
        }
        context.restoreGState()
    }
}
func renderScene(_ scene: Obj, _ plan: Obj, _ output: URL, _ imageURL: URL?, sink: FileHandle? = nil) throws {
    let fmt = object(plan, "format"), creative = object(plan, "creative")
    let width = Int(number(fmt, "width")), height = Int(number(fmt, "height")), fps = Int32(number(fmt, "fps"))
    let count = Int(number(scene, "duration_frames")), start = Int(number(scene, "start_frame"))
    let writer = try AVAssetWriter(outputURL: output, fileType: .mp4)
    let input = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: width, AVVideoHeightKey: height,
        AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 5_000_000, AVVideoMaxKeyFrameIntervalKey: 60]])
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB,
        kCVPixelBufferWidthKey as String: width, kCVPixelBufferHeightKey as String: height,
        kCVPixelBufferCGImageCompatibilityKey as String: true, kCVPixelBufferCGBitmapContextCompatibilityKey as String: true])
    guard writer.canAdd(input) else { throw RenderError("H.264 writer unavailable.") }
    writer.add(input)
    if sink == nil {
        guard writer.startWriting() else { throw writer.error ?? RenderError("Cannot start video writer.") }
        writer.startSession(atSourceTime: .zero)
    }
    var still: CGImage?
    if let url = imageURL {
        guard let image = NSImage(contentsOf: url), let cg = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else { throw RenderError("Cannot decode local image: \(url.lastPathComponent)") }
        still = cg
    }
    let safe = object(creative, "safe_area_px"), style = object(creative, "caption_style")
    for frame in 0..<count {
        try autoreleasepool {
            let deadline = Date().addingTimeInterval(30)
            while sink == nil && !input.isReadyForMoreMediaData {
                if writer.status == .failed || Date() > deadline { throw writer.error ?? RenderError("Video writer stalled.") }
                Thread.sleep(forTimeInterval: 0.002)
            }
            var optional: CVPixelBuffer?
            if sink != nil {
                guard CVPixelBufferCreate(nil, width, height, kCVPixelFormatType_32ARGB, [kCVPixelBufferCGImageCompatibilityKey: true, kCVPixelBufferCGBitmapContextCompatibilityKey: true] as CFDictionary, &optional) == kCVReturnSuccess else { throw RenderError("Pixel allocation failed.") }
            } else {
                guard let pool = adaptor.pixelBufferPool, CVPixelBufferPoolCreatePixelBuffer(nil, pool, &optional) == kCVReturnSuccess else { throw RenderError("Pixel allocation failed.") }
            }
            guard let pixel = optional else { throw RenderError("Pixel buffer unavailable.") }
            CVPixelBufferLockBaseAddress(pixel, [])
            defer { CVPixelBufferUnlockBaseAddress(pixel, []) }
            guard let ctx = CGContext(data: CVPixelBufferGetBaseAddress(pixel), width: width, height: height, bitsPerComponent: 8,
                bytesPerRow: CVPixelBufferGetBytesPerRow(pixel), space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue) else { throw RenderError("Drawing context unavailable.") }
            ctx.translateBy(x: 0, y: Double(height)); ctx.scaleBy(x: 1, y: -1)
            NSGraphicsContext.saveGraphicsState()
            defer { NSGraphicsContext.restoreGraphicsState() }
            NSGraphicsContext.current = NSGraphicsContext(cgContext: ctx, flipped: true)
            let progress = Double(frame) / Double(max(1, count - 1))
            if let cg = still {
                let zoom = 1 + 0.05 * progress
                let factor = max(Double(width) / Double(cg.width), Double(height) / Double(cg.height)) * zoom
                let w = Double(cg.width) * factor, h = Double(cg.height) * factor
                ctx.saveGState(); ctx.translateBy(x: 0, y: Double(height)); ctx.scaleBy(x: 1, y: -1)
                ctx.draw(cg, in: CGRect(x: (Double(width) - w) / 2, y: (Double(height) - h) / 2, width: w, height: h)); ctx.restoreGState()
            } else { drawLayers(object(scene, "local_visual"), ctx, progress, width, height) }
            let global = start + frame
            for cue in objects(scene, "captions") where global >= Int(number(cue, "start_frame")) && global < Int(number(cue, "end_frame")) {
                let captionHeight = number(style, "font_size_px", 56) * Double(Int(number(style, "max_lines", 2))) * 1.5 + 24
                let y = text(style, "anchor") == "center" ? (Double(height) - captionHeight) / 2 : Double(height) - number(safe, "bottom") - captionHeight
                label(text(cue, "text"), rect: CGRect(x: number(safe, "left"), y: y, width: Double(width) - number(safe, "left") - number(safe, "right"), height: captionHeight), size: number(style, "font_size_px", 56), foreground: text(style, "text_color", "#FFFFFF"), backing: text(style, "backing_color", "#101010"), maxLines: Int(number(style, "max_lines", 2)), family: text(style, "font_family"))
            }
            for cue in objects(scene, "overlays") where global >= Int(number(cue, "start_frame")) && global < Int(number(cue, "end_frame")) {
                label(text(cue, "text"), rect: CGRect(x: number(safe, "left"), y: number(safe, "top"), width: Double(width) - number(safe, "left") - number(safe, "right"), height: 180), size: 52, foreground: "#FFFFFF", backing: "#101010")
            }
            let transition = object(scene, "transition_out"), fade = Int(number(transition, "duration_frames"))
            if text(transition, "type") == "fade_to_black" && fade > 0 && frame >= count - fade {
                ctx.setFillColor(color("#000000", alpha: Double(frame - (count - fade) + 1) / Double(fade))); ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))
            }
            if let sink = sink {
                let base = CVPixelBufferGetBaseAddress(pixel)!, stride = CVPixelBufferGetBytesPerRow(pixel)
                if stride == width * 4 { try sink.write(contentsOf: Data(bytes: base, count: stride * height)) }
                else {
                    var data = Data(capacity: width * height * 4)
                    for row in 0..<height { data.append(base.advanced(by: row * stride).assumingMemoryBound(to: UInt8.self), count: width * 4) }
                    try sink.write(contentsOf: data)
                }
            } else {
                guard adaptor.append(pixel, withPresentationTime: time(frame, fps)) else { throw writer.error ?? RenderError("Frame append failed.") }
            }
        }
    }
    if sink != nil { return }
    writer.endSession(atSourceTime: time(count, fps)); input.markAsFinished()
    var done = false; writer.finishWriting { done = true }
    try waitUntil(120) { done }
    guard writer.status == .completed else { throw writer.error ?? RenderError("Incomplete video output.") }
}
func export(_ asset: AVAsset, to output: URL, preset: String, type: AVFileType, duration: CMTime?, mix: AVAudioMix? = nil) throws {
    guard let session = AVAssetExportSession(asset: asset, presetName: preset) else { throw RenderError("Export preset unavailable.") }
    session.outputURL = output; session.outputFileType = type; session.shouldOptimizeForNetworkUse = true
    if let duration = duration { session.timeRange = CMTimeRange(start: .zero, duration: duration) }
    session.audioMix = mix
    var done = false; session.exportAsynchronously { done = true }
    try waitUntil(300) { done }
    guard session.status == .completed else { throw session.error ?? RenderError("Media export failed.") }
}
func speech(_ value: String, language: String, voiceName: String?, path: URL, budget: Double) throws -> Double {
    let voices = AVSpeechSynthesisVoice.speechVoices()
    let selected = voiceName == nil ? voices.first { $0.language == language } ?? voices.first { $0.language.prefix(2) == language.prefix(2) } : voices.first { $0.name == voiceName || $0.identifier == voiceName }
    guard let voice = selected else { throw RenderError("No installed matching voice. Use a local audio asset or explicitly select --no-voice.") }
    var rate: Float = AVSpeechUtteranceDefaultSpeechRate
    for attempt in 0..<3 {
        let fileURL = path.deletingPathExtension().appendingPathExtension("try\(attempt).caf")
        let synth = AVSpeechSynthesizer(); let utterance = AVSpeechUtterance(string: value)
        utterance.voice = voice; utterance.rate = rate
        var done = false; var frames: Int64 = 0; var file: AVAudioFile?; var failure: Error?
        synth.write(utterance) { buffer in
            guard let pcm = buffer as? AVAudioPCMBuffer else { return }
            if pcm.frameLength == 0 { done = true; return }
            do {
                if file == nil { file = try AVAudioFile(forWriting: fileURL, settings: pcm.format.settings) }
                try file?.write(from: pcm); frames += Int64(pcm.frameLength)
            } catch { failure = error; done = true }
        }
        do { try waitUntil(12) { done } } catch { synth.stopSpeaking(at: .immediate); throw RenderError("Local speech service unavailable or blocked by this execution environment. No silent fallback: provide local narration, run in an authorized macOS environment, or explicitly select --no-voice.") }
        if let failure = failure { throw failure }
        file = nil
        guard frames > 0 else { throw RenderError("Speech service returned no audio. Use local narration or explicit --no-voice.") }
        let audio = try AVAudioFile(forReading: fileURL)
        let duration = Double(audio.length) / audio.processingFormat.sampleRate
        if duration <= budget { try FileManager.default.moveItem(at: fileURL, to: path); return duration }
        rate = min(0.7, rate * 1.15)
    }
    throw RenderError("Narration exceeds its caption/scene budget; shorten text instead of truncating speech.")
}
func bed(_ path: URL, seconds: Double) throws {
    let sampleRate = 44100.0
    let format = AVAudioFormat(standardFormatWithSampleRate: sampleRate, channels: 1)!
    let count = AVAudioFrameCount(seconds * sampleRate)
    let buffer = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: count)!
    buffer.frameLength = count
    let samples = buffer.floatChannelData![0]
    let chords: [[Double]] = [[130.8128, 164.8138, 195.9977], [110, 130.8128, 164.8138], [87.3071, 110, 130.8128], [97.9989, 123.4708, 146.8324]]
    for i in 0..<Int(count) {
        let t = Double(i) / sampleRate, section = Int(t / 8) % chords.count
        let edge = min(1, min(t / 1.5, (seconds - t) / 1.5))
        let pulse = 0.7 + 0.3 * sin(Double.pi * min(1, t.truncatingRemainder(dividingBy: 8) / 8))
        samples[i] = Float(chords[section].reduce(0) { $0 + sin(2 * Double.pi * $1 * t) } / 3 * 0.25 * edge * pulse)
    }
    let file = try AVAudioFile(forWriting: path, settings: format.settings)
    try file.write(from: buffer)
}
func inspect(_ url: URL, thumbnails: URL?) throws -> Obj {
    let asset = AVURLAsset(url: url), videos = asset.tracks(withMediaType: .video), audios = asset.tracks(withMediaType: .audio)
    guard let video = videos.first else { throw RenderError("Export has no video track.") }
    let duration = CMTimeGetSeconds(video.timeRange.duration)
    var result: Obj = ["duration_seconds": duration, "fps": video.nominalFrameRate, "width": abs(video.naturalSize.width), "height": abs(video.naturalSize.height), "audio_tracks": audios.count]
    if let descriptions = video.formatDescriptions as? [CMFormatDescription], let d = descriptions.first {
        let code = CMFormatDescriptionGetMediaSubType(d)
        result["video_codec"] = String(bytes: [UInt8((code >> 24) & 255), UInt8((code >> 16) & 255), UInt8((code >> 8) & 255), UInt8(code & 255)], encoding: .ascii) ?? "unknown"
    }
    if let thumbnails = thumbnails {
        let generator = AVAssetImageGenerator(asset: asset); generator.appliesPreferredTrackTransform = true
        for (index, fraction) in [0.02, 0.5, 0.97].enumerated() {
            let image = try generator.copyCGImage(at: CMTime(seconds: duration * fraction, preferredTimescale: 600), actualTime: nil)
            let data = NSBitmapImageRep(cgImage: image).representation(using: .png, properties: [:])!
            try data.write(to: thumbnails.appendingPathComponent("preview_\(index + 1).png"))
        }
    }
    return result
}
func main() throws {
    let args = CommandLine.arguments
    if args.count == 4 && args[1] == "--inspect" {
        let result = try inspect(URL(fileURLWithPath: args[2]), thumbnails: URL(fileURLWithPath: args[3]))
        print(String(data: try JSONSerialization.data(withJSONObject: result, options: [.sortedKeys]), encoding: .utf8)!)
        return
    }
    guard args.count == 2 else { throw RenderError("Pass one prepared local render job JSON.") }
    let job = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: args[1]))) as! Obj
    let directory = URL(fileURLWithPath: text(job, "work_dir")), plan = object(job, "plan")
    let fps = Int32(number(object(plan, "format"), "fps")), total = Int(number(object(plan, "format"), "duration_frames"))
    if let command = job["software_command"] as? [String] {
        var prepared = job
        var voiceEntries = objects(job, "voice_entries")
        if job["voice_enabled"] as? Bool == true {
            for scene in objects(plan, "scenes") where text(scene, "_local_voice").isEmpty && !text(object(scene, "voiceover"), "text").isEmpty {
                for (i, cue) in objects(scene, "captions").enumerated() {
                    let path = directory.appendingPathComponent(text(scene, "scene_id") + "_speech_\(i).caf")
                    let duration = try speech(text(cue, "text"), language: text(plan, "language"), voiceName: job["voice_name"] as? String, path: path, budget: (number(cue, "end_frame") - number(cue, "start_frame")) / Double(fps))
                    let source = try AVAudioFile(forReading: path)
                    let buffer = AVAudioPCMBuffer(pcmFormat: source.processingFormat, frameCapacity: AVAudioFrameCount(source.length))!
                    try source.read(into: buffer)
                    let wav = path.deletingPathExtension().appendingPathExtension("wav")
                    do {
                        let target = try AVAudioFile(forWriting: wav, settings: [AVFormatIDKey: kAudioFormatLinearPCM, AVSampleRateKey: source.processingFormat.sampleRate, AVNumberOfChannelsKey: 1, AVLinearPCMBitDepthKey: 16, AVLinearPCMIsFloatKey: false], commonFormat: .pcmFormatFloat32, interleaved: false)
                        try target.write(from: buffer)
                    }
                    voiceEntries.append(["path": wav.path, "start_seconds": number(cue, "start_frame") / Double(fps), "duration_seconds": duration, "gain": 1])
                }
            }
        }
        prepared["voice_entries"] = voiceEntries
        try JSONSerialization.data(withJSONObject: prepared).write(to: URL(fileURLWithPath: args[1]))
        let process = Process(); process.executableURL = URL(fileURLWithPath: command[0]); process.arguments = Array(command.dropFirst())
        let pipe = Pipe(); process.standardInput = pipe; process.standardError = FileHandle.standardError
        try process.run()
        do {
            for scene in objects(plan, "scenes") {
                log("Local scene: " + text(scene, "scene_id"))
                let imagePath = text(scene, "_local_image")
                try renderScene(scene, plan, directory.appendingPathComponent(text(scene, "scene_id") + ".unused.mp4"), imagePath.isEmpty ? nil : URL(fileURLWithPath: imagePath), sink: pipe.fileHandleForWriting)
            }
            try pipe.fileHandleForWriting.close()
            process.waitUntilExit()
            guard process.terminationStatus == 0 else { throw RenderError("Local software encoder failed.") }
        } catch { try? pipe.fileHandleForWriting.close(); if process.isRunning { process.terminate() }; throw error }
        let output = directory.appendingPathComponent("video.mp4")
        var receipt = try inspect(output, thumbnails: nil)
        receipt["output"] = output.path; receipt["voice_enabled"] = job["voice_enabled"]
        receipt["voice_entries"] = voiceEntries; receipt["backend"] = "local FFmpeg 8 libraries / libx264 / AAC"
        receipt["music_mode"] = job["music_mode"]
        try JSONSerialization.data(withJSONObject: receipt, options: [.prettyPrinted, .sortedKeys]).write(to: directory.appendingPathComponent("receipt.json"))
        log("Rendered: " + output.path)
        return
    }
    let useVoice = job["voice_enabled"] as? Bool ?? true
    let composition = AVMutableComposition()
    let videoTrack = composition.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
    let voiceTrack = composition.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
    var sceneReceipts: [Obj] = []
    for scene in objects(plan, "scenes") {
        let sid = text(scene, "scene_id"), start = Int(number(scene, "start_frame")), length = Int(number(scene, "duration_frames"))
        log("Rendering \(sid) (\(length) frames)")
        let clip = directory.appendingPathComponent(sid + ".mp4")
        let imagePath = text(scene, "_local_image")
        try renderScene(scene, plan, clip, imagePath.isEmpty ? nil : URL(fileURLWithPath: imagePath))
        let source = AVURLAsset(url: clip)
        guard let vt = source.tracks(withMediaType: .video).first else { throw RenderError("Scene video missing.") }
        try videoTrack.insertTimeRange(CMTimeRange(start: .zero, duration: time(length, fps)), of: vt, at: time(start, fps))
        var receipt: Obj = ["scene_id": sid, "visual_path": clip.path, "duration_frames": length]
        if useVoice && !text(object(scene, "voiceover"), "text").isEmpty {
            let localVoice = text(scene, "_local_voice")
            let voiceURL: URL
            if !localVoice.isEmpty { voiceURL = URL(fileURLWithPath: localVoice) }
            else {
                let speechComposition = AVMutableComposition()
                let speechTrack = speechComposition.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
                for (index, cue) in objects(scene, "captions").enumerated() {
                    let cueStart = Int(number(cue, "start_frame")) - start, cueEnd = Int(number(cue, "end_frame")) - start
                    let path = directory.appendingPathComponent("\(sid)_speech_\(index).caf")
                    let duration = try speech(text(cue, "text"), language: text(plan, "language"), voiceName: job["voice_name"] as? String, path: path, budget: Double(cueEnd - cueStart) / Double(fps))
                    let asset = AVURLAsset(url: path)
                    guard let track = asset.tracks(withMediaType: .audio).first else { throw RenderError("Speech audio missing.") }
                    try speechTrack.insertTimeRange(CMTimeRange(start: .zero, duration: CMTime(seconds: duration, preferredTimescale: 44100)), of: track, at: time(cueStart, fps))
                }
                voiceURL = directory.appendingPathComponent(sid + "_narration.m4a")
                try export(speechComposition, to: voiceURL, preset: AVAssetExportPresetAppleM4A, type: .m4a, duration: time(length, fps))
            }
            let asset = AVURLAsset(url: voiceURL)
            guard let track = asset.tracks(withMediaType: .audio).first else { throw RenderError("Local narration has no audio track.") }
            let duration = min(CMTimeGetSeconds(track.timeRange.duration), Double(length) / Double(fps))
            if CMTimeGetSeconds(track.timeRange.duration) > Double(length) / Double(fps) + 0.02 { throw RenderError("Narration exceeds scene duration.") }
            try voiceTrack.insertTimeRange(CMTimeRange(start: .zero, duration: CMTime(seconds: duration, preferredTimescale: 44100)), of: track, at: time(start, fps))
            receipt["voice_path"] = voiceURL.path; receipt["voice_duration_frames"] = min(length, Int(ceil(duration * Double(fps))))
            receipt["voice_alignment"] = localVoice.isEmpty ? "cue_synthesis" : "provided_audio"
        }
        sceneReceipts.append(receipt)
    }
    let musicMode = text(job, "music_mode", "synthesized")
    var musicPath: String?; var parameters: [AVAudioMixInputParameters] = []
    if musicMode != "none" {
        let url: URL
        if musicMode == "existing" { url = URL(fileURLWithPath: text(job, "music_path")) }
        else { url = directory.appendingPathComponent("local_music.wav"); try bed(url, seconds: Double(total) / Double(fps)) }
        let asset = AVURLAsset(url: url)
        guard let track = asset.tracks(withMediaType: .audio).first else { throw RenderError("Music has no audio track.") }
        let mt = composition.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
        let full = time(total, fps); var position = CMTime.zero
        guard CMTimeGetSeconds(track.timeRange.duration) > 0 else { throw RenderError("Empty music audio.") }
        while CMTimeCompare(position, full) < 0 {
            let remaining = CMTimeSubtract(full, position), span = CMTimeMinimum(remaining, track.timeRange.duration)
            if musicMode == "existing" && CMTimeCompare(position, .zero) > 0 && object(plan, "creative")["music_loop"] as? Bool != true { throw RenderError("Existing music is too short and looping is disabled.") }
            try mt.insertTimeRange(CMTimeRange(start: .zero, duration: span), of: track, at: position); position = CMTimeAdd(position, span)
        }
        let parameter = AVMutableAudioMixInputParameters(track: mt)
        let gain = Float(pow(10, number(object(plan, "creative"), "music_gain_db", -22) / 20))
        parameter.setVolume(gain, at: .zero); parameters.append(parameter); musicPath = url.path
    }
    let mix = AVMutableAudioMix(); mix.inputParameters = parameters
    let output = directory.appendingPathComponent("video.mp4")
    try export(composition, to: output, preset: AVAssetExportPresetHighestQuality, type: .mp4, duration: time(total, fps), mix: mix)
    var result = try inspect(output, thumbnails: directory)
    result["output"] = output.path; result["scenes"] = sceneReceipts; result["voice_enabled"] = useVoice
    result["music_path"] = musicPath ?? NSNull(); result["music_mode"] = musicMode
    try JSONSerialization.data(withJSONObject: result, options: [.prettyPrinted, .sortedKeys]).write(to: directory.appendingPathComponent("receipt.json"))
    log("Rendered: \(output.path)")
}
do { try main() } catch { log("Render failed: \(error)"); exit(1) }
