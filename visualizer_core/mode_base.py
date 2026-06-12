class VisualizationMode:
    name = 'base'
    default_settings = {}

    def __init__(self, settings=None):
        self.settings = self.default_settings.copy()
        if settings:
            self.settings.update(settings)

    def render(self, surface, audio_state, bounds):
        raise NotImplementedError('VisualizationMode subclasses must implement render()')

    def update_settings(self, settings):
        self.settings.update(settings)

    def get_settings(self):
        return self.settings
