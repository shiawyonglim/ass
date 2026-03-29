"""
AudioVisualFX.py — Centralized VFX and audio dispatcher.
Handles acoustic footprint for boss AI, room-specific screen effects.
"""
from ursina import *
import math
import random


class AudioVisualFX:
    def __init__(self):
        self.noise_threshold = 6.5
        self._particles = []
        self._particle_timer = 0

    def calculate_acoustic_footprint(self, player_ref):
        direction = Vec3(
            held_keys['d'] - held_keys['a'],
            0,
            held_keys['w'] - held_keys['s']
        )
        return direction.length() * player_ref.speed

    def broadcast_noise_event(self, player_ref, listeners):
        decibel_level = self.calculate_acoustic_footprint(player_ref)
        if decibel_level > self.noise_threshold:
            for entity in listeners:
                if hasattr(entity, 'process_acoustic_data'):
                    entity.process_acoustic_data(player_ref.position, decibel_level)


class RoomVFXManager:
    """Spawns floating particles and manages screen-tint effects per room type."""

    ROOM_PARTICLES = {
        "Fungal_Conservatory": {
            "color": color.rgb32(80, 255, 120),
            "count": 15,
            "speed": 0.3,
        },
        "Sanguine_Kitchen": {
            "color": color.rgb32(255, 50, 30),
            "count": 8,
            "speed": 0.15,
        },
        "Lunar_Observatory": {
            "color": color.rgb32(150, 150, 255),
            "count": 20,
            "speed": 0.5,
        },
        "Zero_G_Shaft": {
            "color": color.rgb32(100, 220, 255),
            "count": 12,
            "speed": 0.8,
        },
        "Crimson_Vestibule": {
            "color": color.rgb32(255, 180, 50),
            "count": 6,
            "speed": 0.1,
        },
        "Bone_Reliquary": {
            "color": color.rgb32(220, 200, 140),
            "count": 10,
            "speed": 0.2,
        },
        "Spore_Atrium": {
            "color": color.rgb32(200, 80, 255),
            "count": 18,
            "speed": 0.4,
        },
        "Void_Sanctum": {
            "color": color.rgb32(160, 60, 255),
            "count": 25,
            "speed": 0.6,
        },
    }

    def __init__(self):
        self.active_particles = []
        self.current_room_type = None
        self._time = 0

    def update_room_effects(self, room_type, player_pos, dt):
        """Call every frame. Manages floating particles around the player."""
        self._time += dt

        if room_type != self.current_room_type:
            self._clear_particles()
            self.current_room_type = room_type
            if room_type in self.ROOM_PARTICLES:
                self._spawn_room_particles(player_pos)

        # Animate existing particles
        for p_data in self.active_particles:
            entity = p_data["entity"]
            entity.y += p_data["dy"] * dt
            entity.x += math.sin(self._time * p_data["freq"] + p_data["phase"]) * 0.01
            entity.z += math.cos(self._time * p_data["freq"] + p_data["phase"]) * 0.01

            # Reset if drifted too far up
            if entity.y > player_pos.y + 10:
                entity.y = player_pos.y - 2
                entity.x = player_pos.x + random.uniform(-10, 10)
                entity.z = player_pos.z + random.uniform(-10, 10)

    def _spawn_room_particles(self, player_pos):
        config = self.ROOM_PARTICLES.get(self.current_room_type)
        if not config:
            return

        for _ in range(config["count"]):
            x = player_pos.x + random.uniform(-10, 10)
            y = player_pos.y + random.uniform(-2, 8)
            z = player_pos.z + random.uniform(-10, 10)
            size = random.uniform(0.03, 0.08)

            p = Entity(
                model='sphere',
                color=config["color"],
                scale=size,
                position=(x, y, z),
            )
            self.active_particles.append({
                "entity": p,
                "dy": config["speed"] * random.uniform(0.5, 1.5),
                "freq": random.uniform(1, 3),
                "phase": random.uniform(0, 6.28),
            })

    def _clear_particles(self):
        for p_data in self.active_particles:
            destroy(p_data["entity"])
        self.active_particles.clear()