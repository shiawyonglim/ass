"""
PlayerController.py — Stat management wrapper for FirstPersonController.
Handles Speed, Might, Sanity, Knowledge with clamping and death checks.
"""
from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

class PlayerController(FirstPersonController):
    """Extended FPS controller with RPG stats and inventory."""

    STAT_MIN = 0
    STAT_MAX = 8

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Core stats (Betrayal-style)
        self.stats = {
            "speed": 4,
            "might": 3,
            "sanity": 5,
            "knowledge": 2,
        }

        # Inventory
        self.omens = []
        self.items = []
        self.events_survived = 0
        self.is_dead = False

        # Movement speed derived from stat
        self._sync_speed_stat()

    # ── Stat Modification ──────────────────────────────────

    def modify_stat(self, stat_name, delta):
        """Safely modify a stat by delta, clamped to [STAT_MIN, STAT_MAX]."""
        if stat_name not in self.stats:
            return
        old_val = self.stats[stat_name]
        self.stats[stat_name] = max(self.STAT_MIN, min(self.STAT_MAX, old_val + delta))

        # Sync movement speed when speed stat changes
        if stat_name == "speed":
            self._sync_speed_stat()

        # Death check: if any physical stat hits 0
        if self.stats["might"] <= 0 or self.stats["speed"] <= 0:
            self._trigger_physical_death()
        if self.stats["sanity"] <= 0 or self.stats["knowledge"] <= 0:
            self._trigger_mental_death()

    def apply_stat_effects(self, effect_dict):
        """Apply a dictionary of {stat_name: delta} effects."""
        if not effect_dict:
            return
        for stat_name, delta in effect_dict.items():
            self.modify_stat(stat_name, delta)

    def get_stat(self, stat_name):
        """Get current value of a stat."""
        return self.stats.get(stat_name, 0)

    # ── Dice Rolling ──────────────────────────────────

    def roll_stat_check(self, stat_name, difficulty):
        """
        Roll dice equal to the stat value. Each die is 0-2.
        Returns (success: bool, roll_total: int, needed: int).
        """
        import random
        stat_val = self.get_stat(stat_name)
        dice_count = max(1, stat_val)  # At least 1 die
        roll_total = sum(random.randint(0, 2) for _ in range(dice_count))
        return roll_total >= difficulty, roll_total, difficulty

    # ── Internal ──────────────────────────────────

    def _sync_speed_stat(self):
        """Map the speed stat (0-8) to actual movement speed."""
        self.speed = 2 + (self.stats["speed"] * 0.75)

    def _trigger_physical_death(self):
        """Called when might or speed hits 0."""
        if not self.is_dead:
            self.is_dead = True
            self.speed = 0
            print("DEATH: Physical collapse. Your body gives out.")

    def _trigger_mental_death(self):
        """Called when sanity or knowledge hits 0."""
        if not self.is_dead:
            self.is_dead = True
            self.speed = 0
            print("DEATH: Mental collapse. Your mind shatters.")

    # ── Inventory Helpers ──────────────────────────────────

    def add_omen(self, omen_name):
        self.omens.append(omen_name)

    def add_item(self, item_name):
        self.items.append(item_name)

    def has_item(self, item_name):
        return item_name in self.items

    def consume_item(self, item_name):
        """Remove and return True if player has the item."""
        if item_name in self.items:
            self.items.remove(item_name)
            return True
        return False
