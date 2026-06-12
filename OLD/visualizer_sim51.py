import pygame
import sys
import numpy as np
import pyaudio
import random
import time
import math
from scipy.fftpack import fft

# 1. Initialize Engine & Canvas Environment
pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 2560, 720
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Step 60: Full Integration of Acoustic Horizon")

# --- CONSOLE CONTROLS ADDENDUM ---
controls = {"Gain": 0.35, "Density": 0.5, "Islands": 0.4, "Points": 0.5}

def draw_console():
    pygame.draw.rect(screen, (15, 15, 20), (0, SCREEN_HEIGHT-80, SCREEN_WIDTH, 80))
    for i, (name, val) in enumerate(controls.items()):
        x = 400 + i * 450
        pygame.draw.rect(screen, (60, 60, 70), (x, SCREEN_HEIGHT-40, 200, 10))
        pygame.draw.circle(screen, (255, 255, 255), (x + int(val * 200), SCREEN_HEIGHT-35), 15)
        text = pygame.font.SysFont("Arial", 20).render(name, True, (255, 255, 255))
        screen.blit(text, (x, SCREEN_HEIGHT-70))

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
BASELINE_Y = int(SCREEN_HEIGHT * 0.40)  
AVAILABLE_HEADROOM = float(BASELINE_Y - 40)
ABS_CEILING_LIMIT = AVAILABLE_HEADROOM * 0.75

# 4. Global Parametric Tuning Controls
AUDIO_TRIGGER_GATE = 8.8
BASE_VISUAL_SCALE = 0.345
GLOBAL_SCAN_DELAY = 1.0 / 1.05
INTERNAL_FAST_DELAY = 1.0 / 5.3
SHATTER_MASK_PROBABILITY = 0.02
SPRING_K, DAMPING = 0.082, 0.84

track_is_active = [[False] * 12 for _ in range(6)]
track_start_x = [[0] * 12 for _ in range(6)]
track_end_x = [[0] * 12 for _ in range(6)]
track_start_times = [[0.0] * 12 for _ in range(6)]
track_lifespans = [[0.0] * 12 for _ in range(6)]
track_height_modifier = [[1.0] * 12 for _ in range(6)]
track_audio_target = [[0] * 12 for _ in range(6)]
track_transient_emphasis = [[1.0] * 12 for _ in range(6)]
abandonED_DECAY_RATE = 0.965
track_last_fast_sample_time = [[0.0] * 12 for _ in range(6)]
last_selected_spectral_elements = [0] * 4
track_last_checkpoints = [[[] for _ in range(12)] for _ in range(6)]
track_checkpoint_heights = [[{} for _ in range(12)] for _ in range(6)]
current_heights = [0.0] * NUM_POINTS
velocities = [0.0] * NUM_POINTS

def get_smooth_6_phase_color(y_coordinate):
    pixel_height_above_baseline = float(BASELINE_Y - y_coordinate)
    max_height_reference = 195.0
    color_ratio = min(1.0, max(0.0, pixel_height_above_baseline / max_height_reference))
    color_nodes = [(235, 238, 245), (130, 40, 240), (0, 150, 255), (0, 210, 220), (255, 160, 10), (230, 15, 35)]
    seg = color_ratio * 5.0
    idx = int(seg)
    blend = seg - idx
    if idx >= 5: return nodes[5]
    c1, c2 = color_nodes[idx], color_nodes[idx+1]
    return tuple(int(c1[i] + (c2[i] - c1[i]) * blend) for i in range(3))

# 5. Main Loop
clock = pygame.time.Clock()
last_global_scan_time = 0.0
last_frame_volume = 0.0

while True:
    # --- EVENT & CONSOLE LOGIC ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT: sys.exit()
        if pygame.mouse.get_pressed()[0] and pygame.mouse.get_pos()[1] > SCREEN_HEIGHT-80:
            mx = pygame.mouse.get_pos()[0]
            for i, name in enumerate(controls.keys()):
                x = 400 + i * 450
                if x <= mx <= x + 200: controls[name] = max(0, min(1.0, (mx - x) / 200))

    screen.fill((10, 10, 12)) 
    current_time = time.time()

    # --- YOUR COMPLETE PHYSICS INTEGRATION (Step 51) ---
    for i in range(NUM_POINTS):
        spring_force = -SPRING_K * current_heights[i]
        velocities[i] += spring_force
        velocities[i] *= DAMPING  
        current_heights[i] += velocities[i]
        # Gain slider applied here:
        limit = ABS_CEILING_LIMIT * (controls["Gain"] * 3.0)
        if current_heights[i] > limit: 
            current_heights[i] = limit
            velocities[i] = 0.0
        if current_heights[i] < 0.1: 
            current_heights[i] = 0.0
            velocities[i] = 0.0

import pygame
import sys
import numpy as np
import pyaudio
import random
import math
from scipy.fftpack import fft

# 1. Initialize
pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 2560, 720
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Step 58: Interactive Control Console")

# 2. Console Parameters
controls = {
    "Gain": 0.5,       # 0.0 to 1.0
    "Island": 0.3,     # 0.0 to 1.0
    "Width": 0.5,      # 0.0 to 1.0
    "Points": 0.5      # 0.0 to 1.0
}
# Area for console
CONSOLE_Y = SCREEN_HEIGHT - 80

def draw_console():
    pygame.draw.rect(screen, (30, 30, 35), (0, CONSOLE_Y, SCREEN_WIDTH, 80))
    for i, (name, val) in enumerate(controls.items()):
        x_pos = 200 + (i * 400)
        pygame.draw.rect(screen, (100, 100, 100), (x_pos, CONSOLE_Y + 30, 200, 10))
        pygame.draw.circle(screen, (255, 255, 255), (x_pos + int(val * 200), CONSOLE_Y + 35), 10)
        # Add labels... (simplified)

# [Remaining Logic from Step 51 goes here...]
# We hook these 'controls' variables into your existing logic:
# BASE_VISUAL_SCALE = controls["Gain"] * 3.0
# NUM_ISLANDS = int(1 + controls["Island"] * 10)
# etc...

# 3. Handle Mouse Input
def handle_input():
    pos = pygame.mouse.get_pos()
    if pygame.mouse.get_pressed()[0] and pos[1] > CONSOLE_Y:
        # Update control values based on mouse X
        pass

    # Render Baseline
    pygame.draw.line(screen, (235, 238, 245), (0, BASELINE_Y), (SCREEN_WIDTH, BASELINE_Y), 3)
    draw_console()
    pygame.display.flip()
    clock.tick(60)