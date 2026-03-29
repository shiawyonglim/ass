"""
level_2_init.py — Haunt Phase bootloader.
Reads serialized game state from Level 1, rebuilds the scene,
applies haunt-specific environmental overrides, and spawns the boss.
"""
import json
import os
import sys
import random

# Allow imports from the project root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
from core_logic.AudioVisualFX import AudioVisualFX
from core_logic.CardData import HAUNT_TABLE
from core_logic.AssetManager import asset_manager
from level_data.boss_ai import LunarHauntBoss
from prefabs.rooms import ALL_ROOM_CLASSES


class HauntBootloader:
    def __init__(self):
        root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.load_path = os.path.join(root_dir, 'level_data', 'game_state.json')
        self.grid_size = 20
        self.reconstructed_map = {}
        self.active_haunt = 1
        self.haunt_data = None

    def deserialize_memory(self):
        try:
            with open(self.load_path, 'r') as infile:
                payload = json.load(infile)
        except FileNotFoundError:
            print("FATAL: game_state.json missing. Run main.py first to generate Level 1.")
            application.quit()
            return

        raw_grid = payload["spatial_memory"]["grid_layout"]
        for string_key, room_type in raw_grid.items():
            x_str, z_str = string_key.split(',')
            self.reconstructed_map[(int(x_str), int(z_str))] = room_type

        self.player_stats = payload["player_status"]["stats"]
        p_transform = payload["spatial_memory"]["player_transform"]
        self.spawn_x = p_transform["x"]
        self.spawn_y = p_transform["y"]
        self.spawn_z = p_transform["z"]
        self.active_haunt = payload["haunt_execution"]["haunt_id"]
        self.haunt_data = HAUNT_TABLE.get(self.active_haunt, HAUNT_TABLE[1])
        self.inventory = payload.get("inventory", {})

    def rebuild_scene_graph(self):
        # Build dictionary of room classes by name for easy lookup
        room_class_map = {cls.__name__: cls for cls in ALL_ROOM_CLASSES}
        room_class_map["Origin_Foyer"] = room_class_map.get("SanguineKitchen") # Fallback for origin

        self.active_rooms = {}
        for (grid_x, grid_z), room_type_name in self.reconstructed_map.items():
            world_pos = (grid_x * self.grid_size, 0, grid_z * self.grid_size)
            
            # Find the matching room class
            RoomClass = None
            for cls in ALL_ROOM_CLASSES:
                if cls(position=(0,1000,0)).room_type == room_type_name:
                    RoomClass = cls
                    break
            
            if not RoomClass:
                RoomClass = ALL_ROOM_CLASSES[0] # Fallback
            
            # Instantiate the colorful room
            room = RoomClass(position=world_pos)
            
            # Level 2 Corrupted look: Darken the colors a bit for horror
            room.floor.color = color.rgba32(room.floor.color.r * 0.5, room.floor.color.g * 0.5, room.floor.color.b * 0.5, 255)
            for wall in room.walls.values():
                wall.color = color.rgba32(wall.color.r * 0.5, wall.color.g * 0.5, wall.color.b * 0.5, 255)
                
            self.active_rooms[(grid_x, grid_z)] = room

    def execute_environmental_overrides(self):
        """Apply haunt-specific atmosphere settings."""
        haunt = self.haunt_data

        # Fog settings from haunt data
        fog_r, fog_g, fog_b = haunt["fog_color"]
        scene.fog_density = haunt["fog_density"]
        scene.fog_color = color.rgb32(fog_r, fog_g, fog_b)
        camera.clip_plane_far = 35

        # Disable default lights for horror atmosphere, but add our own atmospheric lighting
        for e in scene.entities:
            if isinstance(e, (DirectionalLight, PointLight)):
                e.enabled = False
        
        # Add ambient light
        self.ambient = AmbientLight(color=color.rgba32(40, 30, 60, 255))
        self.sun = DirectionalLight(color=color.rgba32(30, 25, 50, 255), direction=(1, -1, -0.5))

    def inject_player(self):
        self.player = FirstPersonController(
            position=(self.spawn_x, self.spawn_y, self.spawn_z)
        )
        self.player.speed = 3 + (self.player_stats.get("speed", 4) * 0.5)
        self.player.health = 100
        
        # Simple health text
        self.health_ui = Text(text="Health: 100", position=(-0.85, -0.4), scale=1.5, color=color.rgb32(255, 80, 80))
        
        self.fx_manager = AudioVisualFX()
        self.active_listeners = []
        
        self.sealed_altars = 0
        self.total_altars = 3
        self.game_over = False

    def build_haunt_hud(self):
        """Create HUD elements for the haunt phase."""
        haunt = self.haunt_data

        # Background panel for Haunt Title to prevent overlap
        self.title_bg = Entity(parent=camera.ui, model='quad', color=color.rgba32(20, 5, 5, 200), scale=(1.2, 0.2), position=(0, 0.38), z=1)

        # Haunt title (shown briefly)
        self.haunt_title = Text(
            text=f"HAUNT {self.active_haunt}: {haunt['name']}",
            parent=camera.ui,
            position=(0, 0.42),
            origin=(0, 0),
            scale=1.8,
            color=color.rgb32(255, 80, 80),
        )

        # Haunt objective
        self.haunt_objective = Text(
            text=f"OBJECTIVE: {haunt['hero_goal']}",
            parent=camera.ui,
            position=(0, 0.35),
            origin=(0, 0),
            scale=1.1,
            color=color.rgb32(255, 220, 100),
            wordwrap=55,
        )

        # Fade out title after 5 seconds
        invoke(self._fade_haunt_title, delay=5.0)

    def _fade_haunt_title(self):
        if hasattr(self, 'haunt_title') and self.haunt_title:
            destroy(self.haunt_title)
        if hasattr(self, 'title_bg') and self.title_bg:
            destroy(self.title_bg)

    def trigger_haunt_mechanics(self):
        """Spawn the boss creature based on haunt data."""
        haunt = self.haunt_data
        boss_spawn = (self.spawn_x + 20, 1.5, self.spawn_z)

        # Create boss with haunt-specific color
        cr, cg, cb = haunt["creature_color"]
        self.boss_entity = LunarHauntBoss(
            target_player=self.player,
            spawn_coordinate=boss_spawn,
        )
        
        # Load a custom boss model if available, else fallback
        boss_model = asset_manager.get_model('boss.obj')
        if boss_model:
            self.boss_entity.model = boss_model
            
        self.boss_entity.color = color.rgb32(cr, cg, cb)
        self.active_listeners.append(self.boss_entity)

        # Chase Music
        self.chase_music = asset_manager.play_sound('chase_music.wav', loop=True, volume=0.8)
        
        print(f"Boss spawned: {haunt['creature']} for Haunt {self.active_haunt}")
        
        # Spawn Altars for Victory Condition
        room_coords = list(self.reconstructed_map.keys())
        random.shuffle(room_coords)
        self.altars = []
        for i in range(min(self.total_altars, len(room_coords))):
            gx, gz = room_coords[i]
            x, z = gx * self.grid_size, gz * self.grid_size
            altar = Entity(
                model='cube', color=color.rgb32(200, 180, 50),
                scale=(1, 2, 1), position=(x, 1, z), collider='box'
            )
            altar.is_altar = True
            
            # Altar glow
            Entity(parent=altar, model='cube', color=color.rgba32(255, 200, 50, 60), scale=(1.2, 5, 1.2))
            
            self.altars.append(altar)

    def show_altar_solution(self):
        """Called when user presses 'U' to show altar locations."""
        if hasattr(self, 'solution_text') and self.solution_text:
            destroy(self.solution_text)
            
        msg = "ALTAR LOCATIONS:\n"
        for i, altar in enumerate(self.altars):
            if altar and altar.enabled:
                gx = int(round(altar.x / self.grid_size))
                gz = int(round(altar.z / self.grid_size))
                msg += f"Altar {i+1}: Grid({gx}, {gz})\n"
                
                # Spawn a temporary extremely tall shiny beacon
                beam = Entity(model='cube', color=color.rgba32(255, 255, 255, 200),
                              scale=(1, 50, 1), position=(altar.x, 25, altar.z))
                invoke(destroy, beam, delay=4.0)
                
        self.solution_text = Text(text=msg, position=(-0.85, 0.3), scale=1.5, color=color.rgb32(100, 255, 100))
        invoke(destroy, self.solution_text, delay=4.0)

    def interact_with_altar(self, altar_entity):
        if self.game_over: return
        self.sealed_altars += 1
        asset_manager.play_sound('altar_seal.wav')
        destroy(altar_entity)
        self.haunt_objective.text = f"OBJECTIVE: {self.haunt_data['hero_goal']}\nAltars Sealed: {self.sealed_altars}/3"
        if self.sealed_altars >= self.total_altars:
            self.trigger_victory()

    def take_damage(self):
        if self.game_over: return
        self.player.health -= 5 * time.dt
        self.health_ui.text = f"Health: {int(self.player.health)}"
        
        # Periodically play hurt sound using time logic or just heartbeat mapped to health
        if int(time.time() * 10) % 5 == 0:
            asset_manager.play_sound('heartbeat.wav', volume=0.5)
            
        if self.player.health <= 0:
            self.trigger_defeat()

    def trigger_victory(self):
        self.game_over = True
        self.player.speed = 0
        if hasattr(self, 'chase_music') and self.chase_music:
            self.chase_music.stop()
        asset_manager.play_sound('victory.wav')
        
        self.player.cursor.enabled = False
        destroy(self.boss_entity)
        Entity(parent=camera.ui, model='quad', color=color.rgba32(0, 0, 0, 200), scale=(2, 2), z=-10)
        Text(text="HAUNT SEALED", position=(0, 0.1), origin=(0,0), scale=3, color=color.rgb32(50, 255, 100), z=-11)
        Text(text="You survived Blood Manor.", position=(0, -0.1), origin=(0,0), scale=1.5, color=color.white, z=-11)

    def trigger_defeat(self):
        self.game_over = True
        if hasattr(self, 'chase_music') and self.chase_music:
            self.chase_music.stop()
        asset_manager.play_sound('defeat.wav')
        
        self.player.speed = 0
        self.player.cursor.enabled = False
        Entity(parent=camera.ui, model='quad', color=color.rgba32(150, 0, 0, 200), scale=(2, 2), z=-10)
        Text(text="YOU DIED", position=(0, 0.1), origin=(0,0), scale=4, color=color.black, z=-11)
        Text(text="The moon claims another.", position=(0, -0.1), origin=(0,0), scale=1.5, color=color.black, z=-11)


