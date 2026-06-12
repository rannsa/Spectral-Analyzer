import json
import os

class SettingsStore:
    def __init__(self, path='visualizer_settings.json'):
        self.path = path
        self.data = {}
        self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, 'r', encoding='utf-8') as handle:
                    self.data = json.load(handle)
            except Exception:
                self.data = {}
        else:
            self.data = {}

    def save(self):
        try:
            with open(self.path, 'w', encoding='utf-8') as handle:
                json.dump(self.data, handle, indent=2)
        except Exception:
            pass

    def get_mode_settings(self, mode_name):
        return self.data.get(mode_name, {})

    def set_mode_settings(self, mode_name, settings):
        self.data[mode_name] = settings
        self.save()
