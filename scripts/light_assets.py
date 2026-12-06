"""Build the daylight editions from the same SVGs, preserving geometry and data."""
from pathlib import Path
import re

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
COLORS = {
    '#151e37':'#eff5f7', '#1d2944':'#e6eff2', '#eff3ff':'#142d3b',
    '#f3f4ff':'#173341', '#b5c2df':'#425c68', '#d6e9ff':'#183d50',
    '#86dbed':'#006c80', '#2a3653':'#dbe5e9', '#3d4c66':'#b4c6ce',
    '#5663ad':'#94bad1', '#8089df':'#6891b4', '#aaa9fc':'#476d99',
    '#c9d2ff':'#334d79', '#9b91e2':'#7364ae', '#a699f3':'#7965b4',
    '#ffc38a':'#bd742f', '#76cda9':'#44866a', '#749af0':'#547bae',
    '#77cfdd':'#117d8c', '#69b9d5':'#238798', '#58a3c4':'#338ca0',
    '#5089ad':'#4693a4', '#48759e':'#5a9bac', '#19223a':'#ffffff',
}

def refresh():
    folder = ASSETS / 'light'
    folder.mkdir(exist_ok=True)
    for stem in ('intro', 'backend', 'python', 'javascript', 'statistics', 'languages', 'weekdays', 'snake', 'trend'):
        source = ASSETS / f'{stem}.svg'
        svg = re.sub(r'#[a-fA-F0-9]{6}\b', lambda m: COLORS.get(m[0].lower(), m[0]), source.read_text())
        (folder / source.name).write_text(svg)

if __name__ == '__main__':
    refresh()
