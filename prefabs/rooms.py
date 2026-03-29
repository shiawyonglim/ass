from ursina import *
import random
import math


class ProceduralRoom(Entity):
    """Base room: floor, ceiling, 4 walls, edge trim, and decorations."""

    def __init__(self, floor_color, wall_color, ceiling_color, trim_color, room_type_name, card_type="event", **kwargs):
        super().__init__(**kwargs)
        self.room_type = room_type_name
        self.card_type = card_type

        # ── Floor ──
        self.floor = Entity(
            parent=self, model='plane', color=floor_color,
            scale=(20, 1, 20), collider='box'
        )
        # Floor edge trim (thin bright border)
        for pos, sc in [((0, 0.01, 9.4), (20, 1, 0.3)), ((0, 0.01, -9.4), (20, 1, 0.3)),
                        ((9.4, 0.01, 0), (0.3, 1, 20)), ((-9.4, 0.01, 0), (0.3, 1, 20))]:
            Entity(parent=self, model='plane', color=trim_color, scale=sc, position=pos)

        # ── Ceiling ──
        self.ceiling = Entity(
            parent=self, model='plane', color=ceiling_color,
            scale=(20, 1, 20), position=(0, 10, 0), rotation_x=180, collider='box'
        )

        # ── Walls (distinctly darker/lighter than floor) ──
        self.walls = {
            "north": Entity(parent=self, model='cube', color=wall_color, scale=(20, 10, 0.5), position=(0, 5, 9.75), collider='box'),
            "south": Entity(parent=self, model='cube', color=wall_color, scale=(20, 10, 0.5), position=(0, 5, -9.75), collider='box'),
            "east":  Entity(parent=self, model='cube', color=wall_color, scale=(0.5, 10, 20), position=(9.75, 5, 0), collider='box'),
            "west":  Entity(parent=self, model='cube', color=wall_color, scale=(0.5, 10, 20), position=(-9.75, 5, 0), collider='box'),
        }

        # ── Wall base trim (colored stripe at floor level) ──
        for pos, sc in [((0, 0.3, 9.6), (19.5, 0.6, 0.1)), ((0, 0.3, -9.6), (19.5, 0.6, 0.1)),
                        ((9.6, 0.3, 0), (0.1, 0.6, 19.5)), ((-9.6, 0.3, 0), (0.1, 0.6, 19.5))]:
            Entity(parent=self, model='cube', color=trim_color, scale=sc, position=pos)

        # ── Corner pillars for visual definition ──
        for cx, cz in [(9.5, 9.5), (-9.5, 9.5), (9.5, -9.5), (-9.5, -9.5)]:
            Entity(parent=self, model='cube', color=trim_color * 0.7, scale=(0.6, 10, 0.6), position=(cx, 5, cz))

        self.decorations = []
        self._spawn_decorations()

    def open_doorway(self, direction):
        if direction in self.walls and self.walls[direction].enabled:
            wall = self.walls[direction]
            wall.enabled = False
            wall.collider = None
            
            w_color = wall.color
            
            if direction in ["north", "south"]:
                z_pos = wall.z
                # Left piece (width 8, height 10)
                Entity(parent=self, model='cube', color=w_color, scale=(8, 10, 0.5), position=(-6, 5, z_pos), collider='box')
                # Right piece (width 8, height 10)
                Entity(parent=self, model='cube', color=w_color, scale=(8, 10, 0.5), position=(6, 5, z_pos), collider='box')
                # Top piece (width 4, height 4, above the 6-unit high door)
                Entity(parent=self, model='cube', color=w_color, scale=(4, 4, 0.5), position=(0, 8, z_pos), collider='box')
            else:
                x_pos = wall.x
                # Left piece along Z (width 8, height 10)
                Entity(parent=self, model='cube', color=w_color, scale=(0.5, 10, 8), position=(x_pos, 5, -6), collider='box')
                # Right piece along Z
                Entity(parent=self, model='cube', color=w_color, scale=(0.5, 10, 8), position=(x_pos, 5, 6), collider='box')
                # Top piece
                Entity(parent=self, model='cube', color=w_color, scale=(0.5, 4, 4), position=(x_pos, 8, 0), collider='box')

    def _spawn_decorations(self):
        pass


