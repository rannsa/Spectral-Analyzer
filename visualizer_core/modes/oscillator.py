import math
import random
import numpy as np
import pygame

try:
    from ..mode_base import VisualizationMode
except (ImportError, ValueError):
    # This block provides a helpful message if the file is run directly by mistake
    if __name__ == "__main__":
        print("\n" + "!" * 60)
        print("  MISTAKE-PROOFING: This file is a component, not the main app.")
        print("  Please switch to and run 'visualizer_sim61.py' instead.")
        print("!" * 60 + "\n")
        import sys
        sys.exit(0)
    raise

class WaveMachineMode(VisualizationMode):
    name = 'Wave Machine'
    default_settings = {
        'background': (0, 0, 0),
        'line_color': (255, 255, 255),
        'line_width': 6,
        'speed': 1.0,
        'amplitude': 0.62,
        'gain': 2.3,
        'smooth_rate': 0.82, # Increased viscosity for a 'sinewy' liquid feel
        'min_level': 0.0,
        'phase_speed': 1.6,
        'base_wave_count': 1.6,
        'resolution_fft': 2048,
        'sensitivity': 1.21,
        'line_weight': 3.0,
        'glow_intensity': 3.0,
        'primary_color': 240.0,
        'secondary_color': 0.0,
        'accent_color': 0.0,
    }

    ui_elements = [
        # Sliders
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
            'type': 'slider', 'internal_key': 'line_weight', 'label': 'Line Weight',
            'min': 0.1, 'max': 4.0, 'default': 3.0,
            'help_text': 'Adjust the thickness of the energetic core lines.'
        },
        {
            'type': 'slider', 'internal_key': 'glow_intensity', 'label': 'Glow Intensity',
            'min': 0.0, 'max': 5.0, 'default': 3.0,
            'help_text': 'Adjust the brightness and spread of the energy aura glow.'
        },
        {
            'type': 'slider', 'internal_key': 'primary_color', 'label': 'Bass Color',
            'min': 0, 'max': 360, 'default': 240, 'is_int': True, 'color_mode': 'hue',
            'help_text': 'Pick the primary color from white through grey into the hue spectrum.'
        },
        {
            'type': 'slider', 'internal_key': 'secondary_color', 'label': 'Treble Color',
            'min': 0, 'max': 360, 'default': 0, 'is_int': True, 'color_mode': 'hue',
            'help_text': 'Pick the secondary color from white through grey into the hue spectrum.'
        },
        {
            'type': 'slider', 'internal_key': 'accent_color', 'label': 'Beat Color',
            'min': 0, 'max': 360, 'default': 0, 'is_int': True, 'color_mode': 'hue',
            'help_text': 'Pick the accent color from white through grey into the hue spectrum.'
        },
        # Checkboxes (Wave Machine doesn't have one currently, but adding for future proofing)
    ]

    def __init__(self, settings=None):
        super().__init__(settings)
        # State variables for height smoothing
        self.current_low_amp = 0.0
        self.current_high_amp = 0.0
        self.current_purple_amp = 0.0

    def _blue_tonal_color(self, progress):
        return self.settings.get('primary_color', (30, 140, 255))

    def _red_tonal_color(self, progress):
        return self.settings.get('secondary_color', (240, 40, 40))

    def _purple_tonal_color(self, progress):
        return self.settings.get('accent_color', (255, 255, 255))

    def _apply_soft_knee(self, v):
        """Soft-Knee Compression: Linear up to 7.0, then curves smoothly toward 10.0"""
        if v < 7.0: 
            return max(0.0, v)
        return 7.0 + 3.0 * math.tanh((v - 7.0) / 3.0)

    def _soft_limit(self, value, limit):
        """Prevents waveform flattening by tapering excursion as it approaches the limit."""
        threshold = limit * 0.60
        if value <= threshold:
            return value
        return threshold + (limit - threshold) * math.tanh((value - threshold) / (limit - threshold))

    def render(self, surface, audio_state, bounds):
        width, height = bounds.width, bounds.height
        if width <= 0 or height <= 0:
            return

        center_y = height // 2
        time_sec = pygame.time.get_ticks() / 1000.0 * self.settings.get('speed', 1.0)

        fft_values = np.array(audio_state.fft_values, dtype=np.float32) if getattr(audio_state, 'fft_values', None) is not None else np.zeros(1, dtype=np.float32)
        if fft_values.size == 0:
            fft_values = np.zeros(1, dtype=np.float32)

        # Use a fixed reference scale (2500.0) instead of the per-frame peak.
        # This prevents the visualizer from 'exploding' in silence and 'constricting'
        # during loud volume spikes.
        normalized_fft = fft_values / 2500.0
        total_bins = normalized_fft.size
        nyquist = audio_state.sample_rate / 2.0
        low_end = max(2, int(total_bins * 250.0 / nyquist))
        high_start = max(low_end + 1, int(total_bins * 2000.0 / nyquist))

        sensitivity = self.settings.get('sensitivity', 1.0)
        line_weight = self.settings.get('line_weight', 3.0)
        glow_intensity = self.settings.get('glow_intensity', 3.0)

        # Apply a noise gate by subtracting a small floor. This ensures the lines go flat during ambient silence.
        low_bins = normalized_fft[1:low_end] if low_end > 1 else np.array([0.0])
        # Use Peak (max) detection instead of average (mean) to catch the 'thump' of bass more accurately
        low_energy = max(0.0, float(np.max(low_bins)) * sensitivity - 0.005)
        high_bins = normalized_fft[high_start:] if high_start < total_bins else np.array([0.0])
        high_energy = max(0.0, max(float(np.max(high_bins)), float(np.mean(high_bins))) * sensitivity - 0.008)
        
        volume = max(0.0, float(getattr(audio_state, 'master_volume', 0.0)) - 40.0)
        # volume_norm represents the global energy pulse
        volume_norm = np.clip((volume / 850.0) * sensitivity, 0.0, 4.0)

        waveform = np.array(audio_state.waveform, dtype=np.float32) if getattr(audio_state, 'waveform', None) is not None else np.zeros(1, dtype=np.float32)
        if waveform.size == 0:
            waveform = np.zeros(1, dtype=np.float32)
        abs_wave = np.abs(waveform)
        
        # Normalize peak detection to make the accent line as reactive as the FFT lines
        wave_peak = np.max(abs_wave) # Raw peak from waveform
        amplitude_energy = wave_peak * sensitivity * 22.0 # Removed clip to allow full dynamic range
        # Combine instant peak with global energy pulse for a "living" response
        
        # Raw energy calculation before compression
        # Calibration: Overall gain increased by 15% across all bands
        raw_low = low_energy * 1.0730 + volume_norm * 0.0274
        raw_high = high_energy * 13.9996 + volume_norm * 0.0722 # Treble increased 15% for better visibility
        raw_purple = amplitude_energy * 0.1455 + volume_norm * 0.7274

        target_low = self._apply_soft_knee(raw_low)
        target_high = self._apply_soft_knee(raw_high)
        target_purple = self._apply_soft_knee(raw_purple)

        # Apply smoothing logic to heights (simulating physical decay)
        # Using a more aggressive smoothing filter to prevent 'double-image' ghosting
        smooth_val = self.settings.get('smooth_rate', 0.82)
        # Clamp alpha to ensure the movement remains sinewy and liquid
        alpha = max(0.02, 1.0 - smooth_val) 
        
        self.current_low_amp += (target_low - self.current_low_amp) * alpha
        self.current_high_amp += (target_high - self.current_high_amp) * alpha
        self.current_purple_amp += (target_purple - self.current_purple_amp) * alpha

        surface.fill(self.settings['background'])

        amplitude_pixels = height * self.settings.get('amplitude', 0.62) * 0.39
        
        # Hard Constraints: Limit waveforms to 35% excursion from center (leaving 15% margins)
        max_v_range = height * 0.35
        low_offset = self._soft_limit(self.current_low_amp * amplitude_pixels * 0.133, max_v_range)
        high_offset = self._soft_limit(self.current_high_amp * amplitude_pixels * 0.285, max_v_range)
        # Beat line uses 85% of range for wave, 15% reserved for jitter
        purple_offset = self._soft_limit(self.current_purple_amp * amplitude_pixels * 0.45, max_v_range * 0.85)
        jitter_limit = max_v_range * 0.15

        wave_count = self.settings.get('base_wave_count', 1.6)
        # Dynamically modulate the wave frequency to change the actual 'form' during bass hits
        low_freq_mod = self.current_low_amp * 0.05
        high_wave_count = wave_count * 2.8
        purple_wave_count = max(1.0, wave_count * 5.25)
        phase = time_sec * self.settings.get('phase_speed', 1.6)

        # Optimization: Pull color lookups out of the horizontal pixel loop
        primary_c = self._blue_tonal_color(0)
        secondary_c = self._red_tonal_color(0)
        accent_c = self._purple_tonal_color(0)

        # --- VECTORIZED RENDERING ENGINE ---
        # Replaces the per-pixel Python loop with optimized NumPy array math.
        # This provides a massive performance boost on high-resolution displays.
        step = 2 if width > 2000 else 1 
        x_vals = np.arange(0, width, step, dtype=np.int32)
        progress = x_vals / max(width - 1, 1)
        
        # Vectorized wave synthesis
        low_waves = np.sin(progress * math.tau * (wave_count + low_freq_mod) + phase)
        high_waves = np.sin(progress * math.tau * high_wave_count - phase * 1.8)
        purple_waves = np.sin(progress * math.tau * purple_wave_count + phase * 1.215)
        
        # Vectorized jitter and sampling
        wf_indices = (progress * (waveform.size - 1)).astype(np.int32)
        raw_samples = waveform[wf_indices]
        raw_jitters = np.where(np.abs(raw_samples) > 0.002, raw_samples * (sensitivity * 32.0), 0.0)
        
        # Vectorized soft-limit logic for jitter
        abs_j = np.abs(raw_jitters)
        j_t = jitter_limit * 0.60
        j_mask = abs_j > j_t
        jitters = np.where(j_mask, 
                           np.sign(raw_jitters) * (j_t + (jitter_limit - j_t) * np.tanh((abs_j - j_t) / (jitter_limit - j_t))),
                           raw_jitters)

        # Map to Screen Space and stack into (N, 2) point arrays for Pygame
        low_points = np.column_stack((x_vals, (center_y + low_waves * low_offset).astype(np.int32)))
        high_points = np.column_stack((x_vals, (center_y + high_waves * high_offset).astype(np.int32)))
        purple_points = np.column_stack((x_vals, (center_y + purple_waves * purple_offset + jitters).astype(np.int32)))

        # --- DYNAMIC ENERGY GLOW PIPELINE ---
        # Line thickness scales linearly with smoothed amplitude energy (0.0 - 10.0)
        base_w = self.settings.get('line_width', 6)
        
        # Calculate dynamic core widths based on energy state and Thickness slider (size_scale)
        # Bass thickness set to -20% of standard (0.8x of 0.2176 and 0.9792)
        l_w = max(1, int((base_w * 0.1741 + self.current_low_amp * 0.7834) * line_weight))
        h_w = max(1, int((base_w * 0.2176 + self.current_high_amp * 0.9792) * line_weight))
        p_w = max(1, int((base_w * 0.2176 + self.current_purple_amp * 0.9792) * line_weight))

        # High-performance two-pass rendering for 2560px resolution
        if len(low_points) > 1:
            # Wave configurations: (Points, Base Color, Width, Current Energy)
            waves = [
                (low_points, primary_c, l_w, self.current_low_amp),
                (high_points, secondary_c, h_w, self.current_high_amp),
                (purple_points, accent_c, p_w, self.current_purple_amp)
            ]
            for pts, color, width, energy in waves:
                # Pass 1: Draw outer 'Glow' aura. 
                # If energy is in the Soft-Knee zone (> 7.0), add a subtle brightness flicker.
                flicker = 1.0 + random.uniform(-0.15, 0.15) if energy > 7.0 else 1.0
                glow_c = (
                    int(min(255, (color[0]//3) * flicker)),
                    int(min(255, (color[1]//3) * flicker)),
                    int(min(255, (color[2]//3) * flicker))
                )
                pygame.draw.lines(surface, glow_c, False, pts, width + int(6.8 * glow_intensity))
                
                # Pass 2: Draw bright energetic core
                pygame.draw.lines(surface, color, False, pts, width)
