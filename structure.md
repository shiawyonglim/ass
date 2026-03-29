# Lunar Phase: Blood Manor — Architecture & Structure

## 🌒 The Core Idea
*Lunar Phase: Blood Manor* is a procedurally generated, first-person horror exploration game inspired by the board game *Betrayal at House on the Hill*. 
The game operates in two distinct phases:
1. **The Exploration Phase (Level 1)**: Players explore an endlessly generating haunted mansion. Entering door frames dynamically instantiates colorful, bizarre new rooms. Along the way, players collect Items (stat boosts), trigger Events (stat-checking dice rolls), and pull Omens (cursed objects).
2. **The Haunt Phase (Level 2)**: Every Omen drawn forces a 6-die "Haunt Roll". If the roll fails, the game permanently transitions into Level 2. The entire maze state is serialized to JSON and rebuilt in a darkened, corrupted lighting scheme. A horrifying Lunar Boss spawn to hunt the player, who must desperately find and interact with 3 randomly scattered Ritual Altars to win before their health drains to 0. (this pasrt is not yet implemented)

---

## ⚙️ How the App Works (The Game Loop)
1. You run `main.py`, which initializes the Ursina game engine, builds the Origin room, and gives the player camera control.
2. The `MapGenerator` constantly casts ray-checks. When the player steps through a glowing door archway, the system does math to determine the next grid coordinate, randomly selects a room from the pool, and spawns it in physically while opening the correct doorways.
3. Every new room forces a UI dice roll determining if it contains loot or an interactive event.
4. The `GameManager` enforces Manhattan-distance occlusion culling—any rooms more than 2 grid spaces away from you are disabled to sustain ultra-high 60+ FPS performance even if the mansion becomes 100+ rooms large.
5. If the Haunt limit is breached, `GameManager` locks the screen, dumps your inventory, stats, and the entire coordinates of the maze into `level_data/game_state.json`.
6. `level_1` is killed, and `level_2_init.py` boots up. It reads the JSON, rebuilds the exact maze you were just in but in a nightmare mode, and drops a boss AI directly into the engine to hunt you.

---

## 📁 File Structure & Explanations

### Root Directory
* **`main.py`**: The game's primary master bootloader. Runs Phase 1 (The Exploration Phase), creates the player controller, instantiates the HUD, and runs the main Update loop.
* **`synthesize_assets.py`**: A custom mathematical python script that manually generates 10 unique `.wav` audio files (ambient drones, pick-up sparkles, victory chords) and a 3D `.obj` model for the boss so you do not have to download assets off the internet.
* **`verify_assets.py`**: A diagnostic script you can run in your terminal to check if any custom `.wav` or `.gltf` asset overrides are missing from the `assets/` folders.

### `core_logic/` (The Engine Brain)
* **`GameManager.py`**: The orchestrator. It listens for interactions, manages your stats, executes occlusion culling to prevent lag, and handles the transition from Level 1 to Level 2 via JSON exporting.
* **`MapGenerator.py`**: Contains the complex math needed to infinitely generate rooms on a grid cleanly. Spawns physical doorways, spawns interactive loot orbs, and logs coordinates.
* **`CardData.py`**: The database container defining every single Omen, Item, Event, and Boss type in the game along with their respective stat penalties/awards and lore text.
* **`CardUI.py`**: The dynamic 3D screen overlay that handles drawing interactive UI cards when you find loot, as well as animating the complex floating 3D dice during a stat or haunt roll.
* **`HUD_Manager.py`**: Controls the on-screen overlays during gameplay: The dynamic real-time Minimap tracking your path, the stat trackers, and the cinematic Lore text that prints to screen when you enter new rooms.
* **`PlayerController.py`**: Standardized first-person movement setup tracking your `Speed`, `Might`, `Sanity`, and `Knowledge`.
* **`AudioVisualFX.py`**: Orchestrates floating dust, bioluminescent spores, and glowing runes dynamically into specific rooms.
* **`AssetManager.py`**: A custom loader that safely attempts to wrap external `.wav` strings and 3D models into your game. If files are missing, it fails silently, guaranteeing your game never crashes.

### `level_data/` (The Final Boss Phase)
* **`level_2_init.py`**: The bootloader for Phase 2. Deserializes `game_state.json`, rebuilds the maze in nightmare mode, enforces occlusion culling, spawns the Boss AI, and tracks the 3 Victory Altars. (Also contains a hidden 'U' press wallhack capability for testing!)
* **`boss_ai.py`**: The brain of the Lunar Boss. Uses math to actively chase the player's 3D coordinate through the corrupted rooms.
* **`game_state.json`**: An automatically generated file that bridges data securely between Phase 1 and Phase 2.

### `prefabs/` (The Physical Objects)
* **`rooms.py`**: Defines the physical walls, ceilings, floors, bounding boxes, and decorations of the 8 deeply themed, uniquely colored procedural rooms (e.g. Sanguine Kitchen, Fungal Conservatory).
* **`items.py`**: Handles the physical generation of the interactive glowing loot orbs hovering in the center of rooms.

### `assets/` (External Resources)
* **`audio/`**: Folder containing all the synthesized `.wav` sound designs for the game.
* **`models/`**: Folder containing the `boss.obj` file utilized by the hunting monster.

---

## 🚀 What Needs to Be Implemented Next?

While the core game mechanics and systems are 100% finished, the game currently lacks **metagame polish and diverse AI**:

1. **Main Menu Ecosystem**: `main.py` throws you directly into the game. We need an actual starting Title Screen `menu.py` with "Play Game" and "Options", and crucially, when you Win or Lose the game in Level 2, it should naturally boot you back to this Main Menu rather than just freezing the screen.
2. **Boss Pathfinding NavMesh**: Currently, the `boss_ai.py` paths directly toward the player in a straight line. Since the game is a procedural maze, the boss will occasionally get stuck on walls if you hide around complex corners. We need to implement an algorithmic pathfinding (e.g. A* Star navigation) grid for the AI to dynamically walk *around* corners perfectly.
3. **Diverse Boss Mechanics**: All 20 Bosses share the same "Find 3 Altars to win" mechanic and "Chase to drain health". It would dramatically elevate the horror design to build boss-specific mechanics (e.g., A weeping angel boss that only moves when you look away, or a boss where you have to find and shoot a specific "UV Flare Gun" item instead of Altars).
4. **Interactive Inventory Screen**: An actual pausing Full-Screen inventory (press 'TAB') to let you view the intricate details and lore of the unique Items and Omens you have collected, replacing the simple text list HUD.