# ═══════════════════════════════════════════════════════════════
#  8 UNIQUE ROOM TYPES — Vivid colors, strong contrast
# ═══════════════════════════════════════════════════════════════

class FungalConservatory(ProceduralRoom):
    """Bioluminescent fungal grove — vibrant greens and teal."""
    def __init__(self, **kwargs):
        super().__init__(
            floor_color=color.rgb32(15, 60, 25),       # Dark mossy green floor
            wall_color=color.rgb32(8, 35, 15),          # Very dark green walls
            ceiling_color=color.rgb32(5, 20, 10),       # Near-black ceiling
            trim_color=color.rgb32(50, 255, 120),       # Bright neon green trim
            room_type_name="Fungal_Conservatory", card_type="event", **kwargs
        )
        self.lore_text = "The air is thick with glowing pale spores. They whisper as they drift."

    def _spawn_decorations(self):
        for i in range(random.randint(4, 7)):
            x, z = random.uniform(-7, 7), random.uniform(-7, 7)
            h = random.uniform(1.5, 4.0)
            # Mushroom stalk
            Entity(parent=self, model='cube', color=color.rgb32(20, 120, 50),
                   scale=(0.4, h, 0.4), position=(x, h/2, z))
            # Glowing cap
            Entity(parent=self, model='sphere', color=color.rgb32(80, 255, 140),
                   scale=(1.4, 0.5, 1.4), position=(x, h + 0.2, z))
            # Ground glow spot
            Entity(parent=self, model='quad', color=color.rgb32(30, 200, 80),
                   scale=(2, 2), position=(x, 0.02, z), rotation_x=90)
        # Spore particles (small floating spheres)
        for _ in range(8):
            Entity(parent=self, model='sphere', color=color.rgb32(100, 255, 180),
                   scale=0.1, position=(random.uniform(-8, 8), random.uniform(2, 8), random.uniform(-8, 8)))


class SanguineKitchen(ProceduralRoom):
    """Blood-red kitchen with crimson lighting — reds and dark amber."""
    def __init__(self, **kwargs):
        super().__init__(
            floor_color=color.rgb32(60, 10, 10),        # Dark blood floor
            wall_color=color.rgb32(40, 5, 8),            # Near-black red walls
            ceiling_color=color.rgb32(25, 3, 5),         # Very dark ceiling
            trim_color=color.rgb32(255, 50, 30),         # Bright red trim
            room_type_name="Sanguine_Kitchen", card_type="event", **kwargs
        )
        self.lore_text = "The metallic tang of old blood coats the back of your throat."

    def _spawn_decorations(self):
        # Central altar table
        Entity(parent=self, model='cube', color=color.rgb32(120, 20, 15),
               scale=(4, 1, 2), position=(0, 0.5, 0))
        # Table top surface
        Entity(parent=self, model='cube', color=color.rgb32(160, 30, 20),
               scale=(4.2, 0.1, 2.2), position=(0, 1.05, 0))
        # Candles with bright glow
        for x_off in [-1.5, 0, 1.5]:
            Entity(parent=self, model='cube', color=color.rgb32(220, 200, 100),
                   scale=(0.12, 0.7, 0.12), position=(x_off, 1.4, 0))
            # Flame glow
            Entity(parent=self, model='diamond', color=color.rgb32(255, 180, 30),
                   scale=(0.15, 0.3, 0.15), position=(x_off, 1.9, 0))
            # Glow on floor
            Entity(parent=self, model='quad', color=color.rgb32(200, 60, 20),
                   scale=(1.5, 1.5), position=(x_off, 0.02, 0), rotation_x=90)
        # Blood splatter patches
        for _ in range(3):
            Entity(parent=self, model='quad', color=color.rgb32(120, 5, 5),
                   scale=(random.uniform(1, 3), random.uniform(1, 3)),
                   position=(random.uniform(-7, 7), 0.02, random.uniform(-7, 7)), rotation_x=90)


