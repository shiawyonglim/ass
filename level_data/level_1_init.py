"""
level_1_init.py — Alternative exploration phase entry point.
Can be run directly for testing, or launched from main.py.
"""
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ursina import *
from core_logic.PlayerController import PlayerController
from core_logic.MapGenerator import MapGenerator
from core_logic.GameManager import GameManager
from core_logic.HUD_Manager import MinimapRenderer, StatsHUD, InventoryHUD, CrosshairHUD


class ExplorationBootloader:
    def __init__(self):
        # HUD Components
        self.crosshair = CrosshairHUD()

        # Architecture Boot
        self.map_gen = MapGenerator()
        self.map_gen.initialize_pool()
        self.map_gen.spawn_origin()

        # Player
        self.player = PlayerController(y=2, origin_y=-.5)

        # Game Systems
        self.game_manager = GameManager(self.player, self.map_gen)
        self.minimap = MinimapRenderer(self.map_gen, self.player)
        self.stats_hud = StatsHUD(self.player)
        self.inventory_hud = InventoryHUD(self.player, self.map_gen)


if __name__ == '__main__':
    app = Ursina()
    window.title = 'Lunar Phase: Level 1 (Exploration)'
    window.borderless = False

    bootloader = ExplorationBootloader()

    def update():
        if not bootloader.game_manager.exploration_phase_active:
            return

        if bootloader.game_manager.card_popup.active:
            bootloader.game_manager.update(time.dt)
            bootloader.player.speed = 0
            return
        else:
            bootloader.player._sync_speed_stat()

        bootloader.map_gen.check_door_triggers(bootloader.player.position)
        bootloader.game_manager.check_room_entry(bootloader.player.position)
        bootloader.game_manager.update(time.dt)

        bootloader.minimap.sync_cartography()
        bootloader.minimap.update_telemetry()
        bootloader.stats_hud.update_stats()
        bootloader.inventory_hud.update_display()

        hit_info = raycast(camera.world_position, camera.forward, distance=6, ignore=(bootloader.player,))
        if hit_info.hit and hasattr(hit_info.entity, 'is_interactable'):
            bootloader.crosshair.update_interact(True, hit_info.entity.item_name)
        else:
            bootloader.crosshair.update_interact(False)

    def input(key):
        if key == 'left mouse down' and bootloader.game_manager.card_popup.active:
            bootloader.game_manager.card_popup.try_dismiss()
            return

        if not bootloader.game_manager.exploration_phase_active:
            return

        if key == 'left mouse down':
            hit_info = raycast(camera.world_position, camera.forward, distance=6, ignore=(bootloader.player,))
            if hit_info.hit and hasattr(hit_info.entity, 'is_interactable'):
                bootloader.game_manager.resolve_item_pickup(hit_info.entity)

    app.run()