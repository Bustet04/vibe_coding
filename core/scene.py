class Scene:
    def __init__(self, game):
        self.game = game

    def enter(self):       # bei Push
        pass

    def exit(self):        # bei Pop/Wechsel
        pass

    def handle_event(self, e):
        pass

    def update(self, dt):
        pass

    def draw(self, screen):
        pass
