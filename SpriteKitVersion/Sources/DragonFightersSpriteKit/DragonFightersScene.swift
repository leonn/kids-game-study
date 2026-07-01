import Foundation
import SpriteKit

@MainActor
final class DragonFightersScene: SKScene {
    private var player1: FighterNode!
    private var player2: FighterNode!
    private var pressedKeys = Set<String>()
    private var lastUpdate: TimeInterval = 0
    private let ui = SKLabelNode(fontNamed: "Menlo-Bold")

    override func didMove(to view: SKView) {
        size = CGSize(width: gameWidth, height: gameHeight)
        scaleMode = .aspectFit
        backgroundColor = SKColor(red: 0.05, green: 0.08, blue: 0.13, alpha: 1)
        setupArena()
        player1 = FighterNode(profile: .goku, position: CGPoint(x: 220, y: groundY), facing: 1)
        player2 = FighterNode(profile: .vegeta, position: CGPoint(x: 980, y: groundY), facing: -1)
        addChild(player1)
        addChild(player2)
        setupUI()
    }

    private func setupArena() {
        let sky = SKShapeNode(rectOf: CGSize(width: gameWidth, height: gameHeight))
        sky.fillColor = SKColor(red: 0.06, green: 0.10, blue: 0.20, alpha: 1)
        sky.strokeColor = .clear
        sky.position = CGPoint(x: gameWidth / 2, y: gameHeight / 2)
        sky.zPosition = -10
        addChild(sky)

        let floor = SKShapeNode(rect: CGRect(x: 0, y: 0, width: gameWidth, height: groundY))
        floor.fillColor = SKColor(red: 0.24, green: 0.18, blue: 0.12, alpha: 1)
        floor.strokeColor = SKColor(red: 0.95, green: 0.70, blue: 0.22, alpha: 1)
        floor.lineWidth = 3
        floor.zPosition = -5
        addChild(floor)
    }

    private func setupUI() {
        ui.fontSize = 15
        ui.fontColor = .white
        ui.horizontalAlignmentMode = .left
        ui.verticalAlignmentMode = .top
        ui.position = CGPoint(x: 16, y: gameHeight - 16)
        ui.numberOfLines = 4
        addChild(ui)
    }

    override func update(_ currentTime: TimeInterval) {
        let dt = lastUpdate == 0 ? 1.0 / 60.0 : min(currentTime - lastUpdate, 1.0 / 20.0)
        lastUpdate = currentTime
        applyInput(deltaTime: dt)
        player1.update(deltaTime: dt, arena: size)
        player2.update(deltaTime: dt, arena: size)
        updateFacing()
        ui.text = "P1 WASD move/fly, F punch, G kick, R transform, T golden dragon fist\nP2 arrows move/fly, J punch, K kick, L transform, O special\nP1 HP \(Int(player1.health)) KI \(Int(player1.ki))   P2 HP \(Int(player2.health)) KI \(Int(player2.ki))"
    }

    private func applyInput(deltaTime: TimeInterval) {
        let speed: CGFloat = 390
        player1.velocity.dx = 0
        player2.velocity.dx = 0

        if pressedKeys.contains("a") { player1.velocity.dx = -speed }
        if pressedKeys.contains("d") { player1.velocity.dx = speed }
        if pressedKeys.contains("w") { player1.isFlying = true; player1.velocity.dy = speed }
        else if pressedKeys.contains("s") { player1.isFlying = true; player1.velocity.dy = -speed }
        else { player1.isFlying = false }

        if pressedKeys.contains("left") { player2.velocity.dx = -speed }
        if pressedKeys.contains("right") { player2.velocity.dx = speed }
        if pressedKeys.contains("up") { player2.isFlying = true; player2.velocity.dy = speed }
        else if pressedKeys.contains("down") { player2.isFlying = true; player2.velocity.dy = -speed }
        else { player2.isFlying = false }

        if pressedKeys.contains("c") { player1.charge() }
        if pressedKeys.contains("m") { player2.charge() }
    }

    private func updateFacing() {
        player1.facing = player1.position.x <= player2.position.x ? 1 : -1
        player2.facing = player2.position.x <= player1.position.x ? 1 : -1
    }

    #if os(macOS)
    override var acceptsFirstResponder: Bool { true }

    override func keyDown(with event: NSEvent) {
        let key = normalizedKey(event)
        if !pressedKeys.contains(key) {
            handleTap(key)
        }
        pressedKeys.insert(key)
    }

    override func keyUp(with event: NSEvent) {
        pressedKeys.remove(normalizedKey(event))
    }

    private func normalizedKey(_ event: NSEvent) -> String {
        switch event.keyCode {
        case 123: return "left"
        case 124: return "right"
        case 125: return "down"
        case 126: return "up"
        default: return event.charactersIgnoringModifiers?.lowercased() ?? ""
        }
    }
    #endif

    private func handleTap(_ key: String) {
        switch key {
        case "f": player1.punch(opponent: player2)
        case "g": player1.kick(opponent: player2)
        case "r": player1.transformNext()
        case "t": dragonFist(from: player1, to: player2)
        case "j": player2.punch(opponent: player1)
        case "k": player2.kick(opponent: player1)
        case "l": player2.transformNext()
        case "o": dragonFist(from: player2, to: player1)
        default: break
        }
    }

    private func dragonFist(from attacker: FighterNode, to defender: FighterNode) {
        attacker.setState(.attack, force: true)
        let path = CGMutablePath()
        let start = CGPoint(x: attacker.position.x + attacker.facing * 36, y: attacker.position.y + playerSize * 0.62)
        let end = CGPoint(x: defender.position.x, y: defender.position.y + playerSize * 0.55)
        path.move(to: start)
        path.addCurve(to: end,
                      control1: CGPoint(x: start.x + attacker.facing * 180, y: start.y + 180),
                      control2: CGPoint(x: end.x - attacker.facing * 180, y: end.y - 120))

        let dragon = GoldenDragonNode(facing: attacker.facing)
        dragon.position = start
        dragon.zPosition = 30
        addChild(dragon)
        dragon.run(SKAction.sequence([
            SKAction.follow(path, asOffset: false, orientToPath: false, duration: 0.55),
            SKAction.run { defender.takeDamage(180 * attacker.currentForm.damageMultiplier) },
            SKAction.run { self.impact(at: end) },
            SKAction.removeFromParent()
        ]))
    }

    private func impact(at point: CGPoint) {
        let flash = SKShapeNode(circleOfRadius: 36)
        flash.position = point
        flash.fillColor = SKColor(red: 1, green: 0.82, blue: 0.05, alpha: 0.65)
        flash.strokeColor = .orange
        flash.lineWidth = 5
        flash.zPosition = 40
        addChild(flash)
        flash.run(SKAction.sequence([
            SKAction.group([SKAction.scale(to: 4.2, duration: 0.24), SKAction.fadeOut(withDuration: 0.24)]),
            SKAction.removeFromParent()
        ]))
    }
}
