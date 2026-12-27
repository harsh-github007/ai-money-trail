"""Recreate the ternary rank chart in paper/simplex.tex from the case table."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((ROOT / 'results' / 'rank_grid.csv').open(encoding='utf-8')))
symbols = {
    'CoreWeave': r'\fill[ink] (0,0) circle (1.4pt);',
    'Cerebras': r'\fill[teal] (-.041,-.041) rectangle (.041,.041);',
    'OpenAI': r'\fill[rust] (0,.060)--(.054,-.039)--(-.054,-.039)--cycle;',
    'Tie': r'\draw[black,line width=.45pt] (0,0) circle (1.3pt);'
}
parts = [r'\begin{tikzpicture}[font=\footnotesize]']
for f, offset in [(2, 0), (4, 4.1)]:
    parts.append(r'\begin{scope}[xshift='+str(offset)+'cm]')
    parts.extend([r'\draw[gray!80] (0,0)--(3.4,0)--(1.7,2.9445)--cycle;',
                  r'\node at (-.07,-.17){F};\node at (3.48,-.17){M};\node at (1.7,3.14){D};',
                  r'\node at (1.7,-.36){Funding grade '+str(f)+'};'])
    group = [r for r in rows if int(r['openai_F']) == f]
    assert len(group) == 171
    for row in group:
        x = 3.4 * (int(row['w_M']) + .5 * int(row['w_D'])) / 100
        y = 2.9445 * int(row['w_D']) / 100
        key = 'Tie' if int(row['leaders_before_tiebreak']) > 1 else row['rank_1']
        parts.append(r'\begin{scope}[shift={('+f'{x:.5f},{y:.5f}'+')}]'
                     +symbols[key]+r'\end{scope}')
    parts.append(r'\end{scope}')
for name, x in zip(symbols, (.25,2.56,4.71,6.47)):
    parts.append(r'\begin{scope}[shift={('+str(x)+',-.91)}]'+symbols[name]+
                 r'\node[anchor=west] at (.025,0){'+name+r'};\end{scope}')
parts.append(r'\end{tikzpicture}')
(ROOT/'paper'/'simplex.tex').write_text('\n'.join(parts)+'\n', encoding='utf-8')
