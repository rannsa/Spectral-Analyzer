import pygame
import sys
import numpy as np
import pyaudio
import random
import time
import math
from scipy.fftpack import fft

# 1. Initialize Engine & Canvas Environment
SCREEN_WIDTH, SCREEN_HEIGHT = 2560, 720

# Visual color constants
COOL_WHITE = (235, 245, 255)

# 2. Audio Capture Configuration
CHUNK = 1024               
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100

# 3. Canvas Grid Geometry Setup
NUM_POINTS = 240                 
X_SPACING = SCREEN_WIDTH / (NUM_POINTS - 1)
BASELINE_Y = int(SCREEN_HEIGHT * 0.40)  

AVAILABLE_HEADROOM = float(BASELINE_Y - 40)
ABS_CEILING_LIMIT = AVAILABLE_HEADROOM * 0.75

# ==============================================================================
#                      --- GLOBAL PARAMETRIC TUNING CONTROLS ---
# ==============================================================================
AUDIO_TRIGGER_GATE = 4.5          # Lowered 25% for increased beat detection          

# --- TUNING: LOOSEN COMPRESSION FOR GREATER AMPLITUDE SENSITIVITY ---
BASE_VISUAL_SCALE = 0.60          

# Maximum number of simultaneously active zones allowed on screen
# Increased ~25% from previous hardcap (14 -> 18)
MAX_ACTIVE_ZONES = 18

# Base delays (original calibrated values) — will be adjusted by UI speed slider
BASE_GLOBAL_SCAN_DELAY = 1.0 / 1.20
BASE_INTERNAL_FAST_DELAY = 1.0 / 6.2

# runtime multipliers (updated each frame from UI sliders)
GLOBAL_SCAN_DELAY = BASE_GLOBAL_SCAN_DELAY
INTERNAL_FAST_DELAY = BASE_INTERNAL_FAST_DELAY
SHATTER_MASK_PROBABILITY = 0.036   # increased 20% to add more occasional 'shatter' variety
# ==============================================================================

# HOOKE'S LAW SPRING CONFIGURATIONS (Fluid Elastic Resonance Across Plane)
SPRING_K = 0.082                  
DAMPING = 0.84                   

last_global_scan_time = 0.0
last_frame_volume = 0.0

# 6 listening channels with 67 parallel transients per zone
NUM_CHANNELS = 6
CASCADES_PER_CHANNEL = 67          

