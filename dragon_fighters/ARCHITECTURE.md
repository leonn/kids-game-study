# Dragon Fighters module guide

The game has deliberately small module boundaries so future features have one clear home:

- `game_config.py`: shared dimensions, combat constants, character and transformation data.
- `character_selection.py`: character chooser only.
- `stage_selection.py`: map data, procedural arena rendering, and map chooser only.
- `game_ui.py`: heads-up display bars, labels, controls, and clash overlay.
- `fighter.py`: the `Fighter` state façade; it delegates behavior to the focused player modules.
- `player_dynamics.py`: movement, damage, transformation, fusion, and per-frame state updates.
- `player_actions.py`: direct actions such as punches, kicks, beams, wind hit, and teleport.
- `player_specials.py`: cinematic and character-specific special moves.
- `player_animation.py`: sprite discovery, animation state transitions, and fighter rendering.
- `effects.py`: small reusable visual effects.
- `dragon_fighters.py`: application composition root and battle loop.

Import direction is one way: the composition root imports feature modules, and player feature
modules import only configuration/effects. This avoids circular imports and keeps dependencies
simple. Add a new move to `player_actions.py` or `player_specials.py`; add only its state fields
to `Fighter.__init__` when needed.
