"""NEXUS blue/white/navy palette and helper colors."""
from kivy.utils import get_color_from_hex

COLORS = {
    'navy':       '#0A1F44',
    'deep_navy':  '#071530',
    'blue':       '#1E6FD9',
    'bright_blue':'#3D8BF2',
    'white':      '#FFFFFF',
    'off_white':  '#F4F6FA',
    'grey':       '#8A94A6',
    'light_grey': '#DFE4EE',
    'success':    '#28A745',
    'warning':    '#F0A020',
    'danger':     '#D9363E',
    'card_bg':    '#13294B',
}

def c(name):
    return get_color_from_hex(COLORS[name])
