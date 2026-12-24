#!/usr/bin/env python3
"""ROCKET HITECH packs: put pack N's loops into a ROCKET HITECH checkout as its firmware's built-in bank.
    python3 make_pack.py N FW_DIR      (FW_DIR: a checkout of github.com/AntonRZH/rocket-hitech, branch loaf)
The loops come from the owner's own records, for his own FM-1: this repository is private, and the packages it builds
are not to be published."""
import json, os, shutil, sys
from pathlib import Path
here = Path(__file__).resolve().parent
n, fw = int(sys.argv[1]), Path(sys.argv[2])
pack = next(p for p in json.load(open(here / 'packs.json'))['packs'] if p['pack'] == n)
(fw / 'breaks' / 'packs').mkdir(exist_ok=True)
lines = []
for l in pack['loops']:
    if l['file'].startswith('packs/'):
        shutil.copy(here / 'loops' / os.path.basename(l['file']), fw / 'breaks' / l['file'])
    bars = l.get('bars', 2)
    lines.append(f"*=  {l['file']}".ljust(48) + f"{l['bpm']:<8}{bars:<6}{bars:<4}{l['name']}")
cat = fw / 'breaks' / 'breaks.txt'
old = [('-' + s[1:] if s.startswith('*') else s) for s in cat.read_text().split('\n')]
head = [f"# ROCKET HITECH PACK {n}: {pack['title']} (built by rocket-hitech-packs)"] + lines + ['#']
cat.write_text('\n'.join(head + old))
title = f"P{n:02d} {pack['title']}"[:20]
(fw / 'app' / 'loaf_version.h').write_text(f'#define LOAF_VERSION "{title}"\n')
print(title); print('\n'.join(lines))
