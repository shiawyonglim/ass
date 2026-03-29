"""
items.py — Interactive loot pickups with glow effects and hover animation.
"""
from ursina import *
import math


class InteractiveLoot(Entity):
    """A hovering, spinning, glowing pickup orb."""

    def __init__(self, item_name, is_omen_flag, spawn_coord, hex_color, **kwargs):
        super().__init__(
            model='sphere',
            color=hex_color,
            scale=(0.5, 0.5, 0.5),
            position=spawn_coord,
            collider='box',
            **kwargs
        )
        self.item_name = item_name
        self.is_omen = is_omen_flag
        self.is_interactable = True

        # Idle animation variables
        self.y_anchor = self.y
        self.time_alive = 0
        parent_entity = kwargs.get('parent')

        # ── Glow ring (circle underneath) ──
        glow_color = color.rgb32(200, 50, 255) if is_omen_flag else color.rgb32(255, 220, 50)
        self.glow_ring = Entity(
            parent=parent_entity,
            model='circle',
            color=glow_color,
            scale=(1.5, 1.5),
            position=(spawn_coord[0], 0.03, spawn_coord[2]),
            rotation_x=90,
        )

        # ── Outer glow halo (larger, faded) ──
        self.glow_outer = Entity(
            parent=parent_entity,
            model='circle',
            color=color.rgba32(glow_color.r * 255, glow_color.g * 255, glow_color.b * 255, 80),
            scale=(2.5, 2.5),
            position=(spawn_coord[0], 0.02, spawn_coord[2]),
            rotation_x=90,
        )

        # ── Pillar of light (vertical beam) ──
        beam_color = color.rgba32(
            int(hex_color.r * 255) if hex_color.r <= 1 else int(hex_color.r),
            int(hex_color.g * 255) if hex_color.g <= 1 else int(hex_color.g),
            int(hex_color.b * 255) if hex_color.b <= 1 else int(hex_color.b),
            60
        )
        self.light_beam = Entity(
            parent=parent_entity,
            model='cube',
            color=beam_color,
            scale=(0.15, 6, 0.15),
            position=(spawn_coord[0], 3, spawn_coord[2]),
        )

    def update(self):
        """Rotate, hover, and pulse the glow."""
        self.rotation_y += 80 * time.dt
        self.time_alive += time.dt
        # Sine wave hover
        self.y = self.y_anchor + math.sin(self.time_alive * 2.5) * 0.2
        # Pulse the glow ring
        pulse = 1.3 + math.sin(self.time_alive * 3) * 0.3
        self.glow_ring.scale = (pulse, pulse, 1)

    def on_destroy(self):
        """Clean up associated glow entities."""
        if hasattr(self, 'glow_ring') and self.glow_ring:
            destroy(self.glow_ring)
        if hasattr(self, 'glow_outer') and self.glow_outer:
            destroy(self.glow_outer)
        if hasattr(self, 'light_beam') and self.light_beam:
            destroy(self.light_beam)