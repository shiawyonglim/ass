"""
CardUI.py — Visual card popup system with dice roll animation.
Displays Item/Event/Omen cards and handles stat check dice rolls.
"""
from ursina import *
import random
import math

class DiceRoller:
    """Animated dice roll display for stat checks and haunt rolls."""

    def __init__(self):
        self.dice_entities = []
        self.rolling = False
        self.roll_timer = 0
        self.roll_duration = 1.5  # seconds of rolling animation
        self.final_values = []
        self.callback = None

    def start_roll(self, num_dice, callback=None):
        """Begin a dice roll animation with N dice (each 0-2)."""
        self.clear()
        self.rolling = True
        self.roll_timer = 0
        self.callback = callback
        self.final_values = [random.randint(0, 2) for _ in range(num_dice)]

        # Create dice UI entities
        total_width = num_dice * 0.08
        start_x = -total_width / 2
        for i in range(num_dice):
            die = Text(
                text=str(random.randint(0, 2)),
                parent=camera.ui,
                scale=3,
                position=(start_x + i * 0.08, -0.15),
                color=color.white,
                origin=(0, 0)
            )
            bg = Entity(
                parent=camera.ui,
                model='quad',
                color=color.rgba32(40, 0, 60, 200),
                scale=(0.06, 0.06),
                position=(start_x + i * 0.08, -0.15),
                z=0.1
            )
            self.dice_entities.append((die, bg))

    def update_roll(self, dt):
        """Call every frame to animate the dice."""
        if not self.rolling:
            return

        self.roll_timer += dt

        if self.roll_timer < self.roll_duration:
            # Randomize displayed values during roll
            for i, (die_text, bg) in enumerate(self.dice_entities):
                die_text.text = str(random.randint(0, 2))
                # Shake effect
                shake = math.sin(self.roll_timer * 30 + i) * 0.005
                die_text.x += shake
        else:
            # Show final values
            for i, (die_text, bg) in enumerate(self.dice_entities):
                die_text.text = str(self.final_values[i])
                die_text.color = color.rgb32(255, 220, 100) if self.final_values[i] == 2 else color.white

            self.rolling = False
            if self.callback:
                invoke(self.callback, sum(self.final_values), delay=0.8)

    def clear(self):
        """Remove all dice from screen."""
        for die_text, bg in self.dice_entities:
            destroy(die_text)
            destroy(bg)
        self.dice_entities.clear()
        self.rolling = False


