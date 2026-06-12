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

class SpectrumMode(VisualizationMode):
    name = 'Spectrum'
    default_settings = {
        'primary_color': 200.0,
        'secondary_color': 0.0,
        'accent_color': 0.0,
        'background': (3, 3, 5),
        'grid_color': (40, 60, 90),
        'sensitivity': 1.21,
        'resolution_fft': 2048,
        'num_bars': 120,
        'rainbow_mode': True,
        'peak_decay': 1.8,
    }

    ui_elements = [
        {
            'type': 'slider', 'internal_key': 'sensitivity', 'label': 'Sensitivity/Gain',
            'min': 0.1, 'max': 4.0, 'default': 1.21,
            'help_text': 'Adjust the overall responsiveness to audio input.'
        },
        {
            'type': 'slider', 'internal_key': 'num_bars', 'label': 'Bar Density',
            'min': 20, 'max': 180, 'default': 120, 'is_int': True,
            'help_text': 'Adjust the number of spectrum display lines.'
        },
        {
            'type': 'slider', 'internal_key': 'peak_decay', 'label': 'Gravity',
            'min': 0.1, 'max': 10.0, 'default': 1.8,
            'help_text': 'Adjust how fast the peak dots fall.'
        },
        {
            'type': 'slider', 'internal_key': 'resolution_fft', 'label': 'Resolution/FFT',
            'min': 512, 'max': 4096, 'default': 2048, 'is_int': True,
            'help_text': 'Adjust the FFT window size for audio analysis.'
        },
        {
            'type': 'slider', 'internal_key': 'primary_color', 'label': 'Primary Color',
            'min': 0, 'max': 360, 'default': 200, 'is_int': True, 'color_mode': 'hue'
        },
    ]

    def __init__(self, settings=None):
        super().__init__(settings)
        self.peak_bars = None
        self.bin_indices = None
        self._last_fft_res = 0
        self._last_num_bars = 0
        self._last_sample_rate = 0

    def _setup_bins(self, fft_res, num_bars, sample_rate):
        """Calculates logarithmic frequency bin boundaries."""
        freq_bins = np.logspace(np.log10(40), np.log10(16000), num_bars + 1)
        fft_frequencies = np.fft.rfftfreq(fft_res, 1.0 / sample_rate)
        self.bin_indices = np.searchsorted(fft_frequencies, freq_bins)
        self.peak_bars = np.zeros(num_bars)
        self._last_fft_res = fft_res
        self._last_num_bars = num_bars
        self._last_sample_rate = sample_rate

    def get_spectrum_color(self, index, total_bars, base_hue_rgb):
        """Calculates color based on index. Uses rainbow if enabled, else uses UI color."""
        phase = index / total_bars
        r = int(max(0, min(255, (np.sin(phase * 2 * np.pi) * 127 + 128))))
        g = int(max(0, min(255, (np.sin((phase * 2 * np.pi) + (2 * np.pi / 3)) * 127 + 128))))
        b = int(max(0, min(255, (np.sin((phase * 2 * np.pi) + (4 * np.pi / 3)) * 127 + 128))))
        return (r, g, b)

    def render(self, surface, audio_state, bounds):
        width, height = bounds.width, bounds.height
        surface.fill(self.settings.get('background', (3, 3, 5)))
        
        fft_mag = audio_state.fft_values
        fft_res = self.settings.get('resolution_fft', 2048)
        num_bars = self.settings.get('num_bars', 120)
        sensitivity = self.settings.get('sensitivity', 1.21)
        primary_rgb = self.settings.get('primary_color', (100, 200, 255))
        decay_rate = self.settings.get('peak_decay', 1.8)

        if self.bin_indices is None or self._last_fft_res != fft_res or self._last_num_bars != num_bars or self._last_sample_rate != audio_state.sample_rate:
            self._setup_bins(fft_res, num_bars, audio_state.sample_rate)

        bar_width = width / num_bars

        for i in range(num_bars):
            start_idx = self.bin_indices[i]
            end_idx = max(start_idx + 1, self.bin_indices[i+1])
            
            # Calculate energy and apply frequency-dependent weighting
            chunk_energy = np.mean(fft_mag[start_idx:end_idx]) if len(fft_mag) > start_idx else 0
            weight = (45 + (i * 0.4)) * sensitivity
            
            bar_h = int(np.clip(chunk_energy * weight, 0, height - 30))
            
            # Peak falling logic
            if bar_h >= self.peak_bars[i]:
                self.peak_bars[i] = bar_h
            else:
                self.peak_bars[i] = max(0, self.peak_bars[i] - decay_rate)

            x_pos = int(i * bar_width)
            w_pixels = max(1, int((i + 1) * bar_width) - x_pos - 1)
            
            color = self.get_spectrum_color(i, num_bars, primary_rgb)
            
            # Draw Spectrum Bar
            pygame.draw.rect(surface, color, (x_pos, height - bar_h, w_pixels, bar_h))
            # Draw Peak Dot
            pygame.draw.rect(surface, (240, 240, 255), (x_pos, height - int(self.peak_bars[i]) - 5, w_pixels, 2))