if __name__ == '__main__':
    app = Ursina()
    window.title = 'Lunar Phase: The Haunt'
    window.borderless = False

    bootloader = HauntBootloader()
    bootloader.deserialize_memory()
    bootloader.rebuild_scene_graph()
    bootloader.execute_environmental_overrides()
    bootloader.inject_player()
    bootloader.build_haunt_hud()
    bootloader.trigger_haunt_mechanics()

    def update():
        if bootloader.game_over: return
        bootloader.fx_manager.broadcast_noise_event(
            bootloader.player, bootloader.active_listeners
        )
        # Check boss damage
        if distance(bootloader.player.position, bootloader.boss_entity.position) < bootloader.boss_entity.attack_radius:
            bootloader.take_damage()
            
        # Occlusion Culling for Level 2 (Prevents Lag!)
        player_x = int(round(bootloader.player.x / bootloader.grid_size))
        player_z = int(round(bootloader.player.z / bootloader.grid_size))
        curr_coord = (player_x, player_z)
        
        if getattr(bootloader, '_last_coord', None) != curr_coord:
            bootloader._last_coord = curr_coord
            for (gx, gz), room_ent in bootloader.active_rooms.items():
                manhattan = abs(gx - curr_coord[0]) + abs(gz - curr_coord[1])
                room_ent.enabled = (manhattan <= 2)
            
    def input(key):
        if bootloader.game_over: return
        if key == 'u':
            bootloader.show_altar_solution()
        if key == 'left mouse down':
            hit_info = raycast(camera.world_position, camera.forward, distance=4, ignore=(bootloader.player,))
            if hit_info.hit and hasattr(hit_info.entity, 'is_altar'):
                bootloader.interact_with_altar(hit_info.entity)

    app.run()