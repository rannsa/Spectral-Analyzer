import pygame

try:
    from ..mode_base import VisualizationMode
except (ImportError, ValueError):
    if __name__ == "__main__":
        print("\n" + "!" * 60)
        print("  MISTAKE-PROOFING: This file is a component, not the main app.")
        print("  Please switch to and run 'visualizer_sim61.py' instead.")
        print("!" * 60 + "\n")
        import sys
        sys.exit(0)
    raise

class OscilloscopeMode(VisualizationMode):
    name = 'Oscilloscope'
    default_settings = {
        'primary_color': 190.0,
        'secondary_color': 0.0,
        'accent_color': 0.0,
        'background': (8, 8, 16),
        'grid_color': (30, 40, 60),
        'amplitude': 0.85,
        'sensitivity': 1.21,
        'speed': 1.0,
        'thickness': 3.0,
        'resolution_fft': 2048,
    }

    ui_elements = [
        {
            'type': 'slider', 'internal_key': 'sensitivity', 'label': 'Sensitivity/Gain',
            'min': 0.0, 'max': 2.0, 'default': 1.21,
            'help_text': 'Adjust the overall responsiveness to audio input.'
        },
        {
            'type': 'slider', 'internal_key': 'amplitude', 'label': 'Amplitude',
            'min': 0.1, 'max': 2.0, 'default': 0.85,
            'help_text': 'Adjust the vertical scaling of the waveform.'
        },
        {
            'type': 'slider', 'internal_key': 'thickness', 'label': 'Thickness',
            'min': 0.1, 'max': 4.0, 'default': 3.0,
            'help_text': 'Adjust the line weight of the oscilloscope trace.'
        },
        {
            'type': 'slider', 'internal_key': 'primary_color', 'label': 'Trace Color',
            'min': 0, 'max': 360, 'default': 190, 'is_int': True, 'color_mode': 'hue',
            'help_text': 'Pick the color of the oscilloscope trace.'
        },
        {
            'type': 'slider', 'internal_key': 'secondary_color', 'label': 'Secondary Color',
            'min': 0, 'max': 360, 'default': 0, 'is_int': True, 'color_mode': 'hue'
        },
        {
            'type': 'slider', 'internal_key': 'accent_color', 'label': 'Accent Color',
            'min': 0, 'max': 360, 'default': 0, 'is_int': True, 'color_mode': 'hue'
        },
    ]

    def render(self, surface, audio_state, bounds):
        surface.fill(self.settings['background'])
        width, height = bounds.width, bounds.height
        if audio_state.waveform is None or len(audio_state.waveform) == 0:
            return

        # Draw grid lines
        for y in range(0, height, max(1, height // 6)):
            pygame.draw.line(surface, self.settings['grid_color'], (0, y), (width, y), 1)
        for x in range(0, width, max(1, width // 8)):
            pygame.draw.line(surface, self.settings['grid_color'], (x, 0), (x, height), 1)

        samples = audio_state.waveform
        if len(samples) > width:
            step = len(samples) // width
            samples = samples[::step]
        else:
            step = 1

        center_y = height // 2
        scale = center_y * self.settings['amplitude']
        points = []
        for x in range(min(width, len(samples))):
            value = samples[x]
            y = int(center_y - value * scale)
            points.append((x, y))

        if len(points) > 1:
            pygame.draw.lines(surface, self.settings.get('primary_color', (80, 230, 250)), False, points, int(self.settings.get('thickness', 3.0)))
