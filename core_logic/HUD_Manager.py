"""
HUD_Manager.py — In-game UI overlay.
Minimap, player stats, inventory count, crosshair, and room card type indicator.
All elements positioned to avoid overlap.
"""
from ursina import *


class MinimapRenderer:
    """Real-time minimap in the top-right corner."""

    def __init__(self, map_reference, player_reference):
        self.map_gen = map_reference
        self.player = player_reference

        self.origin_x = 0.68
        self.origin_y = 0.32
        self.grid_scale = 0.028

        self.rendered_nodes = {}

        # Minimap frame
        self.minimap_frame = Entity(
            parent=camera.ui, model='quad',
            color=color.rgb32(60, 40, 80),
            scale=(0.28, 0.28),
            position=(self.origin_x, self.origin_y), z=1.5
        )
        # Minimap inner background
        self.minimap_bg = Entity(
            parent=camera.ui, model='quad',
            color=color.rgba32(10, 5, 20, 200),
            scale=(0.26, 0.26),
            position=(self.origin_x, self.origin_y), z=1
        )

        # Label
        Text(text="MAP", parent=camera.ui, scale=0.8,
             position=(self.origin_x - 0.04, self.origin_y + 0.15),
             color=color.rgb32(180, 160, 255))

        # Player blip
        self.player_icon = Entity(
            parent=camera.ui, model='quad',
            color=color.rgb32(0, 255, 200),
            scale=(0.018, 0.018)
        )
        self.player_icon.z = -1

    def sync_cartography(self):
        for (grid_x, grid_z), room_instance in self.map_gen.grid_map.items():
            if (grid_x, grid_z) not in self.rendered_nodes:
                # Use bright minimap colors based on room card_type
                if room_instance.card_type == "omen":
                    map_col = color.rgb32(200, 50, 255)
                elif room_instance.card_type == "item":
                    map_col = color.rgb32(255, 200, 50)
                else:
                    map_col = color.rgb32(80, 120, 200)

                node = Entity(
                    parent=camera.ui, model='quad',
                    color=map_col,
                    scale=(self.grid_scale * 0.85, self.grid_scale * 0.85),
                    position=(
                        self.origin_x + (grid_x * self.grid_scale),
                        self.origin_y + (grid_z * self.grid_scale),
                    ),
                )
                self.rendered_nodes[(grid_x, grid_z)] = node

    def update_telemetry(self):
        gx = round(self.player.position.x / self.map_gen.grid_size)
        gz = round(self.player.position.z / self.map_gen.grid_size)
        self.player_icon.position = (
            self.origin_x + (gx * self.grid_scale),
            self.origin_y + (gz * self.grid_scale),
        )


class StatsHUD:
    """Player stats displayed as colored bars in the bottom-left."""

    STAT_CONFIG = [
        ("speed",     "SPD", color.rgb32(0, 200, 255)),
        ("might",     "MGT", color.rgb32(255, 80, 80)),
        ("sanity",    "SAN", color.rgb32(180, 80, 255)),
        ("knowledge", "KNW", color.rgb32(80, 255, 120)),
    ]

    def __init__(self, player_reference):
        self.player = player_reference
        self.stat_bars = {}
        self.stat_values = {}

        # Background panel
        Entity(parent=camera.ui, model='quad',
               color=color.rgba32(10, 5, 20, 180),
               scale=(0.32, 0.22),
               position=(-0.72, -0.38), z=1)

        x_pos = -0.85
        start_y = -0.30

        for i, (stat_name, label, stat_color) in enumerate(self.STAT_CONFIG):
            y_pos = start_y - (i * 0.05)

            # Label
            Text(text=label, parent=camera.ui, scale=1.0,
                 position=(x_pos, y_pos), color=stat_color)

            # Bar background
            Entity(parent=camera.ui, model='quad',
                   color=color.rgba32(20, 15, 30, 220),
                   scale=(0.18, 0.028),
                   position=(x_pos + 0.13, y_pos + 0.006),
                   origin=(-0.5, 0), z=0.5)

            # Bar fill
            bar_fill = Entity(parent=camera.ui, model='quad',
                              color=stat_color,
                              scale=(0.18, 0.028),
                              position=(x_pos + 0.13, y_pos + 0.006),
                              origin=(-0.5, 0), z=0.1)

            # Numeric value
            value_text = Text(text=str(self.player.get_stat(stat_name)),
                              parent=camera.ui, scale=1.0,
                              position=(x_pos + 0.33, y_pos),
                              color=color.white)

            self.stat_bars[stat_name] = (bar_fill, stat_color)
            self.stat_values[stat_name] = value_text

    def update_stats(self):
        max_stat = self.player.STAT_MAX
        for stat_name, (bar, base_color) in self.stat_bars.items():
            current = self.player.get_stat(stat_name)
            ratio = current / max_stat if max_stat > 0 else 0
            bar.scale_x = 0.18 * ratio
            self.stat_values[stat_name].text = str(current)

            if current <= 1:
                bar.color = color.rgb32(255, 40, 40)
            elif current <= 2:
                bar.color = color.rgb32(255, 160, 40)
            else:
                bar.color = base_color


class InventoryHUD:
    """Displays omen/item counts, room name, and room card type in the top-left."""

    def __init__(self, player_reference, map_reference):
        self.player = player_reference
        self.map_gen = map_reference

        # Background panel
        Entity(parent=camera.ui, model='quad',
               color=color.rgba32(10, 5, 20, 180),
               scale=(0.45, 0.10),
               position=(-0.66, 0.43), z=1)

        self.inventory_text = Text(
            text="", parent=camera.ui, scale=1.1,
            position=(-0.85, 0.46), color=color.rgb32(220, 220, 255),
        )
        self.room_text = Text(
            text="", parent=camera.ui, scale=0.9,
            position=(-0.85, 0.41), color=color.rgb32(180, 180, 200),
        )

    def update_display(self):
        omens = len(self.player.omens)
        items = len(self.player.items)
        rooms = len(self.map_gen.grid_map)
        self.inventory_text.text = f"Omens: {omens}  |  Items: {items}  |  Rooms: {rooms}"

        room, coord = self.map_gen.get_room_at_position(self.player.position)
        if room:
            room_name = room.room_type.replace("_", " ")
            card_indicator = ""
            if room.card_type == "omen":
                card_indicator = "  [OMEN ROOM]"
                self.room_text.color = color.rgb32(200, 80, 255)
            elif room.card_type == "item":
                card_indicator = "  [ITEM ROOM]"
                self.room_text.color = color.rgb32(255, 220, 80)
            else:
                card_indicator = "  [EVENT ROOM]"
                self.room_text.color = color.rgb32(80, 180, 255)
            self.room_text.text = f"{room_name}{card_indicator}"


class CrosshairHUD:
    """Crosshair with dynamic color and interaction prompt."""

    def __init__(self):
        # Center dot
        self.crosshair = Entity(
            parent=camera.ui, model='quad',
            color=color.rgb32(200, 200, 255),
            scale=0.005, position=(0, 0), z=-2
        )
        # Horizontal arm
        self.h_line = Entity(
            parent=camera.ui, model='quad',
            color=color.rgba32(200, 200, 255, 120),
            scale=(0.018, 0.0015), position=(0, 0), z=-2
        )
        # Vertical arm
        self.v_line = Entity(
            parent=camera.ui, model='quad',
            color=color.rgba32(200, 200, 255, 120),
            scale=(0.0015, 0.018), position=(0, 0), z=-2
        )

        self.prompt_bg = Entity(
            parent=camera.ui, model='quad',
            color=color.rgba32(0, 0, 0, 150),
            scale=(0.3, 0.05),
            position=(0, -0.06),
            z=-1,
            enabled=False
        )

        self.interact_prompt = Text(
            text="", parent=camera.ui, scale=1.2,
            position=(0, -0.06), color=color.rgb32(255, 220, 80),
            origin=(0, 0), z=-2
        )

    def update_interact(self, looking_at_interactable, item_name=""):
        if looking_at_interactable:
            self.crosshair.color = color.rgb32(255, 220, 50)
            self.crosshair.scale = 0.007
            display_name = item_name.replace("_", " ")
            self.interact_prompt.text = f"[Click] {display_name}"
            self.prompt_bg.enabled = True
        else:
            self.crosshair.color = color.rgb32(200, 200, 255)
            self.crosshair.scale = 0.005
            self.interact_prompt.text = ""
            self.prompt_bg.enabled = False

class LoreHUD:
    """Displays cryptic lore text when the player enters a new room."""

    def __init__(self):
        self.text_element = Text(
            text="", parent=camera.ui, scale=1.3,
            position=(0, -0.2), origin=(0, 0),
            color=color.rgb32(200, 200, 220, 0), z=-5
        )
        self.active_invoke = None

    def show_lore(self, text):
        # Cancel any ongoing fade out
        if self.active_invoke:
            self.active_invoke.pause()

        self.text_element.text = f'"{text}"'
        self.text_element.color = color.rgb32(200, 200, 220, 0)
        self.text_element.animate_color(color.rgb32(200, 200, 220, 255), duration=1.0)

        # Fade out after 4 seconds
        self.active_invoke = invoke(
            lambda: self.text_element.animate_color(color.rgb32(200, 200, 220, 0), duration=1.5),
            delay=4.0
        )