class LunarObservatory(ProceduralRoom):
    """Deep blue observatory — indigo and silver. OMEN ROOM."""
    def __init__(self, **kwargs):
        super().__init__(
            floor_color=color.rgb32(15, 15, 55),         # Deep indigo floor
            wall_color=color.rgb32(10, 10, 40),           # Dark blue walls
            ceiling_color=color.rgb32(5, 5, 25),          # Near-black blue ceiling
            trim_color=color.rgb32(100, 120, 255),        # Bright blue-silver trim
            room_type_name="Lunar_Observatory", card_type="omen", **kwargs
        )
        self.lore_text = "The telescope points at a moon that shouldn't exist."

    def _spawn_decorations(self):
        # Telescope
        Entity(parent=self, model='cube', color=color.rgb32(80, 80, 120),
               scale=(0.5, 3.5, 0.5), position=(4, 1.75, 4))
        Entity(parent=self, model='cube', color=color.rgb32(140, 140, 200),
               scale=(0.25, 3, 0.25), position=(4, 4, 4), rotation_z=40)
        # Star chart (bright quad on wall)
        Entity(parent=self, model='quad', color=color.rgb32(60, 60, 150),
               scale=(4, 3), position=(0, 5.5, 9.5))
        # Chart dots (stars)
        for _ in range(12):
            Entity(parent=self, model='quad', color=color.rgb32(200, 200, 255),
                   scale=(0.15, 0.15),
                   position=(random.uniform(-1.8, 1.8), random.uniform(4.2, 7), 9.45))
        # Moon symbol on floor
        Entity(parent=self, model='circle', color=color.rgb32(150, 160, 255),
               scale=(3, 3), position=(0, 0.02, 0), rotation_x=90)
        # OMEN marker glow
        Entity(parent=self, model='circle', color=color.rgb32(180, 0, 255),
               scale=(2, 2), position=(0, 0.03, 0), rotation_x=90)


class ZeroGShaft(ProceduralRoom):
    """Metallic gray shaft — silver and cyan accents."""
    def __init__(self, **kwargs):
        super().__init__(
            floor_color=color.rgb32(35, 35, 40),         # Dark metal floor
            wall_color=color.rgb32(25, 25, 30),           # Darker metal walls
            ceiling_color=color.rgb32(15, 15, 20),        # Very dark ceiling
            trim_color=color.rgb32(0, 220, 255),          # Cyan tech trim
            room_type_name="Zero_G_Shaft", card_type="event", **kwargs
        )
        self.lore_text = "Gravity is a forgotten rule here. Debris floats endlessly."

    def _spawn_decorations(self):
        # Floating debris with random rotations
        for i in range(random.randint(5, 9)):
            scale = random.uniform(0.4, 1.2)
            Entity(parent=self, model='cube', color=color.rgb32(80, 85, 95),
                   scale=(scale, scale, scale),
                   position=(random.uniform(-6, 6), random.uniform(2, 8), random.uniform(-6, 6)),
                   rotation=(random.uniform(0, 360), random.uniform(0, 360), random.uniform(0, 360)))
        # Warning stripes on floor
        for z_off in [-6, -3, 0, 3, 6]:
            Entity(parent=self, model='quad', color=color.rgb32(255, 200, 0),
                   scale=(18, 0.3), position=(0, 0.02, z_off), rotation_x=90)
        # Tech panels on walls
        for pos, rot in [((9.5, 4, 0), (0, 90, 0)), ((-9.5, 4, 0), (0, -90, 0))]:
            Entity(parent=self, model='quad', color=color.rgb32(0, 180, 220),
                   scale=(2, 1.5), position=pos, rotation=rot)


