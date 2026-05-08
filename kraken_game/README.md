Kraken - Starter pgzero game

This folder contains a minimal starter for the Kraken sea game.

Run
---
Install pgzero if needed:

```
pip install pgzero
```

Run the game:

```
./run.sh
# or
pgzrun kraken_game/kraken.py
```

Where to add assets
---
- Put ship, pirate, treasure and boss images in `kraken_game/images/` (e.g. `ship.png`).
- Put sound files in `kraken_game/audio/`.
You can generate simple placeholder images with:

```
python3 kraken_game/generate_assets.py
```

Save file
---
The game save (`kraken_save.json`) will be created inside the `kraken_game` folder.

Next steps
---
- Add image files to `images/` and replace primitive drawings with `Actor` usage.
- Add sounds and music using `sounds` or `music` from pgzero.
- Add more enemies, levels, and shop items.
