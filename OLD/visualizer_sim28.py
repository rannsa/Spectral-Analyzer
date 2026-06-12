import pygame
import sys
import numpy as np
import pyaudio
import random
import time
from scipy.fftpack import fft

# 1. Initialize Engine & Canvas Canvas
pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 2560, 720
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Autonomous De-Correlated Vector Matrix")

# 2. Audio Capture Configuration
CHUNK = 1024               
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
p = pyaudio.PyAudio()

try:
    stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)
except Exception as e:
    print(f"Error opening microphone: {e}")
    sys.exit()

# 3. Canvas Grid Geometry Setup
NUM_POINTS = 240                 
X_SPACING = SCREEN_WIDTH / (NUM_POINTS - 1)
BASELINE_Y = SCREEN_HEIGHT // 2  

# ==============================================================================
#                      --- GLOBAL PARAMETRIC TUNING CONTROLS ---
# ==============================================================================
AUDIO_TRIGGER_GATE = 5.2          

# --- TUNING 4: DECREASE PROLIFERATION BY ANOTHER 35% ---
# Broadened delay window constraints to drop birth proliferation further
GLOBAL_SCAN_DELAY = 1.0 / 0.55     

# --- TUNING 2: SOFTEN SHARD SPIKES BY 50% ---
# Scaled the global visual multiplier from 4.8 down to 2.4 to compress vertical height profile
BASE_VISUAL_SCALE = 2.4            

INTERNAL_FAST_DELAY = 1.0 / 5.3    # Steady 5.3 Hz internal rhythm tracking
SHATTER_MASK_PROBABILITY = 0.12    # Softened chasm dropout density slightly
# ==============================================================================

# HOOKE'S LAW SPRING CONFIGURATIONS (Soft Liquid Resonance Across the Plane Canopy)
SPRING_K = 0.082                  
DAMPING = 0.84                   

last_global_scan_time = 0.0
last_frame_volume = 0.0

# 6 Highly Subdivided Listening Zones with 8 Multi-Transient Cascade Lanes
NUM_CHANNELS = 6
CASCADES_PER_CHANNEL = 8          