class CardPopup:
    """Displays a card as a UI modal with description and effects."""

    def __init__(self):
        self.active = False
        self.elements = []
        self.dice_roller = DiceRoller()
        self.pending_event = None
        self.player_ref = None
        self.on_dismiss = None

    def show_item_card(self, card_data, player_ref, on_dismiss=None):
        """Display an item card. Auto-applies stat effects."""
        self.player_ref = player_ref
        self._build_card_frame(
            title=card_data["name"].replace("_", " "),
            description=card_data["description"],
            card_type="ITEM",
            frame_color=color.rgb32(255, 200, 50),
            effects=card_data.get("stat_effect", {}),
        )
        self.on_dismiss = on_dismiss
        # Auto-apply item effects
        player_ref.apply_stat_effects(card_data.get("stat_effect", {}))
        self.active = True

    def show_omen_card(self, card_data, player_ref, on_dismiss=None):
        """Display an omen card with foreboding styling."""
        self.player_ref = player_ref
        self._build_card_frame(
            title=card_data["name"].replace("_", " "),
            description=card_data["description"],
            card_type="OMEN",
            frame_color=color.rgb32(180, 0, 255),
            effects=card_data.get("stat_effect", {}),
        )
        self.on_dismiss = on_dismiss
        player_ref.apply_stat_effects(card_data.get("stat_effect", {}))
        self.active = True

    def show_event_card(self, event_data, player_ref, on_complete=None):
        """Display an event card with a stat check dice roll."""
        self.player_ref = player_ref
        self.pending_event = event_data

        self._build_card_frame(
            title=event_data["name"].replace("_", " "),
            description=event_data["description"],
            card_type="EVENT",
            frame_color=color.rgb32(50, 150, 255),
            effects=None,
            stat_check=f"Roll {event_data['check_stat'].upper()} ≥ {event_data['difficulty']}",
        )
        self.on_dismiss = on_complete
        self.active = True

        # Auto-roll after a short delay
        stat_val = player_ref.get_stat(event_data["check_stat"])
        dice_count = max(1, stat_val)
        invoke(lambda: self.dice_roller.start_roll(dice_count, self._on_event_roll_complete), delay=0.5)

    def _on_event_roll_complete(self, roll_total):
        """Handle the result of an event dice roll."""
        if not self.pending_event:
            return

        event = self.pending_event
        difficulty = event["difficulty"]
        success = roll_total >= difficulty

        # Show result
        result_data = event["success"] if success else event["failure"]
        result_color = color.rgb32(100, 255, 100) if success else color.rgb32(255, 80, 80)

        result_text = Text(
            text=f"{'SUCCESS' if success else 'FAILURE'} ({roll_total}/{difficulty})\n{result_data['text']}",
            parent=camera.ui,
            scale=1.2,
            position=(0, -0.28),
            color=result_color,
            origin=(0, 0),
            wordwrap=40,
        )
        self.elements.append(result_text)

        # Apply effects
        self.player_ref.apply_stat_effects(result_data.get("effect", {}))
        self.player_ref.events_survived += 1

        self.pending_event = None

    def show_haunt_roll(self, num_omens, player_ref, on_complete=None):
        """Special 6-die haunt roll. Triggers if roll < num_omens."""
        self.player_ref = player_ref

        self._build_card_frame(
            title="THE HAUNT ROLL",
            description=f"Roll 6 dice. If total < {num_omens} (omens in play), the HAUNT begins!",
            card_type="HAUNT ROLL",
            frame_color=color.rgb32(255, 0, 0),
            effects=None,
        )
        self.on_dismiss = on_complete
        self.active = True

        invoke(lambda: self.dice_roller.start_roll(6, lambda total: self._on_haunt_roll(total, num_omens)), delay=0.5)

    def _on_haunt_roll(self, roll_total, num_omens):
        """Handle haunt roll result."""
        haunt_triggered = roll_total < num_omens

        result_color = color.rgb32(255, 0, 0) if haunt_triggered else color.rgb32(100, 255, 100)
        result_str = "THE HAUNT BEGINS!" if haunt_triggered else "Safe... for now."

        result_text = Text(
            text=f"Rolled {roll_total} vs {num_omens} omens — {result_str}",
            parent=camera.ui,
            scale=1.4,
            position=(0, -0.28),
            color=result_color,
            origin=(0, 0),
        )
        self.elements.append(result_text)

        # Store result for the game manager to read
        self._haunt_triggered = haunt_triggered

    def _build_card_frame(self, title, description, card_type, frame_color, effects=None, stat_check=None):
        """Build the shared card UI frame."""
        self.dismiss()

        # Darken overlay
        overlay = Entity(parent=camera.ui, model='quad', color=color.rgba32(0, 0, 0, 180), scale=(2, 2), z=0.5)

        # Card background
        card_bg = Entity(parent=camera.ui, model='quad', color=color.rgba32(20, 15, 30, 240), scale=(0.5, 0.55), z=0.2)

        # Card border
        card_border = Entity(parent=camera.ui, model='quad', color=frame_color, scale=(0.52, 0.57), z=0.3)

        # Card type label
        type_label = Text(
            text=f"— {card_type} —",
            parent=camera.ui,
            scale=1.0,
            position=(0, 0.22),
            color=frame_color,
            origin=(0, 0),
        )

        # Title
        title_text = Text(
            text=title,
            parent=camera.ui,
            scale=1.8,
            position=(0, 0.16),
            color=color.white,
            origin=(0, 0),
        )

        # Description
        desc_text = Text(
            text=description,
            parent=camera.ui,
            scale=1.0,
            position=(0, 0.06),
            color=color.rgba32(200, 200, 200, 255),
            origin=(0, 0),
            wordwrap=35,
        )

        self.elements = [overlay, card_bg, card_border, type_label, title_text, desc_text]

        # Stat effects display
        if effects:
            effect_lines = []
            for stat, val in effects.items():
                sign = "+" if val > 0 else ""
                effect_lines.append(f"{stat.upper()}: {sign}{val}")
            effect_str = "  |  ".join(effect_lines)
            effect_text = Text(
                text=effect_str,
                parent=camera.ui,
                scale=1.2,
                position=(0, -0.06),
                color=color.rgb32(255, 220, 100),
                origin=(0, 0),
            )
            self.elements.append(effect_text)

        # Stat check label
        if stat_check:
            check_text = Text(
                text=stat_check,
                parent=camera.ui,
                scale=1.3,
                position=(0, -0.06),
                color=color.rgb32(100, 200, 255),
                origin=(0, 0),
            )
            self.elements.append(check_text)

        # Dismiss prompt
        prompt = Text(
            text="[Click to continue]",
            parent=camera.ui,
            scale=0.9,
            position=(0, -0.24),
            color=color.rgba32(150, 150, 150, 200),
            origin=(0, 0),
        )
        self.elements.append(prompt)

    def update(self, dt):
        """Call every frame."""
        self.dice_roller.update_roll(dt)

    def try_dismiss(self):
        """Attempt to dismiss the card (called on click)."""
        if self.active and not self.dice_roller.rolling and self.pending_event is None:
            callback = self.on_dismiss
            haunt_result = getattr(self, '_haunt_triggered', None)
            self.dismiss()
            if callback:
                if haunt_result is not None:
                    callback(haunt_result)
                else:
                    callback()

    def dismiss(self):
        """Remove all card UI elements."""
        for e in self.elements:
            destroy(e)
        self.elements.clear()
        self.dice_roller.clear()
        self.active = False
        self.pending_event = None
        self._haunt_triggered = None
        self.on_dismiss = None
