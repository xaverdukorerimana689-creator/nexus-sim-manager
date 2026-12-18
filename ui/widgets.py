"""Shared modern UI helpers matching the reference screenshots."""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle
from core.theme import c


def card(orient='vertical', **kw):
    b = BoxLayout(orientation=orient,
                  padding=dp(14), spacing=dp(8), **kw)
    with b.canvas.before:
        b._bg_color = Color(*c('card_bg'))
        b._bg_rect = RoundedRectangle(pos=b.pos, size=b.size,
                                      radius=[dp(16), dp(16), dp(16), dp(16)])
    def _upd(inst, val):
        b._bg_rect.pos = inst.pos
        b._bg_rect.size = inst.size
    b.bind(pos=_upd, size=_upd)
    return b


def primary_button(text, on_press, **kw):
    btn = Button(text=text, size_hint_y=None, height=dp(48),
                 background_normal='', background_color=c('blue'),
                 color=c('white'), bold=True,
                 background_down='', background_disabled_normal='', **kw)
    btn.bind(on_press=on_press)
    return btn


def pill_button(text, on_press, **kw):
    btn = Button(text=text, size_hint_y=None, height=dp(44),
                 background_normal='', background_color=c('pill'),
                 color=c('white'), bold=True,
                 background_down='', **kw)
    btn.bind(on_press=on_press)
    return btn


def danger_button(text, on_press, **kw):
    btn = Button(text=text, size_hint_y=None, height=dp(48),
                 background_normal='', background_color=c('danger'),
                 color=c('white'), bold=True, **kw)
    btn.bind(on_press=on_press)
    return btn


def ghost_button(text, on_press, **kw):
    btn = Button(text=text, size_hint_y=None, height=dp(42),
                 background_normal='', background_color=(0, 0, 0, 0),
                 color=c('bright_blue'), bold=True, **kw)
    btn.bind(on_press=on_press)
    return btn


def title_label(text, size=20, color='text_dark'):
    return Label(text=text, font_size=dp(size), bold=True,
                 color=c(color), size_hint_y=None, height=dp(size + 12))


def white_title_label(text, size=20):
    return Label(text=text, font_size=dp(size), bold=True,
                 color=c('white'), size_hint_y=None, height=dp(size + 12))


def body_label(text, size=13, color='text_dark'):
    return Label(text=text, font_size=dp(size), color=c(color),
                 size_hint_y=None, height=dp(size + 10))


def input_field(hint, password=False):
    """Rounded light-blue pill input matching the registration form reference."""
    ti = TextInput(
        hint_text=hint, password=password, multiline=False,
        size_hint_y=None, height=dp(48),
        background_normal='', background_active='', background_color=c('sky'),
        foreground_color=c('white'),
        cursor_color=c('white'),
        hint_text_color=c('white'),
        padding=[dp(18), dp(12), dp(18), dp(12)],
        font_size=dp(14)
    )
    with ti.canvas.before:
        ti._bg_color = Color(*c('sky'))
        ti._bg_rect = RoundedRectangle(pos=ti.pos, size=ti.size, radius=[dp(14)])
    def _upd(inst, val):
        ti._bg_rect.pos = inst.pos
        ti._bg_rect.size = inst.size
    ti.bind(pos=_upd, size=_upd)
    return ti


def confirm_dialog(title, message, on_confirm):
    content = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(10))
    content.add_widget(Label(text=message, halign='center', valign='middle',
                             color=c('text_dark')))
    row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
    popup = Popup(title=title, content=content, size_hint=(0.85, 0.4),
                  title_color=c('white'), separator_color=c('blue'),
                  background_color=(0, 0, 0, 0.6))
    def _no(*a):
        popup.dismiss()
    def _yes(*a):
        popup.dismiss()
        on_confirm()
    row.add_widget(Button(text='Cancel', on_press=_no, background_normal='',
                          background_color=c('grey'), color=c('white')))
    row.add_widget(Button(text='Confirm', on_press=_yes, background_normal='',
                          background_color=c('danger'), color=c('white')))
    content.add_widget(row)
    popup.open()
    return popup
