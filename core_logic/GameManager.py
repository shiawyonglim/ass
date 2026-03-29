"""
GameManager.py — Master game state controller.
Handles the Haunt RNG, card resolution, stat serialization, and Level 2 transition.
"""
from ursina import *
import random
import json
import os
import sys

from core_logic.CardData import (
    OMEN_CARDS, ITEM_CARDS, EVENT_CARDS,
    HAUNT_TABLE, get_haunt_id, OMEN_FALLBACK_HAUNTS,
)
from core_logic.CardUI import CardPopup
from core_logic.HUD_Manager import LoreHUD
from core_logic.AssetManager import asset_manager


class StateSerializer:
    """Exports game state to JSON for the Level 2 handoff."""

    def __init__(self):
        self.save_path = os.path.join(application.asset_folder, 'level_data', 'game_state.json')

    def export_to_level_two(self, player_ref, map_ref, haunt_id, omen_name):
        serializable_grid = {
            f"{k[0]},{k[1]}": room_instance.room_type
            for k, room_instance in map_ref.grid_map.items()
        }
        payload = {
            "player_status": {
                "stats": player_ref.stats,
                "health": {"current": 80, "max": 100},
                "active_debuffs": [],
            },
            "inventory": {
                "omens": player_ref.omens,
                "items": player_ref.items,
                "total_omen_count": len(player_ref.omens),
            },
            "spatial_memory": {
                "total_rooms_spawned": len(map_ref.grid_map),
                "grid_layout": serializable_grid,
                "player_transform": {
                    "x": player_ref.position.x,
                    "y": player_ref.position.y,
                    "z": player_ref.position.z,
                },
            },
            "haunt_execution": {
                "triggered_omen": omen_name,
                "haunt_id": haunt_id,
                "traitor_flag": False,
                "haunt_name": HAUNT_TABLE[haunt_id]["name"],
            },
        }
        with open(self.save_path, 'w') as outfile:
            json.dump(payload, outfile, indent=4)


