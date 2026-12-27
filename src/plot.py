"""Draw the README chart from the grid summary with no third-party packages."""
import csv
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with (root / "results" / "rank_frequencies.csv").open(encoding="utf-8") as f:
    rows = {r["company"]:r for r in csv.DictReader(f) if r["openai_F"]=="pooled"}
parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 930 362" role="img" aria-labelledby="t desc">',
         '<title id="t">The most exposed firm depends on how ties are counted</title>',
         '<desc id="desc">Cerebras leads by the ordered tie rule. With ties split equally, CoreWeave leads. The counts come from 855 model specifications.</desc>',
         '<rect width="930" height="362" fill="#f7f8f6"/>',
         '<g font-family="Arial,Helvetica,sans-serif" fill="#16384b">']

def text(x,y,label,size=17,bold=400):
    parts.append(f'<text x="{x}" y="{y}" font-weight="{bold}" font-size="{size}">{label}</text>')

text(34,41,"Who ranks first across 855 model specifications?",26,700)
text(34,72,"The leading pair changes order when tied companies share first place.",17)
for col,(field,label) in enumerate([("first_after_tiebreak","Fixed tie rule"),("split_first","Equal credit for ties")]):
    x=182+col*365
    text(x,120,label,16,700)
    for i,(name,color) in enumerate([("CoreWeave","#19526b"),("Cerebras","#0b7869"),("OpenAI","#a04729")]):
        y=141+i*52
        n=float(rows[name][field])
        if col==0:
            text(34,y+20,name,18,600)
        parts.append(f'<rect x="{x}" y="{y}" width="{n*.68:.2f}" height="25" fill="{color}"/>')
        text(x+10+n*.68,y+19,f'{n:.1f}' if col else f'{n:.0f}',16)
parts.append('<path d="M34 302H896" stroke="#a9bcc3"/>')
text(34,334,"171 weighting schemes × 5 funding assumptions for OpenAI. Counts describe model choices, not odds.",15)
parts.append('</g></svg>')
(root / 'results' / 'leaders.svg').write_text("\n".join(parts)+"\n",encoding="utf-8")
