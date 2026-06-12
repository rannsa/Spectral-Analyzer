__version__ = "3.9.46"

import os
import sys
from pathlib import Path
import math
import ctypes
import ctypes.wintypes
import numpy as np
import pygame
ROOT_DIR = str(Path(__file__).resolve().parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
SCREEN_WIDTH, SCREEN_HEIGHT = 2560, 720

from visualizer_core.audio import AudioEngine, AudioFrame, Audio_Manager
from visualizer_core.modes import VUMeterMode, SpectrumMode, SphericalMode, OscilloscopeMode, WaveMachineMode
from visualizer_core.mode_manager import VisualizationManager
from visualizer_core.settings import SettingsStore
from visualizer_core.ui import Slider, Button, Checkbox
FPS = 60

class UI_Builder:
    """
    Encapsulates logic for building UI components (sliders, buttons, utilities).
    Manages dimension state to handle resolution changes correctly.
    """
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height

    def update_dimensions(self, width, height):
        self.width = width
        self.height = height
    def build_mode_controls(self, mode_ui_elements, font, scale=1.0):
        sliders = []
        checkboxes = []
        
        slider_defs = [e for e in mode_ui_elements if e['type'] == 'slider']
        checkbox_defs = [e for e in mode_ui_elements if e['type'] == 'checkbox']

        # Calculate slider positions
        num_sliders = len(slider_defs)
        if num_sliders > 0:
            slider_y = self.height - int(93 * scale)
            slider_w = int(260 * scale)
            slider_h = int(20 * scale)
            slider_gap = int(24 * scale)
            total_slider_width = slider_w * num_sliders + slider_gap * (num_sliders - 1)
            slider_left = int((self.width - total_slider_width) / 2)

            for i, s_def in enumerate(slider_defs):
                x = slider_left + (slider_w + slider_gap) * i
                sliders.append(
                    Slider(
                        (x, slider_y, slider_w, slider_h),
                        s_def['min'], s_def['max'], s_def['default'], s_def['label'], font,
                        is_int=s_def.get('is_int', False), color_mode=s_def.get('color_mode', None),
                        scale=scale, internal_key=s_def['internal_key'],
                        help_text=s_def.get('help_text', '')
                    )
                )

        # Calculate checkbox positions (assuming one row, above sliders)
        num_checkboxes = len(checkbox_defs)
        if num_checkboxes > 0:
            checkbox_w = int(260 * scale)
            checkbox_h = int(20 * scale)
            checkbox_gap = int(24 * scale) 
            total_checkbox_width = checkbox_w * num_checkboxes + checkbox_gap * (num_checkboxes - 1)
            checkbox_left = int((self.width - total_checkbox_width) / 2)
            checkbox_y = self.height - int(120 * scale) # Place above sliders

            for i, c_def in enumerate(checkbox_defs):
                x = checkbox_left + (checkbox_w + checkbox_gap) * i
                checkboxes.append(
                    Checkbox(
                        (x, checkbox_y, checkbox_w, checkbox_h),
                        c_def['label'], font, c_def['default'],
                        scale=scale, internal_key=c_def['internal_key'],
                        help_text=c_def.get('help_text', '')
                    )
                )
        
        return sliders, checkboxes

    def build_buttons(self, font, mode_font, prev_cb, next_cb, show_sliders_cb, hide_sliders_cb, scale=1.0):
        button_w = int(180 * scale)
        button_h = int(40 * scale)
        gap = int(24 * scale)
        button_area_width = button_w * 3 + gap * 2
        left_x = int((self.width - button_area_width) / 2)
        button_y = self.height - int(191 * scale)
        
        # Aero Glass Shared Presets
        nav_bg = (20, 20, 25, 120) # Darker, more transparent for "clear black glass"
        nav_border = (200, 200, 200, 120)
        caret_bg = (60, 65, 80, 150)

        buttons = []
        buttons.append(Button(
            (left_x, button_y, button_w, button_h), 'Prev Mode', font, prev_cb, 
            scale=scale, bg_color=nav_bg, fg_color=(255, 255, 255), border_color=nav_border, border_width=1, gloss_alpha=60
        ))
        
        center_button_x = left_x + button_w + gap
        buttons.append(Button(
            (center_button_x, button_y, button_w, button_h),
            'Current', mode_font, lambda: None,
            bg_color=(245, 250, 255, 220), fg_color=(0, 0, 0), scale=scale,
            border_color=(255, 255, 255, 220), border_width=1, gloss_alpha=110,
            hover_bg_color=(245, 250, 255, 220) # Maintain white look on hover
        ))
        buttons.append(Button(
            (left_x + 2 * (button_w + gap), button_y, button_w, button_h),
            'Next Mode', font, next_cb, scale=scale,
            bg_color=nav_bg, fg_color=(255, 255, 255), border_color=nav_border, border_width=1, gloss_alpha=60
        ))
        buttons.append(Button(
            (center_button_x, button_y - int(24 * scale), button_w, int(18 * scale)),
            '^', font, show_sliders_cb, scale=scale,
            bg_color=caret_bg, fg_color=(255, 255, 255), border_color=nav_border, border_width=1, gloss_alpha=40
        ))
        buttons.append(Button(
            (center_button_x, button_y + button_h + int(6 * scale), button_w, int(18 * scale)),
            'v', font, hide_sliders_cb, scale=scale,
            bg_color=caret_bg, fg_color=(255, 255, 255), border_color=nav_border, border_width=1, gloss_alpha=40
        ))
        buttons.append(Button((left_x - button_w - gap, button_y, button_w, button_h), '', font, lambda: None, scale=scale, bg_color=nav_bg, border_color=nav_border, border_width=1, gloss_alpha=60))
        buttons.append(Button((left_x + 3 * (button_w + gap), button_y, button_w, button_h), '', font, lambda: None, scale=scale, bg_color=nav_bg, border_color=nav_border, border_width=1, gloss_alpha=60))

        return buttons

    def build_source_buttons(self, font, scale=1.0):
        """Builds Mic/Line source toggle buttons for the lip area."""
        btn_w = int(70 * scale)
        btn_h = int(28 * scale)
        gap = int(8 * scale)
        # Position in the far right of the lip
        right_x = self.width - (btn_w * 2) - gap - int(25 * scale)
        button_y = self.height - int(185 * scale)
        
        return [
            Button((right_x, button_y, btn_w, btn_h), 'Mic', font, lambda: None, scale=scale, border_radius=14),
            Button((right_x + btn_w + gap, button_y, btn_w, btn_h), 'Line', font, lambda: None, scale=scale, border_radius=14)
        ]

    def build_utility_buttons(self, font, sliders, settings_store, manager, notifications, scale=1.0):
        btn_w = int(300 * scale)
        btn_h = int(40 * scale)
        btn_gap = int(30 * scale)
        total_w = (btn_w * 3) + (btn_gap * 2)
        start_x = (self.width - total_w) // 2
        btn_y = sliders[0].rect.bottom + int(19 * scale)
        
        utility_buttons = []
        
        def revert_to_saved():
            mode = manager.current_mode() # Get current mode
            load_saved_control_values(sliders, settings_store, mode.name) # Corrected function name
            notifications.append({'type': 'toast', 'msg': 'Settings Reverted', 'expiry': pygame.time.get_ticks() + 1200})

        utility_buttons.append(Button(
            (start_x, btn_y, btn_w, btn_h), 'Revert to Default', font, revert_to_saved,
            scale=scale, bg_color=(20, 20, 25, 120), fg_color=(255, 255, 255), border_color=(200, 200, 200, 120), border_width=1, gloss_alpha=60, border_radius=6
        ))

        def save_as_default():
            mode = manager.current_mode()
            mode_settings = settings_store.data.get(mode.name, {})
            for s in sliders:
                mode_settings[s.internal_key] = s.value
            settings_store.data[mode.name] = mode_settings
            settings_store.save()
            notifications.append({'type': 'toast', 'msg': 'Settings Saved', 'expiry': pygame.time.get_ticks() + 1500})

        utility_buttons.append(Button(
            (start_x + btn_w + btn_gap, btn_y, btn_w, btn_h), 'Save Current as Default', font, save_as_default,
            scale=scale, bg_color=(20, 20, 25, 120), fg_color=(255, 255, 255), border_color=(200, 200, 200, 120), border_width=1, gloss_alpha=60, border_radius=6
        ))

        def reset_to_factory():
            mode = manager.current_mode()
            if mode.name in settings_store.data:
                del settings_store.data[mode.name]
                settings_store.save()
            # Apply hardcoded factory defaults from the mode class
            for s in sliders:
                if s.internal_key in mode.default_settings:
                    s.value = mode.default_settings[s.internal_key]
            notifications.append({'type': 'toast', 'msg': 'Factory Reset', 'expiry': pygame.time.get_ticks() + 2000})

        utility_buttons.append(Button(
            (start_x + (btn_w + btn_gap) * 2, btn_y, btn_w, btn_h), 'Reset to Factory', font, reset_to_factory,
            scale=scale, bg_color=(20, 20, 25, 120), fg_color=(255, 255, 255), border_color=(200, 200, 200, 120), border_width=1, gloss_alpha=60, border_radius=6
        ))

        return utility_buttons


class Display_Manager:
    """
    Handles window creation, resolution switching (F11), DPI awareness, 
    and persistence of window state.
    """
    def __init__(self, settings_store):
        self.settings_store = settings_store
        self.window_settings = settings_store.data.get('window_settings', {})
        self.is_fullscreen = False
        self.width = 2560
        self.height = 720
        self.always_on_top = self.window_settings.get('always_on_top', False)
        self.initial_pos = self.window_settings.get('position')

    def apply_dpi_awareness(self):
        if sys.platform == 'win32':
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                ctypes.windll.user32.SetProcessDPIAware()

    def sync_window_position(self):
        if self.initial_pos and all(v is not None for v in self.initial_pos):
            os.environ['SDL_VIDEO_WINDOW_POS'] = f"{int(self.initial_pos[0])},{max(30, int(self.initial_pos[1]))}"

    def set_topmost(self, state=None):
        if sys.platform != 'win32': return
        target = self.always_on_top if state is None else state
        try:
            hwnd = pygame.display.get_wm_info().get('window')
            if hwnd:
                HWND_TOPMOST, HWND_NOTOPMOST = -1, -2
                SWP_NOMOVE, SWP_NOSIZE, SWP_SHOWWINDOW = 0x0002, 0x0001, 0x0040
                ctypes.windll.user32.SetWindowPos(hwnd, HWND_TOPMOST if target else HWND_NOTOPMOST, 
                                                  0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
        except Exception: pass

    def get_current_position(self):
        if sys.platform == 'win32':
            try:
                hwnd = pygame.display.get_wm_info().get('window')
                if hwnd and not ctypes.windll.user32.IsIconic(hwnd):
                    rect = ctypes.wintypes.RECT()
                    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
                    return rect.left, rect.top
            except Exception: pass
        return None, None

    def init_display(self):
        self.apply_dpi_awareness()
        self.sync_window_position()
        flags = pygame.RESIZABLE | pygame.SCALED
        screen = pygame.display.set_mode((self.width, self.height), flags)
        pygame.display.set_caption('Modular Audio Visualizer')
        self.set_topmost()
        return screen

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        info = pygame.display.Info()
        
        if self.is_fullscreen:
            # Performance Cap: 2560px logical width for 4K stability
            self.width = 2560
            self.height = int(2560 / (info.current_w / info.current_h))
            flags = pygame.FULLSCREEN | pygame.SCALED
        else:
            self.width, self.height = 2560, 720
            flags = pygame.RESIZABLE | pygame.SCALED

        # Defensive Display Reset: Cycles subsystem to clear hardware locks
        pygame.display.quit()
        pygame.time.delay(200)
        pygame.display.init()
        self.apply_dpi_awareness()
        
        screen = pygame.display.set_mode((self.width, self.height), flags)
        pygame.display.set_caption('Modular Audio Visualizer')
        
        # Buffer Stabilization
        screen.fill((0, 0, 0))
        pygame.display.flip()
        pygame.event.pump()
        pygame.event.clear()
        pygame.time.delay(300)
        
        if not self.is_fullscreen:
            self.set_topmost()
            
        return screen

    def save_state(self):
        win_x, win_y = self.get_current_position()
        if win_x is not None:
            self.settings_store.data['window_settings'] = {
                'position': (win_x, win_y), 
                'always_on_top': self.always_on_top
            }
            self.settings_store.save()


def load_saved_control_values(controls, settings_store, mode_name):
    mode_data = settings_store.data.get(mode_name, {})
    for ctrl in controls:
        key = ctrl.internal_key
        if key in mode_data: 
            saved_value = mode_data[key]
            try:
                if isinstance(ctrl, Checkbox):
                    ctrl.value = bool(saved_value)
                    continue
                # Handle legacy slider data: if list/tuple, pick the first element (Hue)
                if isinstance(saved_value, (list, tuple)) and len(saved_value) > 0: 
                    saved_value = float(saved_value[0])
                if ctrl.is_int:
                    saved_value = int(saved_value)
                else:
                    saved_value = float(saved_value)
                ctrl.value = max(ctrl.min, min(ctrl.max, saved_value))
            except (TypeError, ValueError, AttributeError):
                continue


def render_notifications(screen, notifications, small_font, scale_factor, SCREEN_WIDTH, utility_buttons, sliders):
    """
    Renders active notifications (toasts and balloons) on the screen.
    """
    now = pygame.time.get_ticks()
    # Filter out expired notifications
    notifications[:] = [n for n in notifications if n['expiry'] > now]
    
    for n in notifications:
        msg = n.get('msg', 'Saved')
        msg_surf = small_font.render(msg, True, (0, 0, 0)) 
        bw, bh = msg_surf.get_width() + int(20 * scale_factor), msg_surf.get_height() + int(12 * scale_factor)
        
        if 'slider_idx' in n:
            # Balloon notification for a specific slider (legacy)
            slider = sliders[n['slider_idx']]
            bx = slider.rect.centerx - bw // 2
            by = slider.rect.top - bh - int(19 * scale_factor)
        else:
            # Toast notification for global utilities
            # Assumes utility_buttons[1] (Save as Default) is a good anchor for toasts
            bx = SCREEN_WIDTH // 2 - bw // 2
            by = utility_buttons[1].rect.top - bh - int(10 * scale_factor)

        # Draw notification box
        pygame.draw.rect(screen, (255, 255, 255), (bx, by, bw, bh), border_radius=6)
        pygame.draw.rect(screen, (0, 0, 0), (bx, by, bw, bh), 1, border_radius=6)
        
        # Draw notification pointer (triangle)
        tip_x, tip_y = bx + bw // 2, by + bh + int(6 * scale_factor)
        pygame.draw.polygon(screen, (255, 255, 255), [(tip_x - 10, by + bh), (tip_x + 10, by + bh), (tip_x, tip_y)])
        pygame.draw.lines(screen, (0, 0, 0), False, [(tip_x - 10, by + bh), (tip_x, tip_y), (tip_x + 10, by + bh)], 1)
        
        screen.blit(msg_surf, (bx + int(10 * scale_factor), by + int(6 * scale_factor)))
class VisualizerUI:
    """
    Manages the animation and rendering of all UI elements.
    """
    def __init__(self, screen, ui_builder, settings_store, manager, display_manager, clock, version, fps_global, audio_manager):
        self.screen = screen
        self.ui_builder = ui_builder
        self.settings_store = settings_store
        self.manager = manager
        self.display_manager = display_manager
        self.clock = clock
        self.version = version
        self.FPS = fps_global
        self.audio_manager = audio_manager

        self.sliders = []
        self.buttons = []
        self.utility_buttons = []
        self.checkboxes = []
        self.source_buttons = []
        self.notifications = []

        self.font = None
        self.small_font = None
        self.mode_font = None
        self.fps_font = None

        self.scale_factor = 1.0
        self.ui_panel_h = 216
        self.ui_panel_surf = None
        self.vignette_surf = None

        self.orig_slider_y = []
        self.orig_nav_y = []
        self.orig_nav_x = []
        self.orig_util_y = []

        self.ui_offset = 142.0 # Initial lip position
        self.fps_h_offset = 0.0
        self.nav_x_offset = 0.0
        self.audio_source = settings_store.data.get('audio_source', 'mic')

        self.sliders_visible = False
        self.last_mouse_time = pygame.time.get_ticks()
        self.ui_is_active = True # Initial state, will be updated by mouse activity

        self.last_mode_index = -1 # For UI sync on mode change

    def refresh_ui_layout(self):
        """Recalculates UI positions and surfaces when resolution changes (F11)."""
        # Scaling based on width ratio (720p baseline at 2560px)
        self.scale_factor = (self.display_manager.width / 2560.0) * 1.225
        self.ui_panel_h = int(205 * self.scale_factor)
        
        self.font = pygame.font.SysFont(None, int(22 * self.scale_factor))
        self.small_font = pygame.font.SysFont(None, int(20 * self.scale_factor))
        self.mode_font = pygame.font.SysFont(None, int(30 * self.scale_factor), bold=False)
        self.fps_font = pygame.font.SysFont(None, int(28 * self.scale_factor), bold=True)

        # Preserve panel state across resolution changes
        self.ui_offset = 0.0 if self.sliders_visible else 131.0 * self.scale_factor
        self.fps_h_offset = 150.0 * self.scale_factor if not self.ui_is_active else 0.0
        
        # Snapshot current slider values
        current_mode = self.manager.current_mode() # Get current mode here
        current_slider_vals = {s.internal_key: s.value for s in self.sliders}
        current_checkbox_vals = {c.internal_key: c.value for c in self.checkboxes}
        
        # Build new sliders and checkboxes based on the current mode's definitions
        self.sliders, self.checkboxes = self.ui_builder.build_mode_controls(current_mode.ui_elements, self.font, self.scale_factor)
        
        # Restore values to newly built controls
        for s in self.sliders:
            if s.internal_key in current_slider_vals: s.value = current_slider_vals[s.internal_key]
        for c in self.checkboxes:
            if c.internal_key in current_checkbox_vals: c.value = current_checkbox_vals[c.internal_key]

        self.buttons = self.ui_builder.build_buttons(self.font, self.mode_font, self.handle_prev_mode, self.handle_next_mode, self.show_sliders, self.hide_sliders, self.scale_factor)
        self.source_buttons = self.ui_builder.build_source_buttons(self.font, self.scale_factor)
        self.utility_buttons = self.ui_builder.build_utility_buttons(self.font, self.sliders, self.settings_store, self.manager, self.notifications, self.scale_factor)

        self.update_ui_labels()
        self.update_audio_source(self.audio_source, init=True)

        # Refresh animation anchors
        self.orig_slider_y = [s.rect.top for s in self.sliders]
        self.orig_nav_y = [b.rect.top for b in self.buttons]
        self.orig_nav_x = [b.rect.left for b in self.buttons]
        self.orig_source_y = [b.rect.top for b in self.source_buttons]
        self.orig_checkbox_y = [c.rect.top for c in self.checkboxes]
        self.orig_util_y = [b.rect.top for b in self.utility_buttons]
        
        # Refresh pre-rendered surfaces
        self.ui_panel_surf = pygame.Surface((self.display_manager.width, self.ui_panel_h), pygame.SRCALPHA)
        # Aero Black Glass Background and Border
        self.ui_panel_surf.fill((20, 20, 25, 120))
        pygame.draw.rect(self.ui_panel_surf, (200, 200, 200, 120), (0, 0, self.display_manager.width, self.ui_panel_h), 1)
        
        # Add gloss highlight to the panel top half for consistent Aero look
        # panel_gloss = pygame.Surface((self.display_manager.width, self.ui_panel_h // 2), pygame.SRCALPHA)
        # pygame.draw.rect(panel_gloss, (255, 255, 255, 35), (0, 0, self.display_manager.width, self.ui_panel_h // 2))
        # self.ui_panel_surf.blit(panel_gloss, (0, 0))

        self.vignette_surf = create_vignette_surface(self.display_manager.width, self.display_manager.height)
        
        load_saved_control_values(self.sliders + self.checkboxes, self.settings_store, current_mode.name)

    def show_sliders(self):
        self.sliders_visible = True

    def hide_sliders(self):
        self.sliders_visible = False

    def handle_prev_mode(self):
        self.manager.previous_mode()
        self.nav_x_offset = -204.0 * self.scale_factor

    def handle_next_mode(self):
        self.manager.next_mode()
        self.nav_x_offset = 204.0 * self.scale_factor

    def update_audio_source(self, source_type, init=False):
        """Switches the audio input device."""
        self.audio_source = source_type
        idx = self.audio_manager.resolve_device_index(source_type)
        
        if source_type == 'line' and idx is None and not init:
            self.notifications.append({'type': 'toast', 'msg': 'Line Device Not Found', 'expiry': pygame.time.get_ticks() + 2000})
        
        if not init:
            self.audio_manager.restart_audio(idx)
            self.notifications.append({'type': 'toast', 'msg': f'Source: {source_type.upper()}', 'expiry': pygame.time.get_ticks() + 1500})
        
        self._sync_source_button_styles()

    def _sync_source_button_styles(self):
        """Updates source button colors to reflect the active selection."""
        for i, b in enumerate(self.source_buttons):
            active = (self.audio_source == 'mic' and i == 0) or (self.audio_source == 'line' and i == 1)
            b.bg_color = (245, 250, 255, 220) if active else (20, 20, 25, 120)
            b.fg_color = (0, 0, 0) if active else (255, 255, 255)
            b.border_color = (255, 255, 255, 220)

    def update_ui_labels(self):
        """Synchronizes navigation button labels with the active visualization mode."""
        mode = self.manager.current_mode()

        self.buttons[0].label = f"< {self.manager.modes[(self.manager.active_index - 1) % len(self.manager.modes)].name}"
        self.buttons[1].label = mode.name
        self.buttons[2].label = f"{self.manager.modes[(self.manager.active_index + 1) % len(self.manager.modes)].name} >"
        self.buttons[5].label = f"< {self.manager.modes[(self.manager.active_index - 2) % len(self.manager.modes)].name}"
        self.buttons[6].label = f"{self.manager.modes[(self.manager.active_index + 2) % len(self.manager.modes)].name} >"

    def handle_event(self, event):
        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            self.last_mouse_time = pygame.time.get_ticks()

        for b in self.buttons[:3]: b.handle_event(event) # Prev, Current, Next
        for i, sb in enumerate(self.source_buttons):
            if sb.handle_event(event):
                new_type = 'mic' if i == 0 else 'line'
                if new_type != self.audio_source:
                    self.update_audio_source(new_type)

        if self.sliders_visible:
            self.buttons[4].handle_event(event) # Hide caret
            for item in (self.sliders + self.utility_buttons + self.checkboxes): item.handle_event(event) # Iterate over current sliders and checkboxes
        else:
            self.buttons[3].handle_event(event) # Show caret


    def update_animation_state(self, mouse_pos):
        # Auto-hide UI Logic: 2s inactivity hides UI unless control panel (sliders) is open
        self.ui_is_active = (pygame.time.get_ticks() - self.last_mouse_time) <= 2000 or self.sliders_visible
        pygame.mouse.set_visible(self.ui_is_active)

        # UI Animation Logic: Slide off (250) during inactivity
        if not self.ui_is_active:
            target_v_offset = 250.0 * self.scale_factor
            target_fps_h_offset = 150.0 * self.scale_factor
        else:
            target_v_offset = 0.0 if self.sliders_visible else 131.0 * self.scale_factor
            target_fps_h_offset = 0.0
            
        self.ui_offset += (target_v_offset - self.ui_offset) * 0.12
        self.fps_h_offset += (target_fps_h_offset - self.fps_h_offset) * 0.12
        self.nav_x_offset += (0.0 - self.nav_x_offset) * 0.12
        
        # Current Mode Text Pulse Logic
        pulse_factor = (math.sin(pygame.time.get_ticks() * 0.004) + 1) / 2
        grey_intensity = int(pulse_factor * 115)
        self.buttons[1].fg_color = (grey_intensity, grey_intensity, grey_intensity)

        off_v, off_h = int(self.ui_offset), int(self.nav_x_offset)
        
        # Calculate state-based vertical nudge for navigation buttons (0-6)
        max_v_view = 131.0 * self.scale_factor
        n_ratio = min(1.0, self.ui_offset / max_v_view) if max_v_view > 0 else 0
        state_nudge = int((-5 + (17 * n_ratio)) * self.scale_factor)

        # Update rect positions for all elements based on animation offset
        for i, s in enumerate(self.sliders): s.rect.top = self.orig_slider_y[i] + off_v
        for i, b in enumerate(self.buttons):
            b.rect.top = self.orig_nav_y[i] + off_v
            if i <= 6: # Nudge all navigation elements (Prev, Current, Next, Carets, Buffers)
                b.rect.top += state_nudge
            if i in [0, 1, 2, 5, 6]: b.rect.left = self.orig_nav_x[i] + off_h
            else: b.rect.left = self.orig_nav_x[i]
        for i, b in enumerate(self.source_buttons): b.rect.top = self.orig_source_y[i] + off_v + state_nudge
        for i, cb in enumerate(self.checkboxes): cb.rect.top = self.orig_checkbox_y[i] + off_v # Move checkboxes
        for i, b in enumerate(self.utility_buttons): b.rect.top = self.orig_util_y[i] + off_v

        # Update hover states
        for b in self.buttons[:3]: b.update_hover(mouse_pos)
        for sb in self.source_buttons: sb.update_hover(mouse_pos)
        if self.sliders_visible:
            self.buttons[4].update_hover(mouse_pos)
            for item in self.sliders + self.utility_buttons + self.checkboxes: item.update_hover(mouse_pos) # Iterate over current sliders and checkboxes
        else:
            self.buttons[3].update_hover(mouse_pos)

        # Dynamic UI Sync on Mode Change
        if self.manager.active_index != self.last_mode_index:
            self.last_mode_index = self.manager.active_index
            # Rebuild UI elements for the new mode
            self.refresh_ui_layout() # This will now rebuild sliders/checkboxes for the new mode

    def render(self, mouse_pos):
        off_v, off_h = int(self.ui_offset), int(self.nav_x_offset)
        max_v_view = 131.0 * self.scale_factor # Recalculate for rendering context
        n_ratio = min(1.0, self.ui_offset / max_v_view) if max_v_view > 0 else 0
        state_nudge = int((-5 + (17 * n_ratio)) * self.scale_factor)

        # Only render UI components if they are not fully slid off screen
        if off_v < int(239 * self.scale_factor) or self.fps_h_offset < int(149 * self.scale_factor):
            # --- RENDER FPS COUNTER (Upper Right) ---
            fps_text = f"FPS: {int(self.clock.get_fps())}"
            fps_surf = self.fps_font.render(fps_text, True, (225, 225, 225))
            fps_padding = int(12 * self.scale_factor)
            fps_box_w, fps_box_h = fps_surf.get_width() + fps_padding * 2, fps_surf.get_height() + fps_padding * 2
            fps_x, fps_y = self.display_manager.width - fps_box_w - int(20 * self.scale_factor) + int(self.fps_h_offset), int(20 * self.scale_factor)
            
            # Unified Aero Glass FPS Box
            br = int(6 * self.scale_factor)
            pygame.draw.rect(self.screen, (20, 20, 25, 120), (fps_x, fps_y, fps_box_w, fps_box_h), border_radius=br)
            pygame.draw.rect(self.screen, (200, 200, 200, 120), (fps_x, fps_y, fps_box_w, fps_box_h), 1, border_radius=br)
            
            # Gloss highlight for FPS box (using local SRCLPHA surface for transparency)
            fps_gloss = pygame.Surface((fps_box_w, fps_box_h // 2), pygame.SRCALPHA)
            pygame.draw.rect(fps_gloss, (255, 255, 255, 60), (0, 0, fps_box_w, fps_box_h // 2), border_top_left_radius=br, border_top_right_radius=br)
            self.screen.blit(fps_gloss, (fps_x, fps_y))

            self.screen.blit(fps_surf, (fps_x + fps_padding, fps_y + fps_padding))

            # Render UI panel
            self.screen.blit(self.ui_panel_surf, (0, self.display_manager.height - self.ui_panel_h + off_v))

            # --- RENDER VERSION STAMP ---
            v_stamp = f"v{self.version} Beta"
            v_surf = self.small_font.render(v_stamp, True, (100, 100, 120))
            v_x = int(20 * self.scale_factor)
            v_y = self.display_manager.height - self.ui_panel_h + int(10 * self.scale_factor) + off_v
            self.screen.blit(v_surf, (v_x, v_y))

            # Locked Visibility Window: Clip nav buttons to their resting horizontal area
            clip_rect = pygame.Rect(self.orig_nav_x[0], self.orig_nav_y[0] + off_v + state_nudge, int(588 * self.scale_factor), int(40 * self.scale_factor))
            self.screen.set_clip(clip_rect)
            for b_idx in [0, 1, 2, 5, 6]: self.buttons[b_idx].draw(self.screen)
            self.screen.set_clip(None)
            
            for sb in self.source_buttons: sb.draw(self.screen)

            if self.sliders_visible: self.buttons[4].draw(self.screen)
            else: self.buttons[3].draw(self.screen)

            # Render content if sliders are active or the panel is not yet fully minimized
            if self.sliders_visible or self.ui_offset < (max_v_view - (2 * self.scale_factor)):
                for b in self.utility_buttons: b.draw(self.screen)
                for s in self.sliders: s.draw(self.screen, mouse_pos)
                for cb in self.checkboxes: cb.draw(self.screen)
                render_notifications(self.screen, self.notifications, self.small_font, self.scale_factor, self.display_manager.width, self.utility_buttons, self.sliders)


def create_vignette_surface(width, height):
    """Creates a soft radial shadow surface that darkens the edges of the screen."""
    # Creating a dedicated surface for the edge shadow
    base_v = pygame.Surface((width, height), pygame.SRCALPHA)
    
    # Tightened Vignette: Reduced total depth to 60px to ensure a crystal clear center
    # and used a 0.25 power curve for a sharp, professional edge falloff.
    for i in range(0, 60, 2):
        # Rapid alpha decay to clear the center visuals untouched
        alpha = int(max(0, 140 * (1 - (i / 60)**0.25)))
        if alpha <= 0: break
        # Draw concentric borders to leave the center visuals untouched
        pygame.draw.rect(base_v, (0, 0, 0, alpha), base_v.get_rect().inflate(-i*2, -i*2), width=2, border_radius=i)
    
    return base_v


class VisualizerApp:
    """
    Cohesive application class that handles the main execution stack, 
    initialization, and state tracking.
    """
    def __init__(self):
        self.settings_path = os.path.join(ROOT_DIR, 'visualizer_settings.json')
        self.settings_store = SettingsStore(self.settings_path)

        self.modes = [
            VUMeterMode(self.settings_store.get_mode_settings(VUMeterMode.name)),
            SpectrumMode(self.settings_store.get_mode_settings(SpectrumMode.name)),
            SphericalMode(self.settings_store.get_mode_settings(SphericalMode.name)),
            OscilloscopeMode(self.settings_store.get_mode_settings(OscilloscopeMode.name)),
            WaveMachineMode(self.settings_store.get_mode_settings(WaveMachineMode.name)),
        ]
        self.manager = VisualizationManager(self.modes)
        last_mode_idx = self.settings_store.data.get('last_mode_index', 0)
        self.manager.select_mode(last_mode_idx)
        
        pygame.init()
        self.display_manager = Display_Manager(self.settings_store)
        self.screen = self.display_manager.init_display()
        pygame.font.init()
        
        self.audio_manager = Audio_Manager(chunk=1024, rate=44100, channels=2)
        
        # Pre-set source index before opening stream to avoid boot-up Mic default
        starting_source = str(self.settings_store.data.get('audio_source', 'mic')).lower()
        self.audio_manager.audio_engine.device_index = self.audio_manager.resolve_device_index(starting_source)

        self.audio_manager.audio_engine.print_detailed_device_info()
        self.audio_manager.init_audio()

        self.ui_builder = UI_Builder(self.display_manager.width, self.display_manager.height)
        self.clock = pygame.time.Clock()

        self.ui_renderer = VisualizerUI(self.screen, self.ui_builder, self.settings_store, self.manager, self.display_manager, self.clock, __version__, FPS, self.audio_manager)
        self.ui_renderer.refresh_ui_layout()
        self.running = True
        self.mouse_pos = (0, 0)
        self.audio_state = None

    def handle_events(self):
        self.mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_F11:
                    self.screen = self.display_manager.toggle_fullscreen()
                    self.ui_renderer.screen = self.screen
                    self.ui_renderer.refresh_ui_layout()
                    # Snap offsets to bypass animation on resolution change
                    if not self.ui_renderer.ui_is_active:
                        self.ui_renderer.ui_offset = 250.0 * self.ui_renderer.scale_factor
                        self.ui_renderer.fps_h_offset = 150.0 * self.ui_renderer.scale_factor
                    else:
                        self.ui_renderer.ui_offset = 0.0 if self.ui_renderer.sliders_visible else 131.0 * self.ui_renderer.scale_factor
                        self.ui_renderer.fps_h_offset = 0.0
                elif event.key == pygame.K_r: 
                    if sys.platform == 'win32':
                        try:
                            info = pygame.display.get_wm_info()
                            hwnd = info.get('window')
                            if hwnd:
                                ctypes.windll.user32.SetWindowPos(hwnd, 0, 100, 100, 0, 0, 0x0001)
                        except Exception: pass
            self.ui_renderer.handle_event(event)

    def update(self):
        if (self.ui_builder.width, self.ui_builder.height) != (self.display_manager.width, self.display_manager.height):
            self.ui_builder.update_dimensions(self.display_manager.width, self.display_manager.height)
            self.ui_renderer.refresh_ui_layout()

        self.ui_renderer.update_animation_state(self.mouse_pos)
        self.audio_state = self.audio_manager.update_audio_state(2048)

        active_modes = [self.manager.current_mode()]
        if self.manager.split_screen: 
            active_modes.append(self.manager.modes[(self.manager.active_index + 1) % len(self.manager.modes)])
        
        current_settings = {}
        for s in self.ui_renderer.sliders:
            if s.color_mode == 'hue':
                current_settings[s.internal_key] = s._hue_color_from_value(s.value)
            else:
                current_settings[s.internal_key] = s.value
        for cb in self.ui_renderer.checkboxes:
            current_settings[cb.internal_key] = cb.value
        current_settings['audio_source'] = self.ui_renderer.audio_source
        for mode in active_modes:
            mode.update_settings(current_settings)

    def render(self):
        self.screen.fill((8, 10, 18))
        self.manager.render(self.screen, self.audio_state)
        self.screen.blit(self.ui_renderer.vignette_surf, (0, 0))
        self.ui_renderer.render(self.mouse_pos)
        pygame.display.flip()

    def cleanup(self):
        self.audio_manager.close_audio()
        self.settings_store.data['last_mode_index'] = self.manager.active_index
        self.settings_store.data['audio_source'] = self.ui_renderer.audio_source
        self.display_manager.save_state()
        pygame.quit()

    def run(self):
        try:
            while self.running:
                self.handle_events()
                self.update()
                self.render()
                self.clock.tick(FPS)
        except KeyboardInterrupt:
            pass
        finally:
            self.cleanup()


def main():
    app = VisualizerApp()
    app.run()


if __name__ == '__main__':
    main()