"""
verify_assets.py — A checklist script for Lunar Phase: Blood Manor.
Run this script to see exactly what custom assets you need to download and place
in the 'assets' directory to fully experience the audio/visual updates!
"""
import os

REQUIRED_AUDIO = [
    "ambient_drone.wav",   # Level 1 background ambient hum
    "pickup_sparkle.wav",  # Sound when picking up a regular item
    "omen_chord.wav",      # Spooky piano chord when picking up an omen
    "door_warp.wav",       # Whoosh sound when an Event triggers
    "haunt_scream.wav",    # Terrifying sound when failing the haunt roll
    "chase_music.wav",     # High-tempo loop for Level 2 Boss chase
    "heartbeat.wav",       # Thumping sound when boss is draining health
    "altar_seal.wav",      # Holy/magic sound when sealing a ritual altar
    "victory.wav",         # Triumphant music when winning the game
    "defeat.wav"           # Somber or terrifying sting when dying
]

REQUIRED_MODELS = [
    "boss.gltf"            # 3D animated model for the Lunar Haunt Boss
]

REQUIRED_TEXTURES = [
    # Currently using built-in colored shapes, but if you want to add textures later:
    # "wall_texture.png",
    # "floor_texture.png"
]

def main():
    print("=" * 60)
    print(" LUNAR PHASE: BLOOD MANOR — ASSET VERIFICATION SCRIPT ")
    print("=" * 60)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(base_dir, "assets")
    
    # Create structure if missing
    for sub in ["audio", "models", "textures"]:
        os.makedirs(os.path.join(assets_dir, sub), exist_ok=True)
        
    missing_count = 0
    found_count = 0
    
    print("\n--- Audio Files (.wav/.ogg) ---")
    for req in REQUIRED_AUDIO:
        path = os.path.join(assets_dir, "audio", req)
        if os.path.exists(path):
            print(f"[ OK ] {req}")
            found_count += 1
        else:
            print(f"[MISSING] {req}  (Place in: assets/audio/{req})")
            missing_count += 1

    print("\n--- 3D Models (.gltf/.obj) ---")
    for req in REQUIRED_MODELS:
        path = os.path.join(assets_dir, "models", req)
        if os.path.exists(path):
            print(f"[ OK ] {req}")
            found_count += 1
        else:
            print(f"[MISSING] {req}  (Place in: assets/models/{req})")
            missing_count += 1

    print("\n" + "=" * 60)
    print(f" TOTAL FOUND:   {found_count}")
    print(f" TOTAL MISSING: {missing_count}")
    print("=" * 60)
    
    if missing_count > 0:
        print("Note: The game will still run perfectly fine without these files!")
        print("Our AssetManager gracefully falls back to deaf/colored cubes if missing.")
        print("However, adding these will complete the immersive horror experience.")
    else:
        print("All assets successfully integrated!")

if __name__ == "__main__":
    main()
