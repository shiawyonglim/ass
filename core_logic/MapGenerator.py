"""
MapGenerator.py — Procedural grid-based dungeon generator.
Handles room spawning, door triggers, and interactive loot placement.
Uses 8 room types from the expanded rooms module.
"""
from ursina import *
import random
from prefabs.rooms import ALL_ROOM_CLASSES, SanguineKitchen
from prefabs.items import InteractiveLoot
from core_logic.CardData import OMEN_CARDS, ITEM_CARDS, EVENT_CARDS

class MapGenerator:
    def __init__(self):
        self.grid_map = {}
        self.active_doors = []
        self.grid_size = 20

        # Build card pools from CardData
        self.omen_pool = [o["name"] for o in OMEN_CARDS]
        self.item_pool = [i["name"] for i in ITEM_CARDS]
        self.event_pool = [e["name"] for e in EVENT_CARDS]

        self.cardinals = {"north": (0, 1), "south": (0, -1), "east": (1, 0), "west": (-1, 0)}
        self.opposites = {"north": "south", "south": "north", "east": "west", "west": "east"}

        self.visited_rooms = set()

    def initialize_pool(self):
        pass

    def get_random_room_class(self):
        return random.choice(ALL_ROOM_CLASSES)

    def spawn_origin(self):
        """Spawn the starting foyer at grid (0,0) with distinct warm neutral colors."""
        origin_room = SanguineKitchen(position=(0, 0, 0))
        origin_room.room_type = "Origin_Foyer"
        origin_room.card_type = "none"
        origin_room.lore_text = "The massive oak doors behind you are sealed shut. There is no turning back."
        # Override colors to make the origin feel distinct (warm stone)
        origin_room.floor.color = color.rgb32(50, 40, 35)
        origin_room.ceiling.color = color.rgb32(20, 15, 12)
        for w in origin_room.walls.values():
            w.color = color.rgb32(35, 28, 22)

        self.grid_map[(0, 0)] = origin_room
        self.visited_rooms.add((0, 0))
        self.generate_branching_doors(0, 0)

    def generate_branching_doors(self, current_x, current_z):
        valid_directions = []
        for dir_name, (dx, dz) in self.cardinals.items():
            if (current_x + dx, current_z + dz) not in self.grid_map:
                valid_directions.append((dir_name, dx, dz))

        if not valid_directions:
            return

        num_doors = random.randint(1, min(3, len(valid_directions)))
        doors_to_spawn = random.sample(valid_directions, num_doors)

        current_room = self.grid_map[(current_x, current_z)]

        for dir_name, dx, dz in doors_to_spawn:
            current_room.open_doorway(dir_name)
            self.instantiate_door_collider(current_x, current_z, dir_name, dx, dz)

    def instantiate_door_collider(self, grid_x, grid_z, direction, dx, dz):
        """Place a glowing doorway trigger with visible frame."""
        door_pos = (
            grid_x * self.grid_size + dx * (self.grid_size / 2),
            1.5,
            grid_z * self.grid_size + dz * (self.grid_size / 2),
        )

        is_ns = direction in ["north", "south"]
        door_scale = (4, 6, 1.5) if is_ns else (1.5, 6, 4)

        # Invisible trigger volume
        door_trigger = Entity(
            model='cube',
            color=color.rgba32(0, 0, 0, 0),  # Fully invisible trigger
            scale=door_scale,
            position=door_pos,
            collider='box',
        )
        door_trigger.target_grid = (grid_x + dx, grid_z + dz)
        door_trigger.entry_direction = direction

        # ── Visible door frame (glowing archway) ──
        # Left pillar
        if is_ns:
            lp = (door_pos[0] - 2, 3, door_pos[2])
            rp = (door_pos[0] + 2, 3, door_pos[2])
            tp = (door_pos[0], 6.2, door_pos[2])
            lps = (0.3, 6, 0.3)
            rps = (0.3, 6, 0.3)
            tps = (4.5, 0.3, 0.3)
            # Floor glow
            fp = (door_pos[0], 0.03, door_pos[2])
            fs = (4.5, 2)
        else:
            lp = (door_pos[0], 3, door_pos[2] - 2)
            rp = (door_pos[0], 3, door_pos[2] + 2)
            tp = (door_pos[0], 6.2, door_pos[2])
            lps = (0.3, 6, 0.3)
            rps = (0.3, 6, 0.3)
            tps = (0.3, 0.3, 4.5)
            fp = (door_pos[0], 0.03, door_pos[2])
            fs = (2, 4.5)

        glow_col = color.rgb32(0, 200, 255)  # Cyan glow
        parent_room = self.grid_map.get((grid_x, grid_z))

        Entity(parent=parent_room, model='cube', color=glow_col, scale=lps, position=lp)
        Entity(parent=parent_room, model='cube', color=glow_col, scale=rps, position=rp)
        Entity(parent=parent_room, model='cube', color=glow_col, scale=tps, position=tp)

        # Floor glow under doorway
        Entity(parent=parent_room, model='quad', color=color.rgb32(0, 150, 200),
               scale=fs, position=fp, rotation_x=90)

        self.active_doors.append(door_trigger)

    def check_door_triggers(self, player_pos):
        for door in self.active_doors:
            if distance(player_pos, door.position) < 3:
                self.execute_room_transition(door.target_grid[0], door.target_grid[1], door.entry_direction)
                self.active_doors.remove(door)
                destroy(door)
                break

    def execute_room_transition(self, target_x, target_z, entry_direction):
        target_coord = (target_x, target_z)
        if target_coord in self.grid_map:
            return

        RoomClass = self.get_random_room_class()
        world_pos = (target_x * self.grid_size, 0, target_z * self.grid_size)

        new_room = RoomClass(position=world_pos)
        self.grid_map[target_coord] = new_room

        new_room.open_doorway(self.opposites[entry_direction])

        self.spawn_interactive_mesh(new_room, world_pos[0], world_pos[2], new_room.card_type)
        self.generate_branching_doors(target_x, target_z)

    def spawn_interactive_mesh(self, parent_room, world_x, world_z, card_type):
        """Spawn loot/event markers based on room card type."""
        if random.uniform(0, 100) < 15.0:
            return  # 15% empty

        if card_type == "omen":
            is_omen = True
            loot_name = random.choice(self.omen_pool)
            hex_col = color.rgb32(200, 50, 255)  # Vibrant purple for omens
        elif card_type == "item":
            is_omen = False
            loot_name = random.choice(self.item_pool)
            hex_col = color.rgb32(255, 200, 50)  # Golden yellow for items
        else:
            if random.uniform(0, 100) < 40:
                is_omen = False
                loot_name = random.choice(self.item_pool)
                hex_col = color.rgb32(255, 200, 50)
            else:
                # Event crystal marker — bright blue
                marker = Entity(
                    parent=parent_room,
                    model='diamond',
                    color=color.rgb32(50, 180, 255),
                    scale=(0.7, 1.0, 0.7),
                    position=(0, 1.5, 0),  # Relative to room center
                    collider='box',
                )
                marker.is_interactable = True
                marker.is_omen = False
                marker.is_event = True
                marker.item_name = random.choice(self.event_pool)
                # Event glow circle
                Entity(parent=parent_room, model='circle', color=color.rgb32(30, 120, 255),
                       scale=(2, 2), position=(0, 0.03, 0), rotation_x=90)
                # Vertical beam
                Entity(parent=parent_room, model='cube', color=color.rgba32(50, 150, 255, 50),
                       scale=(0.12, 5, 0.12), position=(0, 2.5, 0))
                return

        loot = InteractiveLoot(
            item_name=loot_name,
            is_omen_flag=is_omen,
            spawn_coord=(0, 1.5, 0),
            hex_color=hex_col,
            parent=parent_room,
        )

    def get_room_at_position(self, player_pos):
        grid_x = round(player_pos.x / self.grid_size)
        grid_z = round(player_pos.z / self.grid_size)
        coord = (grid_x, grid_z)
        return self.grid_map.get(coord), coord

    def mark_room_visited(self, coord):
        self.visited_rooms.add(coord)

    def is_room_visited(self, coord):
        return coord in self.visited_rooms