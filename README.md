# Lunar Phase: Blood Manor 🌕🩸

*An infinite, procedurally generated, first-person horror exploration game built entirely in Python using the Ursina Engine.*

Inspired by the board game *Betrayal at House on the Hill*, **Lunar Phase: Blood Manor** forces you to explore an endlessly generating, dark, and corrupted mansion. You must collect powerful Items, survive dangerous Event skill-checks, and risk drawing cursed Omens. Draw too many Omens, and the Haunt begins—plunging you into a terrifying boss chase where you must search the maze for Ritual Altars to escape alive.

---

## ✨ Key Features
* **100% Procedural Generation**: No two mansions are the same. Rooms construct themselves infinitely as you approach new doorways, building massive non-euclidean mazes on a grid.
* **Two-Phase Game Loop**: 
  * *Phase 1 (The Exploration)*: Moodily lit, atmospheric exploration and loot gathering.
  * *Phase 2 (The Haunt)*: High-adrenaline survival horror sequence driven by an imported JSON game state.
* **Cinematic UI Elements**: Bouncing 3D dice rolls for skill checks, screen-space LoreHUDs, and dynamic crosshair interaction systems.
* **Advanced Engine Tech**: Built-in Manhattan Distance occlusion culling ensures perfectly smooth 60+ FPS regardless of how massive the procedural mansion gets.
* **Original Asset Synthesis**: Features a built-in mathematical audio and 3D object generator (`synthesize_assets.py`) that instantly generates terrifying original drone sounds, spooky arpeggios, and custom `.obj` files natively on your hard drive.

---

## 🎮 How to Play

### Installation
Make sure you have Python 3 installed.
1. Clone the repository: `git clone https://github.com/shiawyonglim/visual-effect`
2. Open the project folder in your terminal.
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Game
To dive into the nightmare, simply run the master bootloader:
```bash
python main.py
```
*(Note: If the game doesn't have audio assets, it will run perfectly fine in silent mode until you provide `.wav` files into the `assets/audio/` folder! You can also run `python synthesize_assets.py` to automatically programmatically generate them!)*

---

## ⌨️ Controls

| Key | Action |
| --- | --- |
| **W, A, S, D** | Move / Strafe |
| **Mouse** | Look around |
| **Left Click** | Interact with glowing objects (Loot, Omens, Events, Altars) |
| **U** *(During Haunt)* | Reveal solution / Use ESP to find Ritual Altars through walls |

---

## 🛠️ Architecture
If you want to understand how the internal engine operates, check out the specialized [structure.md](structure.md) file! It contains a full breakdown of the game loop, file directories, and the roadmap for the future.

Enjoy the silence... while it lasts.
