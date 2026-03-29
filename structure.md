/Blood_Manor_Project
│
├── main.py                  # The master bootloader. Initializes the Ursina engine.
├── requirements.txt         # Dependency lock (Ursina, NumPy, etc.).
│
├── /core_logic
│   ├── GameManager.py       # Master clock; handles the Haunt RNG math and JSON serialization.
│   ├── MapGenerator.py      # Executes the 70/30 object pooling and grid dictionary.
│   ├── PlayerController.py  # Wraps Ursina's FirstPersonController; manages internal stat integers.
│   └── AudioVisualFX.py     # Centralized dispatcher for shaders, particle arrays, and audio.
│
├── /level_data
│   ├── level_1_init.py      # The Exploration Phase bootstrapping script.
│   ├── level_2_haunts.py    # The specific state-machine overrides for the 20 distinct endings.
│   └── game_state.json      # The serialized memory bridge between Level 1 and Level 2.
│
├── /prefabs
│   ├── rooms/               # Python classes defining specific mesh topologies and trigger volumes.
│   ├── entities/            # Hostile AI armatures (Werewolf, Tezcatlipoca Jaguar).
│   └── items/               # Interactive geometry (Omens, Consumables).
│
└── /assets
    ├── /models              # Raw .obj and .gltf files.
    ├── /textures            # Albedo, normal, and emissive maps.
    └── /audio               # Localized .wav spatial audio files.