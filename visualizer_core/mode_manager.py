class VisualizationManager:
    def __init__(self, modes, split_screen=False):
        self.modes = modes
        self.active_index = 0
        self.split_screen = split_screen

    def current_mode(self):
        return self.modes[self.active_index]

    def next_mode(self):
        self.active_index = (self.active_index + 1) % len(self.modes)

    def previous_mode(self):
        self.active_index = (self.active_index - 1) % len(self.modes)

    def select_mode(self, index):
        if 0 <= index < len(self.modes):
            self.active_index = index

    def toggle_split(self):
        self.split_screen = not self.split_screen

    def render(self, surface, audio_state):
        if self.split_screen and len(self.modes) >= 2:
            width = surface.get_width() // 2
            height = surface.get_height()
            left_rect = surface.subsurface((0, 0, width, height))
            right_rect = surface.subsurface((width, 0, width, height))
            self.current_mode().render(left_rect, audio_state, left_rect.get_rect())
            self.modes[(self.active_index + 1) % len(self.modes)].render(right_rect, audio_state, right_rect.get_rect())
        else:
            self.current_mode().render(surface, audio_state, surface.get_rect())
