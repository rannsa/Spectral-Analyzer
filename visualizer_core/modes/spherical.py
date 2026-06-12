import math
import pygame
import numpy as np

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

class SphericalMode(VisualizationMode):
    name = 'Spherical'
    default_settings = {
        'primary_color': 45.0,
        'secondary_color': 0.0,
        'accent_color': 200.0,
        'background': (5, 5, 15),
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
            'type': 'slider', 'internal_key': 'speed', 'label': 'Speed',
            'min': 0.5, 'max': 5.0, 'default': 1.0,
            'help_text': 'Control animation speed and update pacing.'
        },
        {
            'type': 'slider', 'internal_key': 'thickness', 'label': 'Thickness',
            'min': 0.1, 'max': 4.0, 'default': 3.0,
            'help_text': 'Adjust the scale and line weight of the visualization.'
        },
        {
            'type': 'slider', 'internal_key': 'primary_color', 'label': 'Sphere Color',
            'min': 0, 'max': 360, 'default': 45, 'is_int': True, 'color_mode': 'hue',
            'help_text': 'Pick the primary color for the sphere.'
        },
        {
            'type': 'slider', 'internal_key': 'secondary_color', 'label': 'Secondary Color',
            'min': 0, 'max': 360, 'default': 0, 'is_int': True, 'color_mode': 'hue'
        },
        {
            'type': 'slider', 'internal_key': 'accent_color', 'label': 'Ray Color',
            'min': 0, 'max': 360, 'default': 200, 'is_int': True, 'color_mode': 'hue',
            'help_text': 'Pick the accent color for the audio rays.'
        },
    ]

    def render(self, surface, audio_state, bounds):
        surface.fill(self.settings['background'])
        width, height = bounds.width, bounds.height
        center = (width // 2, height // 2)
        radius = int(min(width, height) * 0.18)
        rms = min(1.0, audio_state.master_volume / 5000.0)
        circle_radius = radius + int(rms * radius * 0.8)

        # Ensure colors are tuples before drawing to prevent crashes on initial Hue float load
        p_color = self.settings.get('primary_color', (250, 210, 120))
        a_color = self.settings.get('accent_color', (80, 210, 255))
        
        pygame.draw.circle(surface, p_color if isinstance(p_color, (list, tuple)) else (255,255,255), center, circle_radius, 2)
        pygame.draw.circle(surface, a_color if isinstance(a_color, (list, tuple)) else (255,255,255), center, int(circle_radius * 0.24))

        bands = audio_state.band_values
        for idx, value in enumerate(bands):
            angle = idx * (2 * math.pi / max(1, len(bands)))
            line_length = int(value / max(1.0, max(bands)) * min(width, height) * 0.24)
            start = (
                center[0] + int(math.cos(angle) * circle_radius * 0.8),
                center[1] + int(math.sin(angle) * circle_radius * 0.8),
            )
            end = (
                start[0] + int(math.cos(angle) * line_length),
                start[1] + int(math.sin(angle) * line_length),
            )
            pygame.draw.line(surface, a_color if isinstance(a_color, (list, tuple)) else (255,255,255), start, end, 4)

        font = pygame.font.Font(None, 28)
        label = font.render('Spherical', True, (220, 220, 220))
        surface.blit(label, (center[0] - label.get_width() // 2, height - 40))
