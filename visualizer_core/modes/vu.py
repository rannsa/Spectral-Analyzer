import pygame
import numpy as np
import math
import random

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

class VUMeterMode(VisualizationMode):
    name = 'VU Meters'
    default_settings = {
        'primary_color': 140.0,
        'secondary_color': 280.0,
        'accent_color': 0.0,
        'background': (12, 12, 12),
        'sensitivity': 1.21,
        'speed': 1.0,
        'thickness': 3.0,
        'resolution_fft': 2048,
        'needle_smooth_rate': 0.18, # Controls how quickly the needle responds (increased 20% for snappiness)
        'agc_decay_rate': 0.9976,    # Probability-based decay for AGC tracking
        'peak_hold_ms': 1300,        # Duration in ms before ghost needle starts dropping
        'peak_decay_rate': 0.988,    # Decay multiplier for ghost needle
        'high_energy_mode': False, # New setting for aura flickering
        'aura_reactivity': 1.0,
        'aura_bloom': 1.0,
        'audio_source': 'mic',      # Tracks if we are using Mic or Line for logic switching
    }
    
    ui_elements = [
        # Sliders
        {
            'type': 'slider', 'internal_key': 'aura_reactivity', 'label': 'Aura Reactivity',
            'min': 0.0, 'max': 2.0, 'default': 1.0,
            'help_text': 'Adjust how intensely the needle hub aura pulses with audio energy.'
        },
        {
            'type': 'slider', 'internal_key': 'speed', 'label': 'Speed',
            'min': 0.5, 'max': 5.0, 'default': 1.0,
            'help_text': 'Control animation speed and update pacing.'
        },
        {
            'type': 'slider', 'internal_key': 'aura_bloom', 'label': 'Aura Bloom',
            'min': 0.1, 'max': 3.0, 'default': 1.0,
            'help_text': 'Adjust the size and energetic dispersion of the needle pivot glow.'
        },
        {
            'type': 'slider', 'internal_key': 'primary_color', 'label': 'Left Color',
            'min': 0, 'max': 360, 'default': 140, 'is_int': True, 'color_mode': 'hue',
            'help_text': 'Pick the primary color from white through grey into the hue spectrum.'
        },
        {
            'type': 'slider', 'internal_key': 'secondary_color', 'label': 'Right Color',
            'min': 0, 'max': 360, 'default': 280, 'is_int': True, 'color_mode': 'hue',
            'help_text': 'Pick the secondary color from white through grey into the hue spectrum.'
        },
        {
            'type': 'slider', 'internal_key': 'accent_color', 'label': 'Peak Color',
            'min': 0, 'max': 360, 'default': 0, 'is_int': True, 'color_mode': 'hue',
            'help_text': 'Pick the accent color from white through grey into the hue spectrum.'
        },
        # Checkboxes
        {
            'type': 'checkbox', 'internal_key': 'high_energy_mode', 'label': 'High-Energy Mode',
            'default': False,
            'help_text': 'Enable flickering aura during loud audio transients.'
        }
    ]
    
    def __init__(self, settings=None):
        super().__init__(settings)
        # Dynamic cache for energetic hub auras
        self._aura_cache = {}
        self.current_l_needle_value = 0.0
        self.current_r_needle_value = 0.0
        # Dynamic Peak Tracking for AGC (Initial floor of 500.0)
        self.peak_l = 500.0
        self.peak_r = 500.0
        # Peak History (Ghost Needle) tracking states
        self.peak_history_l = 0.0
        self.peak_history_r = 0.0
        self.peak_timer_l = 0
        self.peak_timer_r = 0
        # Timestamps for update flicker effect
        self.last_peak_update_l = 0
        self.last_peak_update_r = 0
        # Performance caches
        self._chassis_cache = None
        self._meter_static_cache = {} 

    def _to_log_norm(self, lin_val):
        """Converts linear audio amplitude to a normalized arc position based on a custom even distribution."""
        if lin_val <= 0.01: # Floor at -40dB to prevent log(0)
            return 0.0
        # Calculate dB: 20 * log10(amplitude)
        db_val = 20 * math.log10(lin_val)

        # Remodulated Even Distribution Scale Calibration
        # Distributes the standard numbering scheme evenly across the arc
        db_points =   [-20, -10, -7,  -5,  -3,  -2,  -1,  0,   1,   2,   3]
        norm_points = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
        
        return float(np.interp(db_val, db_points, norm_points))

    def _generate_chassis(self, width, height, left_rect, right_rect):
        """Pre-renders the carbon fiber chassis background once."""
        surf = pygame.Surface((width, height))
        
        # 1. Procedural Carbon Fiber weave pattern
        tile_size = 12
        for y in range(0, height, tile_size):
            for x in range(0, width, tile_size):
                if (x // tile_size + y // tile_size) % 2 == 0:
                    base_c = (14, 15, 18)
                else:
                    base_c = (22, 24, 28)
                pygame.draw.rect(surf, base_c, (x, y, tile_size, tile_size))
                # Diagonal micro-highlight for the weave effect
                pygame.draw.line(surf, (base_c[0]+4, base_c[1]+4, base_c[2]+4), (x, y + tile_size - 1), (x + tile_size - 1, y), 1)

        # 2. Apply a global shading gradient for depth
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        for y in range(height):
            alpha = int(abs(y - height//2) / (height//2) * 110) # Darker edges
            pygame.draw.line(overlay, (0, 0, 0, alpha), (0, y), (width, y))
        surf.blit(overlay, (0, 0))
        
        # 3. Recessed shadows for VU cavities (Deeping the black for contrast)
        pygame.draw.rect(surf, (4, 5, 7), left_rect.inflate(12, 12), border_radius=20)
        pygame.draw.rect(surf, (4, 5, 7), right_rect.inflate(12, 12), border_radius=20)
        
        return surf.convert()

    def _get_aura_surface(self, radius, base_color):
        """Generates and caches a dynamic energetic aura surface for a specific color."""
        bloom = self.settings.get('aura_bloom', 1.0)
        cache_key = (radius, tuple(base_color), bloom)
        if cache_key in self._aura_cache:
            return self._aura_cache[cache_key]
        
        # Limit cache size to prevent memory leaks during slider dragging
        if len(self._aura_cache) > 100: self._aura_cache.clear()

        aura_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        white_hot = (255, 255, 255)
        center = (radius, radius)
        
        # Bloom affects both dispersion (exponent) and core intensity (peak alpha)
        exp = 0.842 / bloom
        # Luminous Bloom: Scale peak alpha from ~40% at min bloom up to 100% at default/max
        peak_alpha = int(min(255, 255 * (0.4 + bloom * 0.6)))
        
        for r in range(radius, 0, -2):
            alpha = int(peak_alpha * (1 - (r / radius)**exp))
            if alpha > 0:
                color_blend_factor = (1 - (r / radius))**45.0
                curr_color = (
                    int(base_color[0] * (1 - color_blend_factor) + white_hot[0] * color_blend_factor),
                    int(base_color[1] * (1 - color_blend_factor) + white_hot[1] * color_blend_factor),
                    int(base_color[2] * (1 - color_blend_factor) + white_hot[2] * color_blend_factor)
                )
                pygame.draw.circle(aura_surf, (*curr_color, alpha), center, r)
        
        self._aura_cache[cache_key] = aura_surf.convert_alpha()
        return aura_surf

    def _generate_static_meter(self, width, height, label_text):
        """Pre-renders static dial face elements (ticks, arcs, branding, reflection)."""
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0)) 
        rect = pygame.Rect(0, 0, width, height)
        
        # 1. Outer Case and Frame (Fully Opaque)
        pygame.draw.rect(surf, (15, 16, 18, 255), rect, border_radius=15)
        
        # 2. Dark Dial Face background (Matching the sample image)
        face_inner = rect.inflate(-6, -6)
        pygame.draw.rect(surf, (20, 21, 23, 255), face_inner, border_radius=12)

        # Brushed Aluminum Texture for lower half
        split_h = int(face_inner.height * 0.55)
        for y in range(face_inner.top + split_h, face_inner.bottom):
            # Subtle horizontal lines with varying brightness for machined look
            v = random.randint(22, 28)
            pygame.draw.line(surf, (v, v, v + 2), (face_inner.left + 5, y), (face_inner.right - 5, y))

        pivot = (width // 2, height)
        radius_x = int(height * 0.70)
        radius_y = int(height * 0.60)
        y_shift = int(height * 0.15)
        start_angle, end_angle = 195, 345
        # Main dB Arc (Lower)
        arc_rect_db = (pivot[0]-radius_x-3, pivot[1]-y_shift-radius_y-3, radius_x*2+6, radius_y*2+6)
        pygame.draw.arc(surf, (220, 225, 235, 255), arc_rect_db, math.radians(15), math.radians(165), 8)
        # Red zone arc (0dB to +3dB) recalibrated for 150-degree span
        pygame.draw.arc(surf, (220, 40, 50, 255), arc_rect_db, math.radians(15), math.radians(60), 14)

        # 4. Calibration Ticks and Numbers
        # --- Main Scale: dB ---
        # Numbers and ticks are now evenly spaced from 0.0 to 1.0
        ticks_db = [
            (-20, 0.0), (-10, 0.1), (-7, 0.2), 
            (None, 0.25), # Sub-tick between -5 and -7
            (-5, 0.3), 
            (None, 0.35), # Sub-tick between -3 and -5
            (-3, 0.4), (-2, 0.5), (-1, 0.6), 
            (None, 0.65), # Sub-tick between 0 and -1
            (0, 0.7), (1, 0.8), (2, 0.9), (3, 1.0)
        ]
        tick_font = pygame.font.SysFont("Arial", int(34), bold=True)
        for val_db, pos_norm in ticks_db:
            t_rad = math.radians(start_angle + (pos_norm * (end_angle - start_angle)))
            is_sub = val_db is None
            is_danger = not is_sub and val_db >= 0
            t_color = (225, 230, 240, 255)
            
            # Tick Height and Thickness Calibration
            if is_sub:
                if pos_norm in [0.25, 0.35, 0.65]: # Specific sub-ticks requested
                    h, t_width = 16, 6
                else:
                    h, t_width = 7, 4
            else:
                # Uniformly 3px below the number (Text center at 58, 1/2 height ~17)
                h = 14 if val_db == -20 else (36 if val_db in [-10, 3] else 38)
                t_width = 8 if val_db in [-20, -10, -5, 0, 3] else 6

            p1 = (pivot[0] + math.cos(t_rad) * radius_x, pivot[1] - y_shift + math.sin(t_rad) * radius_y)
            p2 = (pivot[0] + math.cos(t_rad) * (radius_x + h), pivot[1] - y_shift + math.sin(t_rad) * (radius_y + h))
            pygame.draw.line(surf, t_color, p1, p2, t_width)
            
            # White dots under the arc beneath markings (Skip for the red/danger section)
            if not is_danger:
                dp = (pivot[0] + math.cos(t_rad) * (radius_x - 16), pivot[1] - y_shift + math.sin(t_rad) * (radius_y - 16))
                pygame.draw.circle(surf, (255, 255, 255, 255), (int(dp[0]), int(dp[1])), 3)

            # Numbers sit ABOVE the ticks (Skipped for sub-ticks)
            if not is_sub:
                pref = "-" if val_db < 0 else ("+" if val_db > 0 else "")
                txt = tick_font.render(f"{pref}{abs(val_db)}", True, t_color)
                surf.blit(txt, (pivot[0] + int(math.cos(t_rad)*(radius_x+58)) - txt.get_width() // 2, pivot[1] - y_shift + int(math.sin(t_rad)*(radius_y+58)) - txt.get_height() // 2))

        # --- Secondary Scale: dots/percentage BELOW the arc ---
        # Recalibrated positions based on the new even distribution
        ticks_p = [(20, 0.0), (50, 0.3), (100, 0.7)]
        p_font = pygame.font.SysFont("Arial", 22, bold=True)
        for val_p, pos_norm in ticks_p:
            t_rad = math.radians(start_angle + (pos_norm * (end_angle - start_angle)))
            # Dots as placemarkers below arc
            dp = (pivot[0] + math.cos(t_rad) * (radius_x - 16), pivot[1] - y_shift + math.sin(t_rad) * (radius_y - 16))
            pygame.draw.circle(surf, (120, 130, 145, 255), (int(dp[0]), int(dp[1])), 3)
            # Percentage Labels
            txt = p_font.render(f"{val_p}%", True, (135, 140, 160, 255))
            surf.blit(txt, (pivot[0] + int(math.cos(t_rad)*(radius_x-39)) - txt.get_width() // 2, pivot[1] - y_shift + int(math.sin(t_rad)*(radius_y-39)) - txt.get_height() // 2))

        # 5. Typography and Branding
        l_font = pygame.font.SysFont("Arial", int(44), bold=True)
        l_surf = l_font.render(label_text, True, (210, 215, 225, 255))
        surf.blit(l_surf, (face_inner.left + 45, face_inner.bottom - 35 - l_surf.get_height()))
        
        # Dual Corner VU Logos (White Left, Red Right)
        vu_font = pygame.font.SysFont("Arial", 44, bold=True)
        surf.blit(vu_font.render("VU", True, (230, 235, 245, 220)), (face_inner.left + 45, face_inner.top + 35))
        surf.blit(vu_font.render("VU", True, (200, 35, 45, 220)), (face_inner.right - 85, face_inner.top + 35))

        # Mechanical Stop Pegs
        for p_ang in [start_angle - 3, end_angle + 3]:
            p_rad = math.radians(p_ang)
            px, py = pivot[0] + math.cos(p_rad) * (radius_x-4), pivot[1] - y_shift + math.sin(p_rad) * (radius_y-4)
            pygame.draw.circle(surf, (15, 15, 20, 255), (int(px), int(py)), 4)
            pygame.draw.circle(surf, (90, 92, 100, 255), (int(px), int(py)), 4, 1)

        # 7. Overlays (Backlighting and Glass)
        shadow_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        split_h = int(face_inner.height * 0.55)
        for i in range(split_h):
            alpha = int(70 * (1 - i/split_h))
            pygame.draw.line(shadow_surf, (0, 0, 0, alpha), (face_inner.left, face_inner.top + i), (face_inner.right, face_inner.top + i))
            
        # Physical Ledge: Sharp shadow line and micro-highlight at the transition point
        ledge_y = face_inner.top + split_h
        pygame.draw.line(shadow_surf, (0, 0, 0, 180), (face_inner.left + 6, ledge_y), (face_inner.right - 6, ledge_y), 2)
        pygame.draw.line(shadow_surf, (255, 255, 255, 30), (face_inner.left + 6, ledge_y + 2), (face_inner.right - 6, ledge_y + 2), 1)

        surf.blit(shadow_surf, (0, 0))

        glass_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.ellipse(glass_surf, (255, 255, 255, 12), (-width * 0.1, -height * 0.1, width * 1.2, height * 0.65))
        pygame.draw.circle(glass_surf, (255, 255, 255, 15), (int(width * 0.1), int(height * 0.1)), int(width * 0.05))
        surf.blit(glass_surf, (0, 0))
        
        # 8. Bezel and Hardware
        pygame.draw.rect(surf, (60, 62, 70, 255), rect, width=4, border_radius=15)
        
        # Hardware Mounting Screws
        sc = (90, 95, 105)
        for dx, dy in [(15, 15), (width-15, 15), (15, height-15), (width-15, height-15)]:
            pygame.draw.circle(surf, (20, 20, 25, 255), (dx, dy), 5)
            pygame.draw.circle(surf, (sc[0], sc[1], sc[2], 255), (dx, dy), 4)
            pygame.draw.line(surf, (40, 42, 45, 255), (dx-2, dy), (dx+2, dy), 2)

        return surf.convert_alpha()

    def _draw_analog_meter(self, surface, rect, value, label_text, color, peak_color, peak_history=0.0, last_update_time=0):
        """Renders a vintage analog VU meter with a swinging needle."""
        # Blit static dial face from cache
        cache_key = (rect.size, label_text)
        if cache_key not in self._meter_static_cache:
            self._meter_static_cache[cache_key] = self._generate_static_meter(rect.width, rect.height, label_text)
        surface.blit(self._meter_static_cache[cache_key], rect.topleft)

        pivot = (rect.centerx, rect.bottom)
        radius_x = int(rect.height * 0.70)
        radius_y = int(rect.height * 0.60)
        y_shift = int(rect.height * 0.15)
        start_angle, end_angle = 195, 345

        # --- DYNAMIC AURA RENDERING (Audio Reactive) ---
        # Aura expands and contracts based on real-time channel volume (value)
        face_inner = rect.inflate(-6, -6)
        surface.set_clip(face_inner)
        
        high_energy_mode = self.settings.get('high_energy_mode', False)
        bloom = self.settings.get('aura_bloom', 1.0)
        reactivity = self.settings.get('aura_reactivity', 1.0)
        
        # Increased base size by another 10%: 0.776 * 1.10 = 0.854
        base_aura_radius = int(radius_y * 0.854 * bloom)
        dynamic_radius = int(base_aura_radius * (1.0 + value * 0.385 * reactivity))

        # Apply flickering effect if high-energy mode is active and audio is loud
        flicker_alpha = 255
        if high_energy_mode and value > (0.7 * reactivity): # Flicker when loud
            # Randomly reduce alpha to create a flickering effect
            if random.random() < 0.4: # 40% chance to flicker
                flicker_alpha = int(255 * random.uniform(0.3, 0.8)) # Reduce brightness

        # Quantize to 4px steps to balance animation smoothness with cache efficiency
        q_radius = max(4, (dynamic_radius // 4) * 4)

        # Create a temporary surface to apply dynamic alpha without affecting cache
        temp_aura_surf = pygame.Surface((q_radius * 2, q_radius * 2), pygame.SRCALPHA)
        
        aura_img = self._get_aura_surface(q_radius, color)
        temp_aura_surf.blit(aura_img, (0, 0))
        temp_aura_surf.set_alpha(flicker_alpha)
        surface.blit(temp_aura_surf, (pivot[0] - q_radius, pivot[1] - q_radius))

        # Dynamic Concentric Rings (Tandem bounce with audio amplitude)
        # Using the same expansion logic as the aura for perfect synchronization
        expansion = 1.0 + value * 0.385 * reactivity
        pygame.draw.circle(surface, (255, 255, 255, 180), pivot, int(radius_y * 0.45 * expansion), 2)
        pygame.draw.circle(surface, (255, 255, 255, 180), pivot, int(radius_y * 0.30 * expansion), 2)

        surface.set_clip(None)

        angle = start_angle + (value * (end_angle - start_angle))
        rad = math.radians(angle)

        peak_active = peak_history >= 0.7 # Recalibrated trigger for even scale
        p_led_pos = (rect.right - 55, rect.bottom - 55)
        led_radius = 15
        
        # Force Red diode aesthetic if setting is white/grey
        actual_led_color = peak_color if (peak_color[0] > peak_color[1] + 40) else (255, 35, 35)
        
        # LED Socket/Base (Recessed look)
        pygame.draw.circle(surface, (10, 10, 12), p_led_pos, led_radius + 3)
        pygame.draw.circle(surface, (65, 68, 75), p_led_pos, led_radius + 3, 1)

        if peak_active: 
            # LED Glow/Bloom (Soft light scatter)
            for r in range(42, 0, -5):
                alpha = int(75 * (1 - (r/42)**1.6))
                glow = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
                pygame.draw.circle(glow, (*actual_led_color, alpha), (r, r), r)
                surface.blit(glow, (p_led_pos[0]-r, p_led_pos[1]-r))
            
            # The Lit Diode Body
            pygame.draw.circle(surface, actual_led_color, p_led_pos, led_radius)
            # Bright "incandescent" core
            core_c = tuple(min(255, int(c + 150)) for c in actual_led_color)
            pygame.draw.circle(surface, core_c, (p_led_pos[0]-1, p_led_pos[1]-1), led_radius // 2)
            # Top specular catchlight
            pygame.draw.circle(surface, (255, 255, 255), (p_led_pos[0]-2, p_led_pos[1]-2), 2)
        else:
            # The Unlit Diode (Dark, translucent plastic look)
            dark_tone = tuple(max(10, int(c // 6)) for c in actual_led_color)
            pygame.draw.circle(surface, dark_tone, p_led_pos, led_radius)
            # Specular catchlight (reflection on unlit plastic dome)
            pygame.draw.circle(surface, (100, 105, 115), (p_led_pos[0]-2, p_led_pos[1]-2), 2)
        
        p_font = pygame.font.SysFont("Arial", 43, bold=True)
        p_txt = p_font.render("Peak", True, (190, 195, 210))
        surface.blit(p_txt, (p_led_pos[0] - p_txt.get_width() - 40, p_led_pos[1] - p_txt.get_height() // 2))

        # 6. Peak History (Ghost Needle)
        if peak_history > 0.01:
            gh_angle = start_angle + (peak_history * (end_angle - start_angle))
            gh_rad = math.radians(gh_angle)
            gh_tip = (pivot[0] + math.cos(gh_rad) * (radius_x + 24), pivot[1] - y_shift + math.sin(gh_rad) * (radius_y + 24))
            # Brighter, high-contrast ghost needle (Silver/White tone)
            ghost_color = (190, 195, 205)
            
            # Apply rapid flicker if recently updated (peak "hit" effect)
            now = pygame.time.get_ticks()
            if now - last_update_time < 200: # 200ms flicker window
                flicker = random.uniform(1.5, 2.8) if (now // 25) % 2 == 0 else 0.7
                ghost_color = tuple(min(255, int(c * flicker)) for c in ghost_color)

            pygame.draw.line(surface, ghost_color, pivot, gh_tip, 6)

        # 7. Needle and Pivot Glow
        # Combined with dynamic aura above for improved visual layering
        for r in range(35, 0, -5):
            alpha = int(100 * (1 - r/35))
            pygame.draw.circle(surface, (*color, alpha), pivot, r)
        
        tip = (pivot[0] + math.cos(rad) * (radius_x + 24), pivot[1] - y_shift + math.sin(rad) * (radius_y + 24)) # No change to needle length
        pygame.draw.line(surface, (240, 245, 255), pivot, tip, 10) # White needle for high contrast
        pygame.draw.circle(surface, (255, 255, 255), pivot, 32)

    def render(self, surface, audio_state, bounds):
        width, height = bounds.width, bounds.height

        # Meter dimensions
        m_w, m_h = int(width * 0.40), int(height * 0.72)
        gap = (width - (m_w * 2)) // 3
        v_off = (height - m_h) // 2
        
        left_rect = pygame.Rect(gap, v_off, m_w, m_h)
        right_rect = pygame.Rect(width - gap - m_w, v_off, m_w, m_h)

        # Pre-rendered chassis cache (Chassis, wood, shadows)
        if self._chassis_cache is None or self._chassis_cache.get_size() != (width, height):
            self._chassis_cache = self._generate_chassis(width, height, left_rect, right_rect)
            self._meter_static_cache.clear()
        surface.blit(self._chassis_cache, (0, 0))

        l_norm, r_norm = 0.0, 0.0
        agc_decay = self.settings.get('agc_decay_rate', 0.9976)
        sensitivity = self.settings.get('sensitivity', 1.21)
        
        # Normalize the source string to lowercase to ensure robust comparison
        source = str(self.settings.get('audio_source', 'mic')).lower()

        # 1. Use True Stereo Peaks if Line In is active
        if source == 'line' and hasattr(audio_state, 'stereo_peaks') and audio_state.stereo_peaks:
            raw_l, raw_r = audio_state.stereo_peaks
            self.peak_l = max(self.peak_l * agc_decay, raw_l, 100.0)
            self.peak_r = max(self.peak_r * agc_decay, raw_r, 100.0)
            
            l_norm = self._to_log_norm((raw_l / self.peak_l) * sensitivity)
            r_norm = self._to_log_norm((raw_r / self.peak_r) * sensitivity)

        # 2. Fallback to Pseudo-Stereo (Frequency Split) for Mic/Mono inputs
        elif hasattr(audio_state, 'fft_values') and audio_state.fft_values is not None:
            fft = np.array(audio_state.fft_values)
            mid = len(fft) // 2
            
            raw_l = np.mean(fft[:mid])
            raw_r = np.mean(fft[mid:])
            
            self.peak_l = max(self.peak_l * agc_decay, raw_l, 100.0)
            self.peak_r = max(self.peak_r * agc_decay, raw_r, 100.0)
            
            l_norm = self._to_log_norm((raw_l / self.peak_l) * sensitivity)
            r_norm = self._to_log_norm((raw_r / self.peak_r) * sensitivity)
        else:
            raw_vol = audio_state.master_volume
            self.peak_l = self.peak_r = max(self.peak_l * agc_decay, raw_vol, 100.0)
            l_norm = r_norm = self._to_log_norm((raw_vol / self.peak_l) * sensitivity)

        # Apply smoothing for needle momentum
        smooth_rate = self.settings.get('needle_smooth_rate', 0.18)
        self.current_l_needle_value += (l_norm - self.current_l_needle_value) * smooth_rate
        self.current_r_needle_value += (r_norm - self.current_r_needle_value) * smooth_rate

        # Peak History (Ghost Needle) Ballistics
        now = pygame.time.get_ticks()
        p_hold = self.settings.get('peak_hold_ms', 1300)
        p_decay = self.settings.get('peak_decay_rate', 0.988)

        # Track smoothed needle peak so the ghost needle stays visually attached to the white needle
        if self.current_l_needle_value > self.peak_history_l:
            self.peak_history_l = self.current_l_needle_value
            self.peak_timer_l = now + p_hold
            self.last_peak_update_l = now
        elif now > self.peak_timer_l:
            self.peak_history_l = max(self.current_l_needle_value, self.peak_history_l * p_decay)
            
        # Right Peak Ballistics synchronized to visible needle
        if self.current_r_needle_value > self.peak_history_r:
            self.peak_history_r = self.current_r_needle_value
            self.peak_timer_r = now + p_hold
            self.last_peak_update_r = now
        elif now > self.peak_timer_r:
            self.peak_history_r = max(self.current_r_needle_value, self.peak_history_r * p_decay)

        # Colors from settings
        l_color = self.settings.get('primary_color', (130, 240, 200))
        r_color = self.settings.get('secondary_color', (200, 130, 240))
        p_color = self.settings.get('accent_color', (255, 60, 60))

        # Dynamic Labels based on source
        l_label = "Left" if source == 'line' else "Bass"
        r_label = "Right" if source == 'line' else "Treble"

        # Draw Meters
        self._draw_analog_meter(surface, left_rect, self.current_l_needle_value, l_label, l_color, p_color, self.peak_history_l, self.last_peak_update_l)
        self._draw_analog_meter(surface, right_rect, self.current_r_needle_value, r_label, r_color, p_color, self.peak_history_r, self.last_peak_update_r)

        # Render Center dB Offset Label
        # Calculate the mathematical difference between room volume and meter calibration
        sensitivity = self.settings.get('sensitivity', 1.21)
        avg_peak = (self.peak_l + self.peak_r) / 2.0
        db_offset = 20 * math.log10(sensitivity / max(1.0, avg_peak))
        
        off_font = pygame.font.SysFont("Arial", 32, bold=True)
        title_surf = off_font.render("db Offset", True, (255, 255, 255))
        val_surf = off_font.render(f"{db_offset:+.1f} dB", True, (255, 255, 255))
        
        cx, cy = width // 2, height // 2
        line_w = max(title_surf.get_width(), val_surf.get_width()) + 24
        
        surface.blit(title_surf, (cx - title_surf.get_width() // 2, cy - title_surf.get_height() - 4))
        pygame.draw.line(surface, (180, 185, 195), (cx - line_w // 2, cy), (cx + line_w // 2, cy), 4)
        surface.blit(val_surf, (cx - val_surf.get_width() // 2, cy + 4))
