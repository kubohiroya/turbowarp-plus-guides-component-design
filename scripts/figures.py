"""story/lessons/figures の説明図を書き出し、台本の代替テキストと見出しをそろえる。

    python3 scripts/figures.py
"""
import json
from pathlib import Path
from course_figures import FIGURES

lessons = Path(__file__).resolve().parents[1] / 'story/lessons'
(lessons / 'figures').mkdir(exist_ok=True)
for ident, (anchor, caption, alt, svg) in FIGURES.items():
    (lessons / f'figures/{ident}.svg').write_text(svg)
    path = lessons / f'{ident}.k4.yml'
    book = json.loads(path.read_text())
    asset = 'figure_' + ident.replace('-', '_')
    book['assets'][asset] = dict(kind='image', file=f'figures/{ident}.svg', delivery='embedded', loading='eager', retention='story')
    says = [v for scene in book['scenes'].values() for row in scene for k, v in row.items() if k.endswith('.say') and v.get('anchor') == anchor]
    assert len(says) == 1, (ident, anchor)
    says[0]['figure'] = dict(asset=asset, alt=alt, caption=caption)
    path.write_text(json.dumps(book, ensure_ascii=False, indent=2) + '\n')
print(len(FIGURES), 'figures')
