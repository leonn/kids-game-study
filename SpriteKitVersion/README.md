# Dragon Fighters SpriteKit Version

SpriteKit rewrite/scaffold for using ready-to-use PNG sprites directly.

## Asset convention

Put sprites in:
`SpriteKitVersion/Sources/DragonFightersSpriteKit/Resources/Sprites/`

Names must follow the existing game convention:

- `character_form.png`
- `character_form_state_frame.png`

Examples:

- `goku_base_idle_0.png`
- `goku_ssj4_attack_0.png`
- `goku_blue_charge_1.png`
- `vegeta_ssj_kick_0.png`
- `piccolo_huge_orange_piccolo_idle_0.png`

Supported states:
`idle`, `attack`, `damage`, `fusion`, `defense`, `charge`, `punch`, `kick`

Frame counts currently expected:
- idle: 2
- fusion: 2
- charge: 2
- all others: 1

Missing state fallback order:
`specific state -> attack for punch/kick -> idle -> character_form.png -> base idle`

## Import current or provided sprites

From this folder:

```bash
python3 tools/import_sprites.py ../assets --clear
```

When you provide final assets later:

```bash
python3 tools/import_sprites.py /path/to/ready-to-use-sprites --clear
```

## Run macOS SpriteKit demo

```bash
cd /Users/leonn/study/kids-game-study/SpriteKitVersion
swift run
```

Controls:
- P1: WASD move/fly, F punch, G kick, R transform, C charge, T golden dragon fist
- P2: arrows move/fly, J punch, K kick, L transform, M charge, O special

## Where to extend

- Add characters/forms: `Sources/DragonFightersSpriteKit/GameConfig.swift`
- Sprite loading/fallbacks: `Sources/DragonFightersSpriteKit/SpriteAssetStore.swift`
- Character behavior: `Sources/DragonFightersSpriteKit/FighterNode.swift`
- Scene/controls/specials: `Sources/DragonFightersSpriteKit/DragonFightersScene.swift`
- Golden dragon special: `Sources/DragonFightersSpriteKit/GoldenDragonNode.swift`

## iOS use

The gameplay files are pure SpriteKit except `AppMain.swift`, which is macOS app bootstrapping. For iOS:
1. Create an Xcode iOS Game project using SpriteKit.
2. Copy `GameConfig.swift`, `SpriteAssetStore.swift`, `FighterNode.swift`, `DragonFightersScene.swift`, `GoldenDragonNode.swift` into the app target.
3. Add the PNG sprite folder to the app bundle.
4. Replace `Bundle.module` in `SpriteAssetStore.swift` with `Bundle.main` for Xcode app targets.
