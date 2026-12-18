"""NEXUS modern blue/white/light-blue palette matching reference UI."""
from kivy.utils import get_color_from_hex

COLORS = {
    'navy':        '#0D3B8C',
    'deep_navy':   '#082A66',
    'blue':        '#1E6FD9',
    'bright_blue': '#2CA8FF',
    'sky':         '#5CC2FF',
    'light_blue':  '#8FD6FF',
    'white':       '#FFFFFF',
    'off_white':   '#F2F7FD',
    'card_bg':     '#FFFFFF',
    'card_blue':   '#E8F3FF',
    'grey':        '#7A8AA0',
    'light_grey':  '#DCE6F2',
    'text_dark':   '#14315C',
    'success':     '#2ECC71',
    'warning':     '#F5A623',
    'danger':      '#E74C3C',
    'pill':        '#2CA8FF',
}

def c(name):
    return get_color_from_hex(COLORS[name])
