import AVFoundation
import Foundation

struct CommandMsg: Decodable {
    let cmd: String
    let id: Int?
    let text: String?
    let character: String?
}

struct VoiceProfile {
    let voice: AVSpeechSynthesisVoice?
    let rate: Float
    let pitch: Float
}

final class CharacterVoiceDaemon: NSObject, AVSpeechSynthesizerDelegate {
    let synth = AVSpeechSynthesizer()
    var profiles: [String: VoiceProfile] = [:]
    var activeId: Int?

    override init() {
        super.init()
        synth.delegate = self
        setupProfiles()
        print("READY")
        fflush(stdout)
    }

    private func findVoice(containing substr: String, minQuality: Int = 1) -> AVSpeechSynthesisVoice? {
        let all = AVSpeechSynthesisVoice.speechVoices().filter { $0.language.hasPrefix("en") }
        return all.first(where: {
            $0.identifier.lowercased().contains(substr.lowercased()) && $0.quality.rawValue >= minQuality
        })
    }

    private func setupProfiles() {
        let siriMartha = findVoice(containing: "siri.natural", minQuality: 2)
            ?? findVoice(containing: "siri", minQuality: 2)
            ?? AVSpeechSynthesisVoice(language: "en-GB")

        let gryphonMale = findVoice(containing: "gryphon-neural", minQuality: 2)
            ?? findVoice(containing: "daniel")
            ?? AVSpeechSynthesisVoice(language: "en-GB")

        let danielMale = AVSpeechSynthesisVoice(identifier: "com.apple.voice.compact.en-GB.Daniel")
            ?? findVoice(containing: "daniel")
            ?? gryphonMale

        let samanthaUS = AVSpeechSynthesisVoice(identifier: "com.apple.voice.compact.en-US.Samantha")
            ?? findVoice(containing: "samantha")
            ?? AVSpeechSynthesisVoice(language: "en-US")

        // 1. Chief Mei Lin: Sharp, warm, poised female Siri Neural voice
        profiles["mei"] = VoiceProfile(voice: siriMartha, rate: 0.50, pitch: 1.00)

        // 2. Narrator: Cinematic, dramatic male Gryphon Neural voice
        profiles["narrator"] = VoiceProfile(voice: gryphonMale, rate: 0.49, pitch: 0.96)

        // 3. Marcus Vance: Slick, low, smug corporate male voice
        profiles["vance"] = VoiceProfile(voice: danielMale, rate: 0.47, pitch: 0.88)

        // 4. Pip (AI Detective Corgi): Bright, cheerful, upbeat American partner voice
        profiles["pip"] = VoiceProfile(voice: samanthaUS, rate: 0.52, pitch: 1.16)

        for (key, prof) in profiles {
            let vid = prof.voice?.identifier ?? "default"
            FileHandle.standardError.write(Data("[CharacterVoice] \(key) -> \(vid)\n".utf8))
        }
    }

    private func finishActive() {
        if let id = activeId {
            activeId = nil
            print("DONE \(id)")
            fflush(stdout)
        }
    }

    func handle(_ msg: CommandMsg) {
        if msg.cmd == "stop" {
            if synth.isSpeaking {
                synth.stopSpeaking(at: .immediate)
            }
            finishActive()
            return
        }
        if msg.cmd == "speak", let id = msg.id, let text = msg.text {
            if synth.isSpeaking {
                synth.stopSpeaking(at: .immediate)
            }
            finishActive()
            activeId = id

            let role = (msg.character ?? "pip").lowercased()
            let profile = profiles[role] ?? profiles["pip"]!

            let utter = AVSpeechUtterance(string: text)
            utter.voice = profile.voice
            utter.rate = profile.rate
            utter.pitchMultiplier = profile.pitch
            synth.speak(utter)
        }
    }

    func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didFinish utterance: AVSpeechUtterance) {
        finishActive()
    }

    func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didCancel utterance: AVSpeechUtterance) {
        finishActive()
    }
}

let daemon = CharacterVoiceDaemon()

DispatchQueue.global(qos: .userInteractive).async {
    while let line = readLine() {
        guard let data = line.data(using: .utf8),
              let msg = try? JSONDecoder().decode(CommandMsg.self, from: data) else {
            continue
        }
        DispatchQueue.main.async {
            daemon.handle(msg)
        }
    }
    exit(0)
}

RunLoop.main.run()
