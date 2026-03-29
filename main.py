"""
main.py — Master bootloader for Lunar Phase: Blood Manor.
Initializes the Ursina engine, wires up all systems, and runs the game loop.
"""
from ursina import *
from core_logic.PlayerController import PlayerController
from core_logic.MapGenerator import MapGenerator
from core_logic.GameManager import GameManager
from core_logic.HUD_Manager import MinimapRenderer, StatsHUD, InventoryHUD, CrosshairHUD
from core_logic.AudioVisualFX import RoomVFXManager
from core_logic.AssetManager import asset_manager

app = Ursina()
window.title = 'Lunar Phase: Blood Manor'
window.borderless = False

class IntroSequence:
    def __init__(self, player):
        self.player = player
        self.active = True
        self.step = 0
        
        # Lock player
        self.player.speed = 0
        self.player.cursor.enabled = False
        self.player.mouse_sensitivity = Vec2(0, 0)
        
        # Black screen overlay
        self.overlay = Entity(
            parent=camera.ui, model='quad', color=color.black, 
            scale=(2, 2), z=-10
        )
        
        # Text element
        self.text_element = Text(
            text="", parent=camera.ui, scale=1.5, 
            position=(0, 0), origin=(0,0),
            color=color.rgb32(200, 200, 220, 0), z=-11
        )
        
        # Story lines
        self.lines = [
            "You received a letter sealed with silver wax...",
            "It spoke of Blood Manor, an observatory built on a convergence\nof lunar leylines.",
            "They said the moon here changes things... changes people.",
            "You came looking for answers.",
            "But the front doors locked behind you.",
            "Explore. Survive. Do not trust the moonlight."
        ]
        
        # Start sequence after a small delay
        invoke(self.next_line, delay=1.5)
        
    def next_line(self):
        if self.step >= len(self.lines):
            self.finish()
            return

        self.text_element.text = self.lines[self.step]
        self.text_element.color = color.rgb32(200, 200, 220, 0)
        
        # Fade in
        self.text_element.animate_color(color.rgb32(200, 200, 220, 255), duration=1.5)
        
        # Fade out and next
        invoke(lambda: self.text_element.animate_color(color.rgb32(200, 200, 220, 0), duration=1.5), delay=3.5)
        invoke(self.next_line, delay=5.5)
        self.step += 1

    def finish(self):
        self.text_element.animate_color(color.rgb32(200, 200, 220, 0), duration=1.0)
        self.overlay.animate_color(color.rgba32(0, 0, 0, 0), duration=2.0)
        
        invoke(self.unlock_player, delay=2.0)
        
    def unlock_player(self):
        self.active = False
        destroy(self.text_element)
        destroy(self.overlay)
        # Restore player controls
        self.player.cursor.enabled = True
        self.player.mouse_sensitivity = Vec2(40, 40)
        self.player._sync_speed_stat()
        
        # Show Foyer lore as game begins
        room, coord = map_gen.get_room_at_position(self.player.position)
        if room and hasattr(room, 'lore_text'):
            game_manager.lore_hud.show_lore(room.lore_text)

# ── Dark Sky & Atmosphere ──────────────────────────────────
window.color = color.rgb32(2, 1, 5)       # Near-black void outside rooms
camera.clip_plane_far = 200
scene.fog_density = 0.015
scene.fog_color = color.rgb32(5, 3, 10)   # Deep purple-black fog

# ── Ambient Lighting ──
ambient = AmbientLight(color=color.rgba32(60, 50, 80, 255))
sun = DirectionalLight(color=color.rgba32(40, 35, 60, 255), direction=(1, -1, -0.5))

# ── Asset Management / Background Audio ──
# Plays an ambient track loop when the engine boots.
asset_manager.play_sound('ambient_drone.wav', loop=True, volume=0.5)

# ── Map Generation ──────────────────────────────────
map_gen = MapGenerator()
map_gen.initialize_pool()
map_gen.spawn_origin()

# ── Player ──────────────────────────────────
player = PlayerController(y=2, origin_y=-.5)

# ── Game Manager ──────────────────────────────────
game_manager = GameManager(player, map_gen)

# ── HUD ──────────────────────────────────
minimap = MinimapRenderer(map_gen, player)
stats_hud = StatsHUD(player)
inventory_hud = InventoryHUD(player, map_gen)
crosshair = CrosshairHUD()
room_vfx = RoomVFXManager()

intro = IntroSequence(player)


def update():
    """The master engine tick."""
    if intro.active:
        return
        
    if not game_manager.exploration_phase_active:
        return

    # If a card popup is active, pause exploration but keep updating the card
    if game_manager.card_popup.active:
        game_manager.update(time.dt)
        # Lock player movement during card display
        player.speed = 0
        return
    else:
        # Restore movement speed from stat
        player._sync_speed_stat()

    # Core gameplay loop
    map_gen.check_door_triggers(player.position)
    game_manager.check_room_entry(player.position)
    game_manager.update(time.dt)

    # HUD updates
    minimap.sync_cartography()
    minimap.update_telemetry()
    stats_hud.update_stats()
    inventory_hud.update_display()

    # Room-specific floating particles
    room, coord = map_gen.get_room_at_position(player.position)
    if room:
        room_vfx.update_room_effects(room.room_type, player.position, time.dt)

    # Crosshair raycast for interaction prompts
    hit_info = raycast(camera.world_position, camera.forward, distance=6, ignore=(player,))
    if hit_info.hit and hasattr(hit_info.entity, 'is_interactable'):
        crosshair.update_interact(True, hit_info.entity.item_name)
    else:
        crosshair.update_interact(False)


def input(key):
    """Hardware interrupt handler."""
    if intro.active:
        if key == 'space':
            # Skip intro
            intro.step = len(intro.lines)
            intro.finish()
        return

    # Card dismiss on click
    if key == 'left mouse down' and game_manager.card_popup.active:
        game_manager.card_popup.try_dismiss()
        return

    if not game_manager.exploration_phase_active:
        return

    if key == 'left mouse down':
        hit_info = raycast(camera.world_position, camera.forward, distance=6, ignore=(player,))
        if hit_info.hit and hasattr(hit_info.entity, 'is_interactable'):
            game_manager.resolve_item_pickup(hit_info.entity)


app.run()