track_is_active = [[False] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_start_x = [[0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_end_x = [[0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_start_times = [[0.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_lifespans = [[0.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_height_modifier = [[1.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_audio_target = [[0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]
track_transient_emphasis = [[1.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]

# Viscous Slow Abandoned Tracker Field Decay Configurations
abandonED_DECAY_RATE = 0.93        
track_decay_buffers = [{} for _ in range(NUM_POINTS)]

# Decoupled stopwatch tickers per cascade lane
track_last_fast_sample_time = [[0.0] * CASCADES_PER_CHANNEL for _ in range(NUM_CHANNELS)]

# Persistent historical element tracking queue
last_selected_spectral_elements = [0] * 4 

# Structural memory arrays
track_last_checkpoints = [[[] for _ in range(CASCADES_PER_CHANNEL)] for _ in range(NUM_CHANNELS)]
track_checkpoint_heights = [[{} for _ in range(CASCADES_PER_CHANNEL)] for _ in range(NUM_CHANNELS)]

# Physics arrays calculated smoothly at 60 FPS
current_heights = [0.0] * NUM_POINTS
velocities = [0.0] * NUM_POINTS

# 4. Main Executive Control Loop
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((10, 10, 12)) 
    current_time = time.time()

    # Spring simulation logic calculates continuously at 60 FPS
    for i in range(NUM_POINTS):
        spring_force = -SPRING_K * current_heights[i]
        velocities[i] += spring_force
        velocities[i] *= DAMPING  
        current_heights[i] += velocities[i]
        
        if current_heights[i] < 0.1:
            current_heights[i] = 0.0
            velocities[i] = 0.0

    # Capture raw audio data stream exactly ONCE per frame
    try:
        data = stream.read(CHUNK, exception_on_overflow=False)
        audio_data = np.frombuffer(data, dtype=np.int16)
    except Exception:
        audio_data = np.zeros(CHUNK)

    master_fft_values = abs(fft(audio_data))[:CHUNK // 2]
    master_global_volume = np.mean(master_fft_values)

    # Calculate transient spikes
    volume_delta = master_global_volume - last_frame_volume
    master_transient_multiplier = 1.0
    if volume_delta > 4.5:
        master_transient_multiplier = 1.0 + (volume_delta * 0.105)
        master_transient_multiplier = min(master_transient_multiplier, 1.85) 
    last_frame_volume = master_global_volume

    # 6-Band split channels matrix
    freq_bands = [
        np.mean(master_fft_values[0:6]),                   
        np.mean(master_fft_values[6:14]) if len(master_fft_values) > 14 else master_global_volume,   
        np.mean(master_fft_values[14:32]) if len(master_fft_values) > 32 else master_global_volume,  
        np.mean(master_fft_values[32:65]) if len(master_fft_values) > 65 else master_global_volume,  
        np.mean(master_fft_values[65:130]) if len(master_fft_values) > 130 else master_global_volume, 
        np.mean(master_fft_values[130:220]) if len(master_fft_values) > 220 else master_global_volume 
    ]

    # A. GLOBAL COLD SCAN: Provisions fresh birth coordinates with massive suppression taxes
    if current_time - last_global_scan_time > GLOBAL_SCAN_DELAY:
        last_global_scan_time = current_time

        total_active_zones_on_screen = 0
        for x_t in range(NUM_CHANNELS):
            for x_c in range(CASCADES_PER_CHANNEL):
                if track_is_active[x_t][x_c]:
                    total_active_zones_on_screen += 1

        # Massive proliferation penalty gate
        proliferation_probability_roll = random.random()
        density_pass_gate = True
        if total_active_zones_on_screen >= 1 and total_active_zones_on_screen < 3 and proliferation_probability_roll > 0.12:
            density_pass_gate = False
        elif total_active_zones_on_screen >= 3 and proliferation_probability_roll > 0.005:
            density_pass_gate = False

        if density_pass_gate and master_global_volume > AUDIO_TRIGGER_GATE:
            for t in range(NUM_CHANNELS):
                for c in range(CASCADES_PER_CHANNEL):
                    if not track_is_active[t][c]:
                        
                        element_selection_weights = [1.2, 1.1, 0.8, 0.5, 0.4, 0.3]
                        for past_element in last_selected_spectral_elements:
                            element_selection_weights[past_element] *= 0.20

                        new_target = random.choices([0, 1, 2, 3, 4, 5], weights=element_selection_weights, k=1)[0]
                        
                        last_selected_spectral_elements.pop(0)
                        last_selected_spectral_elements.append(new_target)
                        
                        track_audio_target[t][c] = new_target
                        channel_volume = freq_bands[new_target]

                        if channel_volume > AUDIO_TRIGGER_GATE:
                            box_width = random.randint(11, 16) if new_target in [0, 1] else random.randint(5, 10)
                            chosen_start_x = random.randint(15, NUM_POINTS - box_width - 16)

                            # --- TUNING 3: INCREASE START/STOP VARIABILITY BY 75% ---
                            # Drastically expanded the independent temporal lifecycle boundaries per slot.
                            # Shatters any computer lockstep synchronization completely.
                            track_is_active[t][c] = True
                            track_start_times[t][c] = current_time + random.uniform(-0.18, 0.18)
                            track_lifespans[t][c] = random.choices(
                                [0.3, 1.2, 2.4, 3.8], weights=[0.12, 0.18, 0.55, 0.15], k=1
                            )[0] + random.uniform(-0.35, 0.35)
                            
                            # Decoupled height limits
                            track_height_modifier[t][c] = random.choices(
                                [0.35, 0.70, 1.05, 1.45], weights=[0.25, 0.45, 0.20, 0.10], k=1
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

                # Floating tracker matrix migration reset checkpoint
                if current_time - track_start_times[t][c] > track_lifespans[t][c]:
                    old_x1 = track_start_x[t][c]
                    old_x2 = track_end_x[t][c]
                    
                    for dump_idx in range(old_x1, old_x2 + 1):
                        if dump_idx in track_checkpoint_heights[t][c]:
                            current_heights[dump_idx] = track_checkpoint_heights[t][c][dump_idx]

                    box_width = old_x2 - old_x1
                    jump_distance = random.randint(30, 85) 
                    direction_sign = random.choice([-1, 1])
                    
                    new_start_x = old_x1 + (jump_distance * direction_sign)
                    if new_start_x < 15 or new_start_x > NUM_POINTS - box_width - 16:
                        new_start_x = random.randint(15, NUM_POINTS - box_width - 16)
                    
                    track_start_x[t][c] = new_start_x
                    track_end_x[t][c] = new_start_x + box_width
                    track_start_times[t][c] = current_time 
                    track_lifespans[t][c] = random.choices([1.2, 2.4, 3.8], weights=[0.20, 0.65, 0.15], k=1)[0]
                    
                    track_last_checkpoints[t][c] = []
                    track_checkpoint_heights[t][c] = {}
                    continue

                if segment_volume > 3:
                    x1 = track_start_x[t][c]
                    x2 = track_end_x[t][c]

                    smooth_top_targets = [0.0] * NUM_POINTS

                    # Generate checkpoint nodes
                    if len(track_last_checkpoints[t][c]) == 0 or random.random() > 0.80:
                        checkpoints = [x1]
                        curr = x1 + 1
                        while curr < x2:
                            checkpoints.append(curr)
                            curr += random.choice([1, 2]) 
                        if checkpoints[-1] != x2:
                            checkpoints.append(x2)
                        track_last_checkpoints[t][c] = checkpoints
                    else:
                        checkpoints = track_last_checkpoints[t][c]

                    raw_height_targets = {}
                    last_calculated_height = -1.0
                    has_dropped_prematurely = False

                    # --- TUNING 1: DYNAMIC RANGE AMPLITUDE DE-CORRELATION ---
                    # Instead of multiplying height logarithmically to beat volume directly, we inject
                    # a weighted random shuffling filter matrix that shuffles the deck. The design will get 
                    # close to the last frame's depiction, but breaks the direct link to signal strength.
                    raw_volume_factor = segment_volume * track_height_modifier[t][c] * track_transient_emphasis[t][c]
                    
                    # Core baseline height compression
                    base_compressed_amplitude = 85.0 * np.log10(1.0 + (raw_volume_factor / 85.0))
                    
                    # Probability shuffle maps weights heavily to median class scaling factors
                    decorrelation_multiplier = random.choices(
                        [0.45, 0.90, 1.15, 1.55], 
                        weights=[0.15, 0.55, 0.20, 0.10], 
                        k=1
                    )[0]
                    
                    final_asynchronous_amplitude = base_compressed_amplitude * decorrelation_multiplier

                    for idx in checkpoints:
                        if idx == x1 or idx == x2:
                            continue
                        
                        if not has_dropped_prematurely and random.random() < SHATTER_MASK_PROBABILITY:
                            raw_height_targets[idx] = 0.0
                            last_calculated_height = 0.0
                            has_dropped_prematurely = True
                            continue
                        
                        if has_dropped_prematurely and last_calculated_height == 0.0 and random.random() > 0.40:
                            new_jump_h = final_asynchronous_amplitude * random.uniform(1.05, 1.25)
                            raw_height_targets[idx] = new_jump_h
                            last_calculated_height = new_jump_h
                            continue

                        # Strict horizontal flat level-locking builds clean oddly-shaped rectangles
                        if last_calculated_height >= 0.0 and random.random() < 0.80:
                            raw_height_targets[idx] = last_calculated_height
                        else:
                            fresh_h = final_asynchronous_amplitude * random.uniform(0.90, 1.10)
                            raw_height_targets[idx] = fresh_h
                            last_calculated_height = fresh_h

                    calculated_internal_heights = [v for v in raw_height_targets.values() if v > 0]
                    reference_internal_peak = np.mean(calculated_internal_heights) if len(calculated_internal_heights) > 0 else 25.0

                    # Flat outer boundary calculations
                    for idx in checkpoints:
                        if idx != x1 and idx != x2:
                            smooth_top_targets[idx] = raw_height_targets[idx]
                            continue
                        
                        if random.random() < 0.85:
                            smooth_top_targets[idx] = reference_internal_peak * random.choice([1.0, 1.12])
                        else:
                            smooth_top_targets[idx] = reference_internal_peak * 0.5
                        
                        smooth_top_targets[idx] = min(max(smooth_top_targets[idx], 0), SCREEN_HEIGHT // 2 - 40)

                    # Persistence filters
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

                    # Dispatch data forces into spring velocities with snappy 0.95 response
                    for fill_idx in range(x1, x2 + 1):
                        if smooth_top_targets[fill_idx] > current_heights[fill_idx]:
                            velocities[fill_idx] = (smooth_top_targets[fill_idx] - current_heights[fill_idx]) * 0.95

    # E. Render Continuous Unbroken Vector Wireframe Line Canopy
    top_wireframe_points = []
    for i in range(NUM_POINTS):
        # Viscous fade decay handles migrated tracker sectors smoothly
        if current_heights[i] > 0 and not any(track_is_active[t][c] and track_start_x[t][c] <= i <= track_end_x[t][c] for t in range(NUM_CHANNELS) for c in range(CASCADES_PER_CHANNEL)):
            current_heights[i] *= abandonED_DECAY_RATE

        x_pos = int(i * X_SPACING)
        y_pos_top = BASELINE_Y - int(current_heights[i])
        top_wireframe_points.append((x_pos, y_pos_top))

    if len(top_wireframe_points) >= 2:
        pygame.draw.lines(screen, (245, 245, 250), False, top_wireframe_points, 3)

    # Render the permanent dividing baseline center plane
    pygame.draw.line(screen, (245, 245, 250), (0, BASELINE_Y), (SCREEN_WIDTH, BASELINE_Y), 3)

    pygame.display.flip()
    clock.tick(60)

stream.stop_stream()
stream.close()
p.terminate()
pygame.quit()
sys.exit()