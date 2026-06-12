class RemoteControlServer:
    def __init__(self):
        self.enabled = False
        self.state = {}

    def start(self):
        # Placeholder for future phone remote integration.
        # In a future version, this could launch a lightweight HTTP or WebSocket server,
        # expose mode selection, settings, and receive control updates from mobile clients.
        self.enabled = True

    def stop(self):
        self.enabled = False

    def update_state(self, key, value):
        self.state[key] = value

    def get_state(self):
        return self.state.copy()
