import Foundation
import SpriteKit
#if os(macOS)
import AppKit
#endif

@MainActor
final class SpriteAssetStore {
    static let shared = SpriteAssetStore()
    private let rootURL: URL?
    private var textureCache: [String: SKTexture] = [:]

    private init() {
        rootURL = Bundle.module.resourceURL?.appendingPathComponent("Sprites", isDirectory: true)
    }

    func frames(character: CharacterProfile, form: FormProfile, state: SpriteState) -> [SKTexture] {
        var output: [SKTexture] = []
        for frame in 0..<state.frameCount {
            if let texture = texture(characterID: character.id, formID: form.id, stateID: state.rawValue, frame: frame) {
                output.append(texture)
            }
        }

        if output.isEmpty, state == .punch {
            output = frames(character: character, form: form, state: .attack)
        }
        if output.isEmpty, state == .kick {
            output = frames(character: character, form: form, state: .attack)
        }
        if output.isEmpty, state != .idle {
            output = frames(character: character, form: form, state: .idle)
        }
        if output.isEmpty, let base = texture(characterID: character.id, formID: form.id, stateID: nil, frame: nil) {
            output = [base]
        }
        if output.isEmpty, let base = texture(characterID: character.id, formID: "base", stateID: "idle", frame: 0) {
            output = [base]
        }
        return output
    }

    func texture(characterID: String, formID: String, stateID: String?, frame: Int?) -> SKTexture? {
        let filename: String
        if let stateID, let frame {
            filename = "\(characterID)_\(formID)_\(stateID)_\(frame).png"
        } else {
            filename = "\(characterID)_\(formID).png"
        }
        if let cached = textureCache[filename] { return cached }
        guard let url = rootURL?.appendingPathComponent(filename), FileManager.default.fileExists(atPath: url.path) else {
            return nil
        }
        #if os(macOS)
        guard let image = NSImage(contentsOf: url) else { return nil }
        let texture = SKTexture(image: image)
        #else
        let texture = SKTexture(imageNamed: filename)
        #endif
        texture.filteringMode = .nearest
        textureCache[filename] = texture
        return texture
    }

    func hasSprites(for character: CharacterProfile, form: FormProfile) -> Bool {
        texture(characterID: character.id, formID: form.id, stateID: "idle", frame: 0) != nil ||
        texture(characterID: character.id, formID: form.id, stateID: nil, frame: nil) != nil
    }
}