track_is_active = [[False] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_start_x = [[0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_end_x = [[0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_start_times = [[0.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_lifespans = [[0.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_height_modifier = [[1.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_audio_target = [[0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_transient_emphasis = [[1.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]

# Viscous abandoned tracker floor decay multiplier
abandonED_DECAY_RATE = 0.965        

# Decoupled stopwatch tickers per single cascade lane slot
track_last_fast_sample_time = [[0.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]

# Persistent historical memory buffer
last_selected_spectral_elements = [0] * 4 

# Structural node tracking arrays
track_last_checkpoints = [[[] for _ in range(CASCADES_PER_CHANNEL)] for _ in range(NUM_CHANNELS)]
track_checkpoint_heights = [[{} for _ in range(CASCADES_PER_CHANNEL)] for _ in range(NUM_CHANNELS)]

# Physics node fields calculated smoothly at 60 FPS
current_heights = [0.0] * NUM_POINTS
velocities = [0.0] * NUM_POINTS

# --- CHROMATIC GRADIENT ENGINE: ASYMMETRIC BIAS SCALING ---
def get_smooth_6_phase_color(y_coordinate):
    pixel_height_above_baseline = float(BASELINE_Y - y_coordinate)
    max_height_reference = 195.0
    
    color_ratio = min(1.0, max(0.0, pixel_height_above_baseline / max_height_reference))
    
    color_nodes = [
        (235, 238, 245),    # Phase 1: Floor Rest = Arctic Silver White
        (130, 40, 240),     # Phase 2: Low-Tier = Deep Neon Violet
        (0, 150, 255),      # Phase 3: Lower-Mid = Royal Cobalt Blue
        (0, 210, 220),      # Phase 4: Upper-Mid = Cyber Cyan
        (255, 160, 10),     # Phase 5: High-Tier = Sunset Amber Orange
        (230, 15, 35)       # Phase 6: Peak Ceiling = Pure Crimson Red
    ]
    
    if color_ratio < 0.35:
        base_index = 0
        blend_weight = color_ratio / 0.35
    elif color_ratio < 0.65:
        base_index = 1
        blend_weight = (color_ratio - 0.35) / 0.30
    elif color_ratio < 0.82:
        base_index = 2
        blend_weight = (color_ratio - 0.65) / 0.17
    elif color_ratio < 0.93:
        base_index = 3
        blend_weight = (color_ratio - 0.82) / 0.11
    else:
        base_index = 4
        blend_weight = (color_ratio - 0.93) / 0.07
        
    blend_weight = min(1.0, max(0.0, blend_weight))
    color_a = color_nodes[base_index]
    color_b = color_nodes[base_index + 1]
    
    r = int((1.0 - blend_weight) * color_a[0] + blend_weight * color_b[0])
    g = int((1.0 - blend_weight) * color_a[1] + blend_weight * color_b[1])
    b = int((1.0 - blend_weight) * color_a[2] + blend_weight * color_b[2])
    
    return (r, g, b)

def clamp_color_value(value):
    if not math.isfinite(value):
        return 0
    return int(max(0, min(255, value)))


def get_amplitude_trace_color(amplitude):
    if not math.isfinite(amplitude):
        amplitude = 0.0
    norm_amp = min(1.0, max(0.0, float(amplitude) / ABS_CEILING_LIMIT))
    if norm_amp < 0.15:
        r = 80 + norm_amp * 100
        g = 200 + norm_amp * 55
        b = 255
    elif norm_amp < 0.35:
        r = 100 + (norm_amp - 0.15) * 200
        g = 220 + (norm_amp - 0.15) * 35
        b = 255 - (norm_amp - 0.15) * 150
    elif norm_amp < 0.55:
        r = 220 + (norm_amp - 0.35) * 35
        g = 230 - (norm_amp - 0.35) * 230
        b = 150 - (norm_amp - 0.35) * 150
    elif norm_amp < 0.75:
        r = 255
        g = 50 + (norm_amp - 0.55) * 155
        b = 20 + (norm_amp - 0.55) * 180
    else:
        r = 255 - (norm_amp - 0.75) * 100
        g = 200 + (norm_amp - 0.75) * 55
        b = 255
    return (clamp_color_value(r), clamp_color_value(g), clamp_color_value(b))


class Slider:
    def __init__(self, rect, min_v, max_v, value, label, font, is_int=False):
        self.rect = pygame.Rect(rect)
        self.min = min_v
        self.max = max_v
        self.value = value
        self.label = label
        self.font = font
        self.handle_radius = 8
        self.dragging = False
        self.is_int = is_int

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # allow clicks on the track or on the handle
            if self.rect.collidepoint(event.pos) or self._handle_rect().collidepoint(event.pos):
                self.dragging = True
                # set value immediately based on click position
                x = max(self.rect.left, min(self.rect.right, event.pos[0]))
                t = float(x - self.rect.left) / float(self.rect.width)
                val = self.min + t * (self.max - self.min)
                self.value = int(val) if self.is_int else val
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            x = max(self.rect.left, min(self.rect.right, event.pos[0]))
            t = float(x - self.rect.left) / float(self.rect.width)
            val = self.min + t * (self.max - self.min)
            self.value = int(val) if self.is_int else val
            return True
        return False

    def _handle_rect(self):
        t = float(self.value - self.min) / float(self.max - self.min)
        x = int(self.rect.left + t * self.rect.width)
        return pygame.Rect(x - self.handle_radius, self.rect.centery - self.handle_radius,
                           self.handle_radius * 2, self.handle_radius * 2)

    def draw(self, surface):
        # track
        pygame.draw.rect(surface, (40, 40, 40), self.rect)
        # fill
        t = float(self.value - self.min) / float(self.max - self.min)
        fill_rect = pygame.Rect(self.rect.left, self.rect.top, int(t * self.rect.width), self.rect.height)
        pygame.draw.rect(surface, (90, 140, 200), fill_rect)
        # handle
        hr = self._handle_rect()
        pygame.draw.ellipse(surface, (220, 245, 255), hr)
        pygame.draw.ellipse(surface, (40, 40, 40), hr, 2)
        # labels
        label_surf = self.font.render(f"{self.label}", True, (220, 220, 220))
        if self.is_int:
            val_text = str(int(self._display_value()))
        else:
            val_text = f"{self._display_value():.2f}"
        val_surf = self.font.render(val_text, True, (220, 220, 220))
        surface.blit(label_surf, (self.rect.left, self.rect.top - 20))
        surface.blit(val_surf, (self.rect.right - val_surf.get_width(), self.rect.top - 20))

    def _display_value(self):
        return self.value

# 4. Main Executive Control Loop
if __name__ == '__main__':
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Acoustic Horizon Indicator")

    # Create UI sliders
    font = pygame.font.SysFont(None, 20)
    slider_y = SCREEN_HEIGHT - 60
    slider_w = 420
    slider_h = 14
    padding = 20

    # Simultaneous wireframes: min 4, max 200, default MAX_ACTIVE_ZONES
    slider_active = Slider((padding, slider_y, slider_w, slider_h), 4, 200, float(MAX_ACTIVE_ZONES), "Active Zones", font, is_int=True)
    # Sensitivity: controls BASE_VISUAL_SCALE (0.2 - 1.5)
    slider_sensitivity = Slider((padding + slider_w + 30, slider_y, slider_w, slider_h), 0.2, 1.5, float(BASE_VISUAL_SCALE), "Sensitivity", font)
    # Speed: 0.5x (slower) to 2.0x (faster)
    slider_speed = Slider((padding + (slider_w + 30) * 2, slider_y, slider_w, slider_h), 0.5, 2.0, 1.0, "Speed", font)

    p = pyaudio.PyAudio()
    try:
        stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)
    except Exception as e:
        print(f"Error opening microphone: {e}")
        sys.exit(1)

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            # forward events to sliders
            slider_active.handle_event(event)
            slider_sensitivity.handle_event(event)
            slider_speed.handle_event(event)

        screen.fill((18, 0, 0))
        current_time = time.time()

        # Update runtime parameters from sliders
        try:
            MAX_ACTIVE_ZONES = int(slider_active.value)
        except Exception:
            MAX_ACTIVE_ZONES = MAX_ACTIVE_ZONES
        BASE_VISUAL_SCALE = slider_sensitivity.value
        speed_factor = slider_speed.value
        GLOBAL_SCAN_DELAY = BASE_GLOBAL_SCAN_DELAY / speed_factor
        INTERNAL_FAST_DELAY = BASE_INTERNAL_FAST_DELAY / speed_factor

        # Core 60 FPS integration frame with physical momentum safety clamp
        for i in range(NUM_POINTS):
            spring_force = -SPRING_K * current_heights[i]
            velocities[i] += spring_force
            velocities[i] *= DAMPING  
            current_heights[i] += velocities[i]
            
            if current_heights[i] > ABS_CEILING_LIMIT:
                current_heights[i] = ABS_CEILING_LIMIT
                velocities[i] = 0.0
                
            if current_heights[i] < 0.1:
                current_heights[i] = 0.0
                velocities[i] = 0.0

        # Capture raw microphone audio exactly ONCE per frame
        try:
            data = stream.read(CHUNK, exception_on_overflow=False)
            audio_data = np.frombuffer(data, dtype=np.int16)
        except Exception:
            audio_data = np.zeros(CHUNK)

        # True RMS Envelope Filter
        master_fft_values = abs(fft(audio_data))[:CHUNK // 2]
        master_global_volume = math.sqrt(np.mean(master_fft_values**2)) if len(master_fft_values) > 0 else 0.0

        # High-threshold transient step configuration
        volume_delta = master_global_volume - last_frame_volume
        master_transient_multiplier = 1.0
        if volume_delta > 4.3:  # Raised for decreased beat sensitivity
            master_transient_multiplier = 1.0 + (volume_delta * 0.08)  # Lowered from 0.10
            master_transient_multiplier = min(master_transient_multiplier, 1.85) 
        last_frame_volume = master_global_volume

        # 6-Band split matrix
        freq_bands = [
            np.mean(master_fft_values[0:6]),                   
            np.mean(master_fft_values[6:14]) if len(master_fft_values) > 14 else master_global_volume,   
            np.mean(master_fft_values[14:32]) if len(master_fft_values) > 32 else master_global_volume,  
            np.mean(master_fft_values[32:65]) if len(master_fft_values) > 65 else master_global_volume,  
            np.mean(master_fft_values[65:130]) if len(master_fft_values) > 130 else master_global_volume, 
            np.mean(master_fft_values[130:220]) if len(master_fft_values) > 220 else master_global_volume 
        ]

        # A. GLOBAL COLD SCAN: Provisions fresh birth coordinates with strict zone caps
        if current_time - last_global_scan_time > GLOBAL_SCAN_DELAY:
            last_global_scan_time = current_time

            total_active_zones_on_screen = 0
            for x_t in range(NUM_CHANNELS):
                for x_c in range(CASCADES_PER_CHANNEL):
                    if track_is_active[x_t][x_c]:
                        total_active_zones_on_screen += 1

            # --- TUNING: adaptive weighted density probability matrix ---
            if total_active_zones_on_screen < MAX_ACTIVE_ZONES and master_global_volume > AUDIO_TRIGGER_GATE:
                current_density_penalty = float(total_active_zones_on_screen)
                admission_probability = math.exp(-current_density_penalty * 1.25) 
                
                if total_active_zones_on_screen < 1 or random.random() < admission_probability:
                    for t in range(NUM_CHANNELS):
                        for c in range(CASCADES_PER_CHANNEL):
                            if not track_is_active[t][c]:
                                
                                element_selection_weights = [1.2, 1.1, 0.8, 0.5, 0.4, 0.3]
                                for past_element in last_selected_spectral_elements:
                                    element_selection_weights[past_element] *= 0.15 

                                new_target = random.choices([0, 1, 2, 3, 4, 5], weights=element_selection_weights, k=1)[0]
                                last_selected_spectral_elements.pop(0)
                                last_selected_spectral_elements.append(new_target)
                                
                                track_audio_target[t][c] = new_target
                                channel_volume = freq_bands[new_target]

                                if channel_volume > AUDIO_TRIGGER_GATE:
                                    # widen box widths by ~20% to add geometry variety
                                    box_width = random.randint(10, 19) if new_target in [0, 1] else random.randint(6, 12)
                                    chosen_start_x = random.randint(15, NUM_POINTS - box_width - 16)

                                    track_is_active[t][c] = True
                                    track_start_times[t][c] = current_time + random.uniform(-0.22, 0.22)
                                    track_lifespans[t][c] = random.choices([0.95, 1.65, 2.55, 3.25], weights=[0.18, 0.40, 0.28, 0.14], k=1)[0]
                                    # broaden height modifier choices for more varied waveform shapes
                                    track_height_modifier[t][c] = random.choices(
                                        [0.35, 0.55, 0.85, 1.25, 1.75, 2.15],
                                        weights=[0.12, 0.18, 0.30, 0.22, 0.14, 0.04],
                                        k=1
                                    )[0]
                                    track_transient_emphasis[t][c] = master_transient_multiplier
                                    track_start_x[t][c] = chosen_start_x
                                    track_end_x[t][c] = chosen_start_x + box_width
                                break 

        # B. FAST ASYNCHRONOUS INTERNAL SAMPLING ENGINE OVER FLOATING CHANNELS
        for t in range(NUM_CHANNELS):
            for c in range(CASCADES_PER_CHANNEL):
                if not track_is_active[t][c]:
                    continue

                if current_time - track_last_fast_sample_time[t][c] > INTERNAL_FAST_DELAY:
                    track_last_fast_sample_time[t][c] = current_time

                    active_element_hook = track_audio_target[t][c]
                    segment_volume = freq_bands[active_element_hook]

                    # Island Hopping Migration Loop
                    if current_time - track_start_times[t][c] > track_lifespans[t][c]:
                        old_x1 = track_start_x[t][c]
                        old_x2 = track_end_x[t][c]
                        
                        for dump_idx in range(old_x1, old_x2 + 1):
                            if dump_idx in track_checkpoint_heights[t][c]:
                                current_heights[dump_idx] = track_checkpoint_heights[t][c][dump_idx]

                        box_width = old_x2 - old_x1
                        jump_distance = random.randint(74, 222) 
                        direction_sign = random.choice([-1, 1])
                        
                        new_start_x = old_x1 + (jump_distance * direction_sign)
                        if new_start_x < 15 or new_start_x > NUM_POINTS - box_width - 16:
                            new_start_x = random.randint(15, NUM_POINTS - box_width - 16)
                        
                        track_start_x[t][c] = new_start_x
                        track_end_x[t][c] = new_start_x + box_width
                        track_start_times[t][c] = current_time 
                        track_lifespans[t][c] = random.choices([1.15, 1.85, 2.75], weights=[0.38, 0.42, 0.20], k=1)[0]
                        
                        track_last_checkpoints[t][c] = []
                        track_checkpoint_heights[t][c] = {}
                        continue

                    if segment_volume > 3:
                        x1 = track_start_x[t][c]
                        x2 = track_end_x[t][c]

                        smooth_top_targets = [0.0] * NUM_POINTS

                        if len(track_last_checkpoints[t][c]) == 0 or random.random() > 0.80:
                            checkpoints = [x1]
                            curr = x1 + 1
                            while curr < x2 and len(checkpoints) < 3:
                                checkpoints.append(curr)
                                curr += 1 
                            checkpoints.append(x2)
                            track_last_checkpoints[t][c] = checkpoints
                        else:
                            checkpoints = track_last_checkpoints[t][c]

                        raw_height_targets = {}
                        last_calculated_height = -1.0
                        has_dropped_prematurely = False

                        # Logarithmic Master Compression
                        raw_volume_factor = segment_volume * BASE_VISUAL_SCALE * track_height_modifier[t][c] * track_transient_emphasis[t][c]
                        base_compressed_amplitude = 437.0 * np.log10(1.0 + (raw_volume_factor / 437.0))
                        
                        altitude_ratio = min(1.0, base_compressed_amplitude / 140.0)
                        dissociative_strength = math.pow(altitude_ratio, 3.0)  
                        
                        # extend decorrelation multipliers to increase textural variation
                        decorrelation_multiplier = random.choices(
                            [0.28, 0.55, 0.85, 1.10, 1.45, 1.80],
                            weights=[0.30, 0.30, 0.20, 0.12, 0.06, 0.02],
                            k=1
                        )[0]
                        
                        final_multiplier = (1.0 - dissociative_strength) * 1.0 + dissociative_strength * decorrelation_multiplier
                        final_asynchronous_amplitude = base_compressed_amplitude * final_multiplier

                        for idx in checkpoints:
                            if idx == x1 or idx == x2:
                                continue
                            
                            if not has_dropped_prematurely and random.random() < SHATTER_MASK_PROBABILITY:
                                raw_height_targets[idx] = 0.0
                                last_calculated_height = 0.0
                                has_dropped_prematurely = True
                                continue
                            
                            if has_dropped_prematurely and last_calculated_height == 0.0 and random.random() > 0.40:
                                new_jump_h = final_asynchronous_amplitude * random.uniform(1.02, 1.08)
                                raw_height_targets[idx] = new_jump_h
                                last_calculated_height = new_jump_h
                                continue

                            if last_calculated_height >= 0.0 and random.random() < (0.80 + (1.0 - dissociative_strength) * 0.19):
                                raw_height_targets[idx] = last_calculated_height
                            else:
                                inner_variance_bounds = 1.0 - (0.15 * dissociative_strength)
                                raw_randomness_multiplier = random.uniform(inner_variance_bounds, 2.0 - inner_variance_bounds)
                                fresh_h = final_asynchronous_amplitude * raw_randomness_multiplier
                                raw_height_targets[idx] = fresh_h
                                last_calculated_height = fresh_h

                        calculated_internal_heights = [v for v in raw_height_targets.values() if v > 0]
                        reference_internal_peak = np.mean(calculated_internal_heights) if len(calculated_internal_heights) > 0 else 25.0

                        for idx in checkpoints:
                            if idx != x1 and idx != x2:
                                smooth_top_targets[idx] = raw_height_targets[idx]
                                continue
                            
                            if random.random() < 0.98:
                                smooth_top_targets[idx] = reference_internal_peak * random.choice([0.95, 1.02])
                            else:
                                smooth_top_targets[idx] = reference_internal_peak * 0.5
                            
                            damped_h = AVAILABLE_HEADROOM * np.log10(1.0 + (smooth_top_targets[idx] / AVAILABLE_HEADROOM))
                            smooth_top_targets[idx] = min(max(damped_h, 0.0), ABS_CEILING_LIMIT)

                        # Persistence filtering
                        for idx in checkpoints:
                            target_h = smooth_top_targets[idx]
                            if idx in track_checkpoint_heights[t][c]:
                                prev_h = track_checkpoint_heights[t][c][idx]
                                target_h = (prev_h * 0.35) + (target_h * 0.65)
                            
                            track_checkpoint_heights[t][c][idx] = target_h
                            smooth_top_targets[idx] = target_h

                        # Straight line vector interpolation
                        for i_c in range(len(checkpoints) - 1):
                            p1, p2 = checkpoints[i_c], checkpoints[i_c+1]
                            for fill_idx in range(p1 + 1, p2):
                                weight = (fill_idx - p1) / (p2 - p1)
                                target_fill_h = (1.0 - weight) * smooth_top_targets[p1] + weight * smooth_top_targets[p2]
                                
                                if smooth_top_targets[fill_idx] > 0:
                                    smooth_top_targets[fill_idx] = (smooth_top_targets[fill_idx] * 0.35) + (target_fill_h * 0.65)
                                else:
                                    smooth_top_targets[fill_idx] = target_fill_h

                        # Dispatch forces into spring velocities
                        for fill_idx in range(x1, x2 + 1):
                            if smooth_top_targets[fill_idx] > current_heights[fill_idx]:
                                velocities[fill_idx] = (smooth_top_targets[fill_idx] - current_heights[fill_idx]) * 0.95

        # E. RENDER PIPELINE: Continuous Multi-Phase Smooth Backdrop Engine
        equalizer_trace = []

        for i in range(NUM_POINTS):
            if current_heights[i] > 0 and not any(track_is_active[t][c] and track_start_x[t][c] <= i <= track_end_x[t][c] for t in range(NUM_CHANNELS) for c in range(CASCADES_PER_CHANNEL)):
                current_heights[i] *= abandonED_DECAY_RATE

            x_pos = int(i * X_SPACING)
            amplitude = max(0.0, current_heights[i])
            bar_height = int(min(amplitude * 0.78, ABS_CEILING_LIMIT * 0.90))

            if bar_height > 2:
                bar_color = COOL_WHITE
                line_width = 1
                line_spacing = 3  # increased from 2
                
                # Calculate total width needed for 4 lines; use 3 lines if too crowded
                total_width_4_lines = 4 * line_width + 3 * line_spacing
                num_lines = 4 if X_SPACING >= total_width_4_lines else 3
                
                for line_index in range(num_lines):
                    line_x = x_pos + line_index * (line_width + line_spacing)
                    pygame.draw.line(screen, bar_color, (line_x, BASELINE_Y), (line_x, BASELINE_Y + bar_height), line_width)
                if bar_height > 8 and (i % 2 == 0):
                    for y in range(BASELINE_Y + 4, BASELINE_Y + bar_height, 5):
                        for line_index in range(num_lines):
                            line_x = x_pos + line_index * (line_width + line_spacing)
                            pygame.draw.line(screen, COOL_WHITE, (line_x, y), (line_x, y), line_width)
                            pygame.draw.line(screen, COOL_WHITE, (line_x, y + 2), (line_x, y + 2), line_width)

            trace_y = BASELINE_Y - int(amplitude * 0.44)
            equalizer_trace.append((x_pos, trace_y, amplitude))

        if len(equalizer_trace) > 1:
            for i in range(len(equalizer_trace) - 1):
                x1, y1, amp1 = equalizer_trace[i]
                x2, y2, amp2 = equalizer_trace[i + 1]
                avg_amplitude = (amp1 + amp2) / 2.0
                segment_color = get_amplitude_trace_color(avg_amplitude)
                pygame.draw.line(screen, COOL_WHITE, (x1, y1), (x2, y2), 3)
            
            for i in range(len(equalizer_trace) - 1):
                x1, y1, amp1 = equalizer_trace[i]
                x2, y2, amp2 = equalizer_trace[i + 1]
                avg_amplitude = (amp1 + amp2) / 2.0
                # Use a cool white tone for the upper wireframe highlight
                pygame.draw.line(screen, COOL_WHITE, (x1, y1 - 1), (x2, y2 - 1), 1)

        # Render permanent bright center baseline
        pygame.draw.line(screen, (250, 250, 250), (0, BASELINE_Y), (SCREEN_WIDTH, BASELINE_Y), 5)
        pygame.draw.line(screen, (200, 60, 60), (0, BASELINE_Y + 2), (SCREEN_WIDTH, BASELINE_Y + 2), 1)

        # Draw UI sliders
        slider_active.draw(screen)
        slider_sensitivity.draw(screen)
        slider_speed.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    stream.stop_stream()
    stream.close()
    p.terminate()
    pygame.quit()
    sys.exit(0)
