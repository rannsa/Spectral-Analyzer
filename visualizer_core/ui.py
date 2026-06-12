import pygame
import colorsys

class Slider:
    def __init__(self, rect, min_v, max_v, value, label, font, is_int=False, color_mode=None, help_text="", scale=1.0, internal_key=None):
        self.rect = pygame.Rect(rect)
        self.min = min_v
        self.max = max_v
        self.value = value
        self.label = label
        self.font = font
        self.scale = scale
        self.internal_key = internal_key or label
        self.handle_radius = int(8 * scale)
        self.dragging = False
        self.is_int = is_int
        self.color_mode = color_mode
        self.help_text = help_text
        self.hovering = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) or self._handle_rect().collidepoint(event.pos):
                self.dragging = True
                self._update_value_from_x(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_value_from_x(event.pos[0])
            return True
        return False

    def _update_value_from_x(self, x):
        x = max(self.rect.left, min(self.rect.right, x))
        t = float(x - self.rect.left) / float(self.rect.width)
        value = self.min + t * (self.max - self.min)
        self.value = int(value) if self.is_int else value

    def update_hover(self, mouse_pos):
        self.hovering = self._help_rect().collidepoint(mouse_pos) if self.help_text else False

    def _handle_rect(self):
        t = float(self.value - self.min) / float(self.max - self.min)
        x = int(self.rect.left + t * self.rect.width)
        return pygame.Rect(x - self.handle_radius, self.rect.centery - self.handle_radius,
                           self.handle_radius * 2, self.handle_radius * 2)

    def _help_rect(self):
        label_surf = self.font.render(self.label, True, (220, 220, 220))
        icon_size = int(16 * self.scale)
        icon_x = self.rect.left + label_surf.get_width() + int(10 * self.scale)
        icon_y = self.rect.top - icon_size - int(8 * self.scale)
        return pygame.Rect(icon_x, icon_y, icon_size, icon_size)

    def _hsv_to_rgb(self, h, s, v):
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        return (int(r * 255), int(g * 255), int(b * 255))

    def _hue_color_from_value(self, value):
        t = (value - self.min) / (self.max - self.min) if (self.max - self.min) != 0 else 0
        
        if t < 0.25:
            # Segment 1: White to Dark Gray (Saturation 0, Value 1.0 down to 0.15)
            p = t / 0.25
            return self._hsv_to_rgb(0, 0, 1.0 - (p * 0.85))
        else:
            # Segment 2: Color Spectrum (Red through to Pink, avoiding repetition)
            p = (t - 0.25) / 0.75
            return self._hsv_to_rgb(p * 0.9, 1.0, 1.0)

    def draw(self, surface, mouse_pos=None):
        if self.color_mode == 'hue':
            for x in range(self.rect.width):
                t = x / self.rect.width
                if t < 0.25:
                    # Grayscale: White to Dark Gray
                    p = t / 0.25
                    color = self._hsv_to_rgb(0, 0, 1.0 - (p * 0.85))
                else:
                    # Spectrum: Red to Pink (0.0 to 0.9 Hue)
                    p = (t - 0.25) / 0.75
                    color = self._hsv_to_rgb(p * 0.9, 1.0, 1.0)
                
                pygame.draw.line(surface, color, (self.rect.left + x, self.rect.top),
                                 (self.rect.left + x, self.rect.bottom - 1))
        else:
            pygame.draw.rect(surface, (40, 40, 40), self.rect)
            t = float(self.value - self.min) / float(self.max - self.min)
            fill_rect = pygame.Rect(self.rect.left, self.rect.top, int(t * self.rect.width), self.rect.height)
            pygame.draw.rect(surface, (90, 140, 200), fill_rect)

        hr = self._handle_rect()
        # Draw base handle
        pygame.draw.ellipse(surface, (220, 245, 255), hr)

        # Aero Glass handle gloss highlight
        gloss_surf = pygame.Surface((hr.width, hr.height), pygame.SRCALPHA)
        pygame.draw.ellipse(gloss_surf, (255, 255, 255, 180), (int(hr.width*0.2), int(hr.height*0.1), int(hr.width*0.6), int(hr.height*0.35)))
        surface.blit(gloss_surf, hr.topleft)

        pygame.draw.ellipse(surface, (40, 40, 40), hr, max(1, int(2 * self.scale)))

        label_surf = self.font.render(f"{self.label}", True, (220, 220, 220))
        surface.blit(label_surf, (self.rect.left, self.rect.top - int(20 * self.scale)))
        val_text = str(int(self.value)) if self.is_int else f"{self.value:.2f}"
        val_surf = self.font.render(val_text, True, (220, 220, 220))
        surface.blit(val_surf, (self.rect.right - val_surf.get_width(), self.rect.top - int(20 * self.scale)))

        if self.help_text:
            icon_rect = self._help_rect()
            pygame.draw.ellipse(surface, (35, 35, 35), icon_rect)
            pygame.draw.ellipse(surface, (255, 255, 255), icon_rect, 1)
            question = self.font.render("?", True, (255, 255, 255))
            qx = icon_rect.centerx - question.get_width() // 2
            qy = icon_rect.centery - question.get_height() // 2
            surface.blit(question, (qx, qy))
            if mouse_pos is not None:
                self.update_hover(mouse_pos)
            if self.hovering:
                tooltip_lines = self.help_text.split("\n")
                tooltip_width = max(self.font.size(line)[0] for line in tooltip_lines) + 14
                tooltip_height = len(tooltip_lines) * self.font.get_linesize() + 10
                tooltip_x = icon_rect.right + 10
                tooltip_y = self.rect.top - tooltip_height - 29
                tooltip_rect = pygame.Rect(tooltip_x, tooltip_y, tooltip_width, tooltip_height)
                pygame.draw.rect(surface, (18, 18, 18), tooltip_rect)
                pygame.draw.rect(surface, (220, 220, 220), tooltip_rect, 1)
                for idx, line in enumerate(tooltip_lines):
                    line_surf = self.font.render(line, True, (240, 240, 240))
                    surface.blit(line_surf, (tooltip_x + 7, tooltip_y + 5 + idx * self.font.get_linesize()))

class Button:
    def __init__(self, rect, label, font, callback, bg_color=(30, 30, 30), fg_color=(225, 225, 225), scale=1.0,
                 border_color=None, border_width=0, gloss_alpha=0, border_radius=6, hover_bg_color=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font
        self.callback = callback
        self.scale = scale
        self.bg_color = bg_color
        self.fg_color = fg_color
        self.hovered = False
        self.border_color = border_color
        self.border_width = border_width
        self.gloss_alpha = gloss_alpha
        self.border_radius = int(border_radius * scale)
        self.hover_bg_color = hover_bg_color

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.callback()
                return True
        # Handle hover state for visual feedback
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        return False

    def draw(self, surface):
        # Create a temporary surface to support per-pixel alpha on the main screen
        temp_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        
        # Calculate background color based on hover state
        if self.hovered:
            current_bg_color = self.hover_bg_color if self.hover_bg_color is not None else \
                               ((70, 70, 70, self.bg_color[3]) if len(self.bg_color) == 4 else (70, 70, 70))
        else:
            current_bg_color = self.bg_color
            
        pygame.draw.rect(temp_surf, current_bg_color, (0, 0, self.rect.width, self.rect.height), border_radius=self.border_radius)

        if self.border_width > 0 and self.border_color:
            pygame.draw.rect(temp_surf, self.border_color, (0, 0, self.rect.width, self.rect.height), self.border_width, border_radius=self.border_radius)

        # Blit the button to the main surface
        surface.blit(temp_surf, self.rect.topleft)

        # Render gloss effect directly to destination for high-contrast "pop"
        if self.gloss_alpha > 0:
            gloss_surf = pygame.Surface((self.rect.width, self.rect.height // 2), pygame.SRCALPHA)
            pygame.draw.rect(gloss_surf, (255, 255, 255, self.gloss_alpha), (0, 0, self.rect.width, self.rect.height // 2), 
                             border_top_left_radius=self.border_radius, border_top_right_radius=self.border_radius)
            surface.blit(gloss_surf, self.rect.topleft)

        label_surf = self.font.render(self.label, True, self.fg_color)
        label_pos = (self.rect.centerx - label_surf.get_width() // 2,
                     self.rect.centery - label_surf.get_height() // 2)
        surface.blit(label_surf, label_pos)

    def update_hover(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)


class Checkbox:
    def __init__(self, rect, label, font, value=False, callback=None, scale=1.0, internal_key=None, help_text=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font
        self.scale = scale
        self.value = value
        self.callback = callback
        self.hovered = False
        self.internal_key = internal_key or label
        self.help_text = help_text
        self.help_hovering = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.value = not self.value
                if self.callback:
                    self.callback(self.value)
                return True
        return False

    def update_hover(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        if self.help_text:
            self.help_hovering = self._help_rect().collidepoint(mouse_pos)

    def _help_rect(self):
        s = int(20 * self.scale)
        label_surf = self.font.render(self.label, True, (225, 225, 225))
        icon_size = int(16 * self.scale)
        icon_x = self.rect.left + s + int(10 * self.scale) + label_surf.get_width() + int(10 * self.scale)
        icon_y = self.rect.centery - icon_size // 2
        return pygame.Rect(icon_x, icon_y, icon_size, icon_size)

    def draw(self, surface, mouse_pos=None):
        s = int(20 * self.scale)
        box_rect = pygame.Rect(self.rect.left, self.rect.centery - s//2, s, s)
        pygame.draw.rect(surface, (50, 60, 70), box_rect, border_radius=int(4 * self.scale))
        pygame.draw.rect(surface, (180, 180, 200) if self.hovered else (130, 140, 160), box_rect, 2, border_radius=int(4 * self.scale))
        if self.value:
            pygame.draw.line(surface, (145, 235, 145), (box_rect.left + int(4 * self.scale), box_rect.centery), (box_rect.centerx, box_rect.bottom - int(5 * self.scale)), int(3 * self.scale))
            pygame.draw.line(surface, (145, 235, 145), (box_rect.centerx, box_rect.bottom - int(5 * self.scale)), (box_rect.right - int(4 * self.scale), box_rect.top + int(5 * self.scale)), int(3 * self.scale))
        label_surf = self.font.render(self.label, True, (225, 225, 225))
        surface.blit(label_surf, (box_rect.right + int(10 * self.scale), self.rect.centery - label_surf.get_height() // 2))

        if self.help_text:
            icon_rect = self._help_rect()
            pygame.draw.ellipse(surface, (35, 35, 35), icon_rect)
            pygame.draw.ellipse(surface, (255, 255, 255), icon_rect, 1)
            question = self.font.render("?", True, (255, 255, 255))
            qx = icon_rect.centerx - question.get_width() // 2
            qy = icon_rect.centery - question.get_height() // 2
            surface.blit(question, (qx, qy))
            if mouse_pos is not None: self.update_hover(mouse_pos)
            if self.help_hovering:
                tooltip_lines = self.help_text.split("\n")
                tooltip_width = max(self.font.size(line)[0] for line in tooltip_lines) + 14
                tooltip_height = len(tooltip_lines) * self.font.get_linesize() + 10
                tooltip_x = icon_rect.right + 10
                tooltip_y = self.rect.top - tooltip_height - 10
                tooltip_rect = pygame.Rect(tooltip_x, tooltip_y, tooltip_width, tooltip_height)
                pygame.draw.rect(surface, (18, 18, 18), tooltip_rect)
                pygame.draw.rect(surface, (220, 220, 220), tooltip_rect, 1)
                for idx, line in enumerate(tooltip_lines):
                    line_surf = self.font.render(line, True, (240, 240, 240))
                    surface.blit(line_surf, (tooltip_x + 7, tooltip_y + 5 + idx * self.font.get_linesize()))
