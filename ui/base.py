from kivy.uix.screenmanager import Screen
from core.theme import c
from kivy.graphics import Color, Rectangle


class BaseScreen(Screen):
    """Base screen with navy background + app reference shortcut."""

    def __init__(self, **kw):
        super().__init__(**kw)
        with self.canvas.before:
            self._bg_color = Color(*c('navy'))
            self._bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update, size=self._update)

    def _update(self, *a):
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size

    @property
    def app(self):
        from kivy.app import App
        return App.get_running_app()