class CrimsonVestibule(ProceduralRoom):
    """Grand crimson hall — deep reds and gold. OMEN ROOM."""
    def __init__(self, **kwargs):
        super().__init__(
            floor_color=color.rgb32(50, 8, 15),          # Dark crimson floor
            wall_color=color.rgb32(35, 5, 10),            # Darker red walls
            ceiling_color=color.rgb32(20, 3, 6),          # Near-black red ceiling
            trim_color=color.rgb32(255, 180, 50),         # Gold trim
            room_type_name="Crimson_Vestibule", card_type="omen", **kwargs
        )
        self.lore_text = "The golden pillars seem to watch you with heavy, judging eyes."

    def _spawn_decorations(self):
        # Grand pillars with gold caps
        for x_off in [-5, 5]:
            for z_off in [-5, 0, 5]:
                Entity(parent=self, model='cube', color=color.rgb32(100, 15, 25),
                       scale=(1, 10, 1), position=(x_off, 5, z_off))
                # Gold cap
                Entity(parent=self, model='cube', color=color.rgb32(255, 200, 50),
                       scale=(1.3, 0.3, 1.3), position=(x_off, 9.8, z_off))
                # Gold base
                Entity(parent=self, model='cube', color=color.rgb32(255, 200, 50),
                       scale=(1.3, 0.3, 1.3), position=(x_off, 0.15, z_off))
        # Red carpet runner
        Entity(parent=self, model='quad', color=color.rgb32(150, 20, 20),
               scale=(3, 18), position=(0, 0.02, 0), rotation_x=90)
        # Carpet gold edges
        for x in [-1.6, 1.6]:
            Entity(parent=self, model='quad', color=color.rgb32(200, 160, 40),
                   scale=(0.15, 18), position=(x, 0.025, 0), rotation_x=90)


class BoneReliquary(ProceduralRoom):
    """Yellowed bone crypt — ivory and amber. OMEN ROOM."""
    def __init__(self, **kwargs):
        super().__init__(
            floor_color=color.rgb32(60, 50, 35),         # Dark bone floor
            wall_color=color.rgb32(45, 38, 25),           # Darker bone walls
            ceiling_color=color.rgb32(30, 25, 15),        # Near-black ceiling
            trim_color=color.rgb32(220, 200, 140),        # Ivory-gold trim
            room_type_name="Bone_Reliquary", card_type="omen", **kwargs
        )
        self.lore_text = "These bones don't belong to humans. The skulls have too many teeth."

    def _spawn_decorations(self):
        # Central sarcophagus
        Entity(parent=self, model='cube', color=color.rgb32(160, 140, 100),
               scale=(2.5, 1.2, 5), position=(0, 0.6, 0))
        Entity(parent=self, model='cube', color=color.rgb32(180, 160, 120),
               scale=(2.7, 0.15, 5.2), position=(0, 1.25, 0))  # Lid
        # Skull piles in corners with glow
        for x, z in [(-7, -7), (7, -7), (-7, 7), (7, 7)]:
            Entity(parent=self, model='sphere', color=color.rgb32(200, 190, 150),
                   scale=(1.8, 1.2, 1.8), position=(x, 0.6, z))
            Entity(parent=self, model='quad', color=color.rgb32(180, 160, 100),
                   scale=(2.5, 2.5), position=(x, 0.02, z), rotation_x=90)
        # Wall shelf with relics
        Entity(parent=self, model='cube', color=color.rgb32(100, 80, 50),
               scale=(8, 0.2, 0.8), position=(0, 3.5, 9.3))
        for i in range(5):
            Entity(parent=self, model='sphere', color=color.rgb32(220, 200, 100),
                   scale=0.3, position=(-3 + i * 1.5, 3.9, 9.3))


