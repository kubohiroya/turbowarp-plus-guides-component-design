"""会話に入れる説明図を、紙芝居の図版ビューアーが受け付ける静的SVGで描く小さな部品。

ビューアーは style 要素、スクリプト、外部参照、url() を拒否するため、矢印の先端も図形で描く。
"""
from html import escape
from math import atan2, cos, sin

INK, MUTE, LINE, PAPER = '#183447', '#50636f', '#9fb2c1', '#f6f9fc'
BLUE, GREEN, AMBER, RED, GRAY = '#2057a0', '#09695c', '#9a4a00', '#b3261e', '#5d6b76'
TINT = {BLUE: '#dce9f9', GREEN: '#d8efe6', AMBER: '#fde9cf', RED: '#fbe0dd', GRAY: '#e9eef2', INK: '#ffffff'}


class Fig:
    def __init__(self, height, title, width=480):
        self.w, self.h, self.title, self.out = width, height, title, []
        self.t(16, 27, title, 18, INK, 'start', True)

    def t(self, x, y, text, size=15, color=INK, anchor='middle', bold=False):
        self.out.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}" text-anchor="{anchor}"'
                        + (' font-weight="700"' if bold else '') + f'>{escape(str(text))}</text>')
        return self

    def rect(self, x, y, w, h, fill='#fff', stroke=LINE, r=6, dash=False, sw=1.5):
        self.out.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
                        + (' stroke-dasharray="5 4"' if dash else '') + '/>')
        return self

    def box(self, x, y, w, h, text, color=BLUE, size=15, dash=False, solid=False, bold=False):
        """text は文字列または行のリスト。枠の中央に置く。"""
        self.rect(x, y, w, h, color if solid else TINT[color], color, dash=dash)
        if text == '': return self
        rows = [text] if isinstance(text, (str, int)) else text
        gap = size * 1.35
        top = y + h / 2 - gap * (len(rows) - 1) / 2 + size * .36
        for i, row in enumerate(rows):
            self.t(x + w / 2, top + i * gap, row, size, '#fff' if solid else INK, 'middle', bold or solid)
        return self

    def line(self, *pts, color=MUTE, dash=False, sw=2):
        d = 'M' + ' L'.join(f'{x:g} {y:g}' for x, y in pts)
        self.out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"' + (' stroke-dasharray="5 4"' if dash else '') + '/>')
        return self

    def arrow(self, *pts, color=MUTE, dash=False, sw=2):
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        a = atan2(by - ay, bx - ax)
        self.line(*pts[:-1], (bx - 7 * cos(a), by - 7 * sin(a)), color=color, dash=dash, sw=sw)
        p = [(bx, by)] + [(bx - 10 * cos(a + s), by - 10 * sin(a + s)) for s in (.45, -.45)]
        self.out.append('<path d="M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + f' Z" fill="{color}"/>')
        return self

    def dot(self, x, y, r, text='', color=BLUE, solid=False, size=16, dash=False):
        self.out.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{color if solid else TINT[color]}" stroke="{color}" stroke-width="2"'
                        + (' stroke-dasharray="4 3"' if dash else '') + '/>')
        if text != '':
            self.t(x, y + size * .36, text, size, '#fff' if solid else INK, 'middle', True)
        return self

    def cells(self, x, y, values, w=44, h=38, first=None, color=None, size=17):
        """値を並べた列。first を指定すると、その番号から位置番号を上に添える。color は {添字: 色}。"""
        for i, v in enumerate(values):
            c = (color or {}).get(i)
            self.rect(x + i * w, y, w, h, TINT[c] if c else '#fff', c or LINE, 0, sw=2 if c else 1.5)
            self.t(x + i * w + w / 2, y + h / 2 + size * .36, v, size, INK, 'middle', bool(c))
            if first is not None:
                self.t(x + i * w + w / 2, y - 6, first + i, 12, MUTE)
        return self

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'font-family="sans-serif"><rect width="{self.w}" height="{self.h}" rx="12" fill="{PAPER}"/>'
                + ''.join(self.out) + '</svg>\n')
