// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "DragonFightersSpriteKit",
    platforms: [.macOS(.v13)],
    products: [
        .executable(name: "DragonFightersSpriteKit", targets: ["DragonFightersSpriteKit"])
    ],
    targets: [
        .executableTarget(
            name: "DragonFightersSpriteKit",
            resources: [.copy("Resources/Sprites")]
        )
    ]
)