class SporeAtrium(ProceduralRoom):
    """Purple-tinted atrium with vines — magenta and violet. ITEM ROOM."""
    def __init__(self, **kwargs):
        super().__init__(
            floor_color=color.rgb32(35, 12, 50),         # Dark purple floor
            wall_color=color.rgb32(25, 8, 35),            # Darker purple walls
            ceiling_color=color.rgb32(15, 5, 22),         # Near-black ceiling
            trim_color=color.rgb32(200, 80, 255),         # Bright magenta trim
            room_type_name="Spore_Atrium", card_type="item", **kwargs
        )
        self.lore_text = "The vines twitch and curl back slowly as you pass."

    def _spawn_decorations(self):
        # Hanging vines from ceiling
        for i in range(random.randint(6, 12)):
            x, z = random.uniform(-8, 8), random.uniform(-8, 8)
            length = random.uniform(3, 7)
            Entity(parent=self, model='cube', color=color.rgb32(80, 160, 60),
                   scale=(0.12, length, 0.12), position=(x, 10 - length/2, z))
            # Vine tip flower
            Entity(parent=self, model='sphere', color=color.rgb32(255, 100, 200),
                   scale=0.25, position=(x, 10 - length, z))
        # Glowing spore clouds
        for _ in range(6):
            Entity(parent=self, model='sphere', color=color.rgb32(180, 60, 255),
                   scale=random.uniform(0.08, 0.15),
                   position=(random.uniform(-7, 7), random.uniform(1, 7), random.uniform(-7, 7)))
        # Mossy floor patches
        for _ in range(4):
            Entity(parent=self, model='quad', color=color.rgb32(40, 80, 30),
                   scale=(random.uniform(2, 4), random.uniform(2, 4)),
                   position=(random.uniform(-6, 6), 0.02, random.uniform(-6, 6)), rotation_x=90)


class VoidSanctum(ProceduralRoom):
    """Near-black void chamber with pulsing runes — black and neon purple. ITEM ROOM."""
    def __init__(self, **kwargs):
        super().__init__(
            floor_color=color.rgb32(8, 4, 15),           # Near-black floor
            wall_color=color.rgb32(5, 2, 10),             # Void-dark walls
            ceiling_color=color.rgb32(3, 1, 6),           # Pitch-black ceiling
            trim_color=color.rgb32(150, 50, 255),         # Vibrant purple trim
            room_type_name="Void_Sanctum", card_type="item", **kwargs
        )
        self.lore_text = "A cold presence fills this void. The runes pulse to an alien heartbeat."

    def _spawn_decorations(self):
        # Glowing rune circles
        for i in range(5):
            angle = i * 72
            x = math.cos(math.radians(angle)) * 5
            z = math.sin(math.radians(angle)) * 5
            Entity(parent=self, model='circle', color=color.rgb32(180, 60, 255),
                   scale=(2.5, 2.5), position=(x, 0.02, z), rotation_x=90)
            # Inner rune (smaller, brighter)
            Entity(parent=self, model='circle', color=color.rgb32(220, 140, 255),
                   scale=(1, 1), position=(x, 0.03, z), rotation_x=90)
        # Central pedestal with orb
        Entity(parent=self, model='cube', color=color.rgb32(30, 10, 50),
               scale=(1.2, 2.5, 1.2), position=(0, 1.25, 0))
        Entity(parent=self, model='sphere', color=color.rgb32(200, 100, 255),
               scale=0.6, position=(0, 2.8, 0))
        # Floating arcane particles
        for _ in range(10):
            Entity(parent=self, model='sphere', color=color.rgb32(160, 80, 255),
                   scale=random.uniform(0.05, 0.12),
                   position=(random.uniform(-8, 8), random.uniform(1, 9), random.uniform(-8, 8)))


# ──────────────────── Room Registry ────────────────────
ALL_ROOM_CLASSES = [
    FungalConservatory,
    SanguineKitchen,
    LunarObservatory,
    ZeroGShaft,
    CrimsonVestibule,
    BoneReliquary,
    SporeAtrium,
    VoidSanctum,
]