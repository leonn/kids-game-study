import SpriteKit

@MainActor
final class GoldenDragonNode: SKNode {
    init(facing: CGFloat) {
        super.init()
        xScale = facing
        buildBody()
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) has not been implemented") }

    private func buildBody() {
        let gold = SKColor(red: 1.0, green: 0.78, blue: 0.02, alpha: 1)
        let bright = SKColor(red: 1.0, green: 0.95, blue: 0.38, alpha: 1)
        let orange = SKColor(red: 1.0, green: 0.30, blue: 0.0, alpha: 1)
        let cream = SKColor(red: 1.0, green: 0.98, blue: 0.78, alpha: 1)

        for i in 0..<8 {
            let t = CGFloat(i) / 7.0
            let x = -CGFloat(i) * 24
            let y = sin(t * .pi * 2.4) * 24
            let r = 12 + t * 16
            let glow = SKShapeNode(circleOfRadius: r + 7)
            glow.position = CGPoint(x: x, y: y)
            glow.fillColor = orange
            glow.strokeColor = .clear
            glow.alpha = 0.78
            glow.zPosition = CGFloat(i)
            addChild(glow)

            let body = SKShapeNode(circleOfRadius: r)
            body.position = CGPoint(x: x, y: y)
            body.fillColor = i == 0 ? bright : gold
            body.strokeColor = bright
            body.lineWidth = 2
            body.zPosition = CGFloat(i) + 1
            addChild(body)

            let spinePath = CGMutablePath()
            spinePath.move(to: CGPoint(x: x - 4, y: y + r - 2))
            spinePath.addLine(to: CGPoint(x: x - 12, y: y + r + 16))
            spinePath.addLine(to: CGPoint(x: x + 10, y: y + r - 1))
            spinePath.closeSubpath()
            let spine = SKShapeNode(path: spinePath)
            spine.fillColor = orange
            spine.strokeColor = .clear
            spine.zPosition = CGFloat(i) + 2
            addChild(spine)
        }

        // Head + snout + jaws, built to read clearly as a dragon at game scale.
        let head = SKShapeNode(circleOfRadius: 32)
        head.position = .zero
        head.fillColor = gold
        head.strokeColor = orange
        head.lineWidth = 6
        head.zPosition = 20
        addChild(head)

        let upperJaw = polygon([CGPoint(x: 10, y: 16), CGPoint(x: 64, y: 22), CGPoint(x: 78, y: 8), CGPoint(x: 14, y: 0)], fill: gold, stroke: orange)
        let lowerJaw = polygon([CGPoint(x: 10, y: -16), CGPoint(x: 64, y: -22), CGPoint(x: 78, y: -8), CGPoint(x: 14, y: 0)], fill: gold, stroke: orange)
        upperJaw.zPosition = 21
        lowerJaw.zPosition = 21
        addChild(upperJaw)
        addChild(lowerJaw)

        for i in 0..<4 {
            let x = CGFloat(28 + i * 10)
            addChild(line(from: CGPoint(x: x, y: 11), to: CGPoint(x: x + 4, y: 1), color: cream, width: 4, z: 23))
            addChild(line(from: CGPoint(x: x, y: -11), to: CGPoint(x: x + 4, y: -1), color: cream, width: 4, z: 23))
        }

        addChild(line(from: CGPoint(x: -4, y: 18), to: CGPoint(x: -44, y: 42), color: cream, width: 7, z: 24))
        addChild(line(from: CGPoint(x: -4, y: -18), to: CGPoint(x: -44, y: -42), color: cream, width: 7, z: 24))
        addChild(line(from: CGPoint(x: 58, y: 6), to: CGPoint(x: 104, y: 28), color: cream, width: 2, z: 24))
        addChild(line(from: CGPoint(x: 58, y: -6), to: CGPoint(x: 104, y: -28), color: cream, width: 2, z: 24))

        let eye1 = SKShapeNode(circleOfRadius: 6)
        eye1.position = CGPoint(x: 18, y: 10)
        eye1.fillColor = .red
        eye1.strokeColor = .white
        eye1.lineWidth = 1
        eye1.zPosition = 25
        addChild(eye1)
        let eye2 = eye1.copy() as! SKShapeNode
        eye2.position = CGPoint(x: 18, y: -10)
        addChild(eye2)

        run(SKAction.repeatForever(SKAction.sequence([
            SKAction.scale(to: 1.08, duration: 0.08),
            SKAction.scale(to: 0.96, duration: 0.08)
        ])))
    }

    private func polygon(_ points: [CGPoint], fill: SKColor, stroke: SKColor) -> SKShapeNode {
        let path = CGMutablePath()
        path.move(to: points[0])
        for point in points.dropFirst() { path.addLine(to: point) }
        path.closeSubpath()
        let node = SKShapeNode(path: path)
        node.fillColor = fill
        node.strokeColor = stroke
        node.lineWidth = 4
        return node
    }

    private func line(from: CGPoint, to: CGPoint, color: SKColor, width: CGFloat, z: CGFloat) -> SKShapeNode {
        let path = CGMutablePath()
        path.move(to: from)
        path.addLine(to: to)
        let node = SKShapeNode(path: path)
        node.strokeColor = color
        node.lineWidth = width
        node.lineCap = .round
        node.zPosition = z
        return node
    }
}
