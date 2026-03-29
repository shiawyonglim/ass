"""
AssetManager.py — Centralized loader for all external media.
Tries to load audio, textures, and 3D models. If the file is missing,
it fails silently or returns a placeholder, allowing the game to run continuously.
Place your downloaded assets into the respective folders.
"""
from ursina import Audio, load_texture, load_model
import os

class GameAssets:
    def __init__(self):
        # Folder structures
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.audio_dir = os.path.join(self.base_dir, 'assets', 'audio')
        self.texture_dir = os.path.join(self.base_dir, 'assets', 'textures')
        self.model_dir = os.path.join(self.base_dir, 'assets', 'models')

        # Ensure directories exist
        os.makedirs(self.audio_dir, exist_ok=True)
        os.makedirs(self.texture_dir, exist_ok=True)
        os.makedirs(self.model_dir, exist_ok=True)

    def play_sound(self, filename, loop=False, volume=1.0, autoplay=True):
        """Play a sound if it exists in assets/audio/"""
        file_path = os.path.join(self.audio_dir, filename)
        if os.path.exists(file_path):
            return Audio(file_path, loop=loop, volume=volume, autoplay=autoplay)
        else:
            # print(f"Missing Audio: {filename}")
            return None

    def get_texture(self, filename):
        """Load a texture if it exists in assets/textures/"""
        file_path = os.path.join(self.texture_dir, filename)
        if os.path.exists(file_path):
            return load_texture(file_path)
        else:
            return None

    def get_model(self, filename, fallback='cube'):
        """Load a 3D model if it exists in assets/models/"""
        file_path = os.path.join(self.model_dir, filename)
        if os.path.exists(file_path):
            return load_model(file_path)
        else:
            return fallback

# Global instance
asset_manager = GameAssets()
