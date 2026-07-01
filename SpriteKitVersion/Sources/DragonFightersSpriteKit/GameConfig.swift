import Foundation
import CoreGraphics

let gameWidth: CGFloat = 1200
let gameHeight: CGFloat = 720
let playerSize: CGFloat = 80
let groundY: CGFloat = 72
let maxHealth: CGFloat = 10000

enum SpriteState: String, CaseIterable {
    case idle, attack, damage, fusion, defense, charge, punch, kick

    var frameCount: Int {
        switch self {
        case .idle, .fusion, .charge: return 2
        default: return 1
        }
    }

    var animationDuration: TimeInterval {
        switch self {
        case .idle: return 0.30
        case .charge, .fusion: return 0.12
        case .damage: return 0.10
        default: return 0.08
        }
    }
}

struct FormProfile: Hashable {
    let id: String
    let displayName: String
    let damageMultiplier: CGFloat
    let auraColor: CGColor
}

struct CharacterProfile: Hashable {
    let id: String
    let displayName: String
    let forms: [FormProfile]

    static let goku = CharacterProfile(
        id: "goku",
        displayName: "Goku",
        forms: Forms.saiyan
    )

    static let vegeta = CharacterProfile(
        id: "vegeta",
        displayName: "Vegeta",
        forms: Forms.saiyan
    )

    static let piccolo = CharacterProfile(
        id: "piccolo",
        displayName: "Piccolo",
        forms: [Forms.base, Forms.orangePiccolo, Forms.hugeOrangePiccolo]
    )

    static let supported: [CharacterProfile] = [.goku, .vegeta, .piccolo]
}

enum Forms {
    static let base = FormProfile(id: "base", displayName: "Base", damageMultiplier: 1.0, auraColor: CGColor(red: 1, green: 1, blue: 1, alpha: 0.55))
    static let ssj = FormProfile(id: "ssj", displayName: "SSJ", damageMultiplier: 1.25, auraColor: CGColor(red: 1, green: 0.86, blue: 0.05, alpha: 0.70))
    static let ssj2 = FormProfile(id: "ssj2", displayName: "SSJ2", damageMultiplier: 1.5, auraColor: CGColor(red: 1, green: 0.92, blue: 0.15, alpha: 0.75))
    static let ssj3 = FormProfile(id: "ssj3", displayName: "SSJ3", damageMultiplier: 1.8, auraColor: CGColor(red: 1, green: 0.88, blue: 0.05, alpha: 0.75))
    static let ssj4 = FormProfile(id: "ssj4", displayName: "SSJ4", damageMultiplier: 2.1, auraColor: CGColor(red: 0.95, green: 0.05, blue: 0.14, alpha: 0.70))
    static let god = FormProfile(id: "god", displayName: "God", damageMultiplier: 2.4, auraColor: CGColor(red: 1, green: 0.12, blue: 0.18, alpha: 0.75))
    static let blue = FormProfile(id: "blue", displayName: "Blue", damageMultiplier: 2.7, auraColor: CGColor(red: 0.10, green: 0.75, blue: 1, alpha: 0.75))
    static let orangePiccolo = FormProfile(id: "orange_piccolo", displayName: "Orange Piccolo", damageMultiplier: 2.8, auraColor: CGColor(red: 1, green: 0.42, blue: 0, alpha: 0.75))
    static let hugeOrangePiccolo = FormProfile(id: "huge_orange_piccolo", displayName: "Huge Orange Piccolo", damageMultiplier: 3.4, auraColor: CGColor(red: 1, green: 0.30, blue: 0, alpha: 0.82))

    static let saiyan: [FormProfile] = [base, ssj, ssj2, ssj3, ssj4, god, blue]
}
