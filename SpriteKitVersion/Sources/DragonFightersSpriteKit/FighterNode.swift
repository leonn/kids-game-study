import Foundation
import SpriteKit

@MainActor
final class FighterNode: SKNode {
    let profile: CharacterProfile
    private(set) var formIndex: Int = 0
    private(set) var health: CGFloat = maxHealth
    private(set) var ki: CGFloat = 0
    var facing: CGFloat = 1 { didSet { sprite.xScale = abs(sprite.xScale) * facing } }
    var velocity = CGVector(dx: 0, dy: 0)
    var isDefending = false
    var isFlying = false

    private let sprite = SKSpriteNode()
    private let aura = SKShapeNode(ellipseOf: CGSize(width: 96, height: 112))
    private let label = SKLabelNode(fontNamed: "Menlo-Bold")
    private var currentState: SpriteState = .idle

    var currentForm: FormProfile { profile.forms[formIndex] }
    var hurtBox: CGRect { CGRect(x: position.x - playerSize / 2, y: position.y, width: playerSize, height: playerSize) }

    init(profile: CharacterProfile, position: CGPoint, facing: CGFloat) {
        self.profile = profile
        super.init()
        self.position = position
        self.facing = facing
        setupNodes()
        setState(.idle)
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) has not been implemented") }

    private func setupNodes() {
        aura.strokeColor = .clear
        aura.lineWidth = 3
        aura.alpha = 0
        aura.position = CGPoint(x: 0, y: playerSize / 2)
        addChild(aura)

        sprite.size = CGSize(width: playerSize, height: playerSize)
        sprite.anchorPoint = CGPoint(x: 0.5, y: 0.0)
        sprite.xScale = facing
        addChild(sprite)

        label.fontSize = 15
        label.fontColor = .white
        label.horizontalAlignmentMode = .center
        label.position = CGPoint(x: 0, y: playerSize + 12)
        addChild(label)
    }

    func setState(_ state: SpriteState, force: Bool = false) {
        if currentState == state && !force { return }
        currentState = state
        removeAction(forKey: "sprite-animation")
        let textures = SpriteAssetStore.shared.frames(character: profile, form: currentForm, state: state)
        guard let first = textures.first else { return }
        sprite.texture = first
        if textures.count > 1 {
            let animate = SKAction.animate(with: textures, timePerFrame: state.animationDuration, resize: false, restore: false)
            sprite.run(SKAction.repeatForever(animate), withKey: "sprite-animation")
        }
        updateAura()
        updateLabel()
    }

    func transformNext() {
        guard profile.forms.count > 1 else { return }
        formIndex = min(formIndex + 1, profile.forms.count - 1)
        health = min(maxHealth, health + 80)
        setState(.fusion, force: true)
        run(SKAction.sequence([
            SKAction.scale(to: 1.16, duration: 0.08),
            SKAction.scale(to: 1.0, duration: 0.12)
        ]))
    }

    func punch(opponent: FighterNode) {
        setState(.punch, force: true)
        if hurtBox.insetBy(dx: -28, dy: -8).intersects(opponent.hurtBox) {
            opponent.takeDamage(10 * currentForm.damageMultiplier)
            opponent.position.x += facing * 24
        }
    }

    func kick(opponent: FighterNode) {
        setState(.kick, force: true)
        if hurtBox.insetBy(dx: -38, dy: -8).intersects(opponent.hurtBox) {
            opponent.takeDamage(14 * currentForm.damageMultiplier)
            opponent.position.x += facing * 34
        }
    }

    func takeDamage(_ amount: CGFloat) {
        health = max(0, health - (isDefending ? amount * 0.3 : amount))
        setState(isDefending ? .defense : .damage, force: true)
        run(SKAction.sequence([
            SKAction.colorize(with: .red, colorBlendFactor: 0.55, duration: 0.04),
            SKAction.colorize(withColorBlendFactor: 0.0, duration: 0.09)
        ]))
    }

    func charge() {
        ki = min(100, ki + 0.9)
        setState(.charge)
    }

    func update(deltaTime: TimeInterval, arena: CGSize) {
        if !isFlying {
            velocity.dy -= 1500 * deltaTime
        }
        position.x += velocity.dx * deltaTime
        position.y += velocity.dy * deltaTime
        position.x = min(max(playerSize / 2, position.x), arena.width - playerSize / 2)
        if position.y <= groundY {
            position.y = groundY
            velocity.dy = max(0, velocity.dy)
        }
        updateLabel()
        if abs(velocity.dx) < 1, !isDefending, currentState != .charge {
            setState(.idle)
        }
    }

    private func updateAura() {
        let active = formIndex > 0 || currentState == .charge || currentState == .fusion
        aura.strokeColor = SKColor(cgColor: currentForm.auraColor) ?? .yellow
        aura.alpha = active ? 0.85 : 0
        if active && aura.action(forKey: "pulse") == nil {
            aura.run(SKAction.repeatForever(SKAction.sequence([
                SKAction.scale(to: 1.12, duration: 0.18),
                SKAction.scale(to: 0.92, duration: 0.18)
            ])), withKey: "pulse")
        }
    }

    private func updateLabel() {
        label.text = "\(profile.displayName) \(currentForm.displayName)"
    }
}