class GameManager:
    """Central game state controller for the Exploration Phase."""

    def __init__(self, player_reference, map_reference):
        self.player = player_reference
        self.map_gen = map_reference
        self.serializer = StateSerializer()
        self.exploration_phase_active = True
        self.card_popup = CardPopup()
        self.lore_hud = LoreHUD()
        self.awaiting_haunt_roll = False
        self._last_triggering_omen = None
        self._last_room_type = None
        self._last_coord = None

    # ── Card Resolution ──────────────────────────────────

    def resolve_item_pickup(self, target_entity):
        """Called when the player clicks on an interactive entity."""
        if self.card_popup.active:
            return  # Don't stack cards

        item_name = target_entity.item_name

        if getattr(target_entity, 'is_event', False):
            # This is an event marker
            self._resolve_event(item_name)
            destroy(target_entity)
            return

        if target_entity.is_omen:
            # Omen pickup
            card = self._find_card(OMEN_CARDS, item_name)
            if card:
                self.player.add_omen(item_name)
                asset_manager.play_sound('omen_chord.wav')
                print(f"Acquired OMEN: {item_name}")
                self.card_popup.show_omen_card(
                    card, self.player,
                    on_dismiss=lambda: self._after_omen_drawn(item_name)
                )
        else:
            # Regular item pickup
            card = self._find_card(ITEM_CARDS, item_name)
            if card:
                self.player.add_item(item_name)
                asset_manager.play_sound('pickup_sparkle.wav')
                print(f"Acquired ITEM: {item_name}")
                self.card_popup.show_item_card(card, self.player)

        destroy(target_entity)

    def _resolve_event(self, event_name):
        """Show an event card with stat check."""
        card = self._find_card(EVENT_CARDS, event_name)
        if card:
            asset_manager.play_sound('door_warp.wav')
            print(f"EVENT triggered: {event_name}")
            self.card_popup.show_event_card(card, self.player)

    def _after_omen_drawn(self, omen_name):
        """After omen card is dismissed, trigger the haunt roll."""
        # Determine haunt based on current room
        room, coord = self.map_gen.get_room_at_position(self.player.position)
        room_type = room.room_type if room else "Origin_Foyer"
        self._last_triggering_omen = omen_name
        self._last_room_type = room_type

        num_omens = len(self.player.omens)
        self.card_popup.show_haunt_roll(
            num_omens, self.player,
            on_complete=self._on_haunt_roll_result,
        )

    def _on_haunt_roll_result(self, haunt_triggered=False):
        """Handle the haunt roll outcome."""
        if haunt_triggered:
            self.execute_haunt_transition(self._last_triggering_omen, self._last_room_type)
        else:
            print("Haunt roll passed. Safe... for now.")

    # ── Room Entry Events ──────────────────────────────────

    def check_room_entry(self, player_pos):
        """Check if the player has entered a new room and trigger events."""
        room, coord = self.map_gen.get_room_at_position(player_pos)
        if room and not self.map_gen.is_room_visited(coord):
            self.map_gen.mark_room_visited(coord)
            
            # Show lore narrative if available
            if hasattr(room, 'lore_text'):
                self.lore_hud.show_lore(room.lore_text)

            # Auto-trigger event if the room is an event room with no loot
            if room.card_type == "event" and not self.card_popup.active:
                if random.uniform(0, 100) < 35:  # 35% chance of ambient event on entry
                    event_card = random.choice(EVENT_CARDS)
                    print(f"Room event triggered: {event_card['name']}")
                    self.card_popup.show_event_card(event_card, self.player)

        # Continually optimize rendering based on current room
        if coord and coord != self._last_coord:
            self.optimize_room_rendering(coord)
            self._last_coord = coord

    def optimize_room_rendering(self, player_coord):
        """Room Occlusion: Disable rooms that are more than 2 grid spaces away."""
        px, pz = player_coord
        for (gx, gz), room_inst in self.map_gen.grid_map.items():
            dist = abs(gx - px) + abs(gz - pz)
            if dist > 2:
                if room_inst.enabled:
                    room_inst.enabled = False
            else:
                if not room_inst.enabled:
                    room_inst.enabled = True

    # ── Haunt Transition ──────────────────────────────────

    def execute_haunt_transition(self, triggering_omen, room_type):
        """Lock the game and transition to Level 2."""
        self.exploration_phase_active = False
        asset_manager.play_sound('haunt_scream.wav')

        assigned_haunt = get_haunt_id(triggering_omen, room_type)
        haunt_info = HAUNT_TABLE[assigned_haunt]

        print(f"\n{'='*50}")
        print(f"  HAUNT {assigned_haunt}: {haunt_info['name']}")
        print(f"  {haunt_info['description']}")
        print(f"  Hero Goal: {haunt_info['hero_goal']}")
        print(f"{'='*50}\n")

        self.serializer.export_to_level_two(self.player, self.map_gen, assigned_haunt, triggering_omen)

        # Launch Level 2 as a new process
        import subprocess
        level2_path = os.path.join(application.asset_folder, 'level_data', 'level_2_init.py')
        subprocess.Popen([sys.executable, level2_path])

        application.quit()

    # ── Legacy API (backward compat with main.py) ──────────────────

    def omen_drawn(self, omen_name):
        """Legacy API: called from main.py when an omen is picked up."""
        if not self.exploration_phase_active:
            return

        room, coord = self.map_gen.get_room_at_position(self.player.position)
        room_type = room.room_type if room else "Origin_Foyer"

        total_rooms = len(self.map_gen.grid_map)
        omens_held = max(len(self.player.omens), 1)

        rng_roll = random.uniform(0.0, 100.0)
        failure_threshold = (total_rooms * 5) + (omens_held * 10)

        print(f"Rolled {rng_roll:.2f} against Haunt threshold {failure_threshold}.")

        if rng_roll < failure_threshold:
            self.execute_haunt_transition(omen_name, room_type)

    # ── Helpers ──────────────────────────────────

    def _find_card(self, card_list, card_name):
        """Find a card by name in a card list."""
        for card in card_list:
            if card["name"] == card_name:
                return card
        return card_list[0] if card_list else None

    def update(self, dt):
        """Called every frame from the main update loop."""
        self.card_popup.update(dt)