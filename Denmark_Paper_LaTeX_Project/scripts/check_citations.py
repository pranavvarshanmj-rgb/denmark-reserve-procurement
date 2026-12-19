#!/usr/bin/env python3
"""Cross-check citations in the LaTeX sources against the reference list, and count tables/figures."""
import re, glob, sys
root = sys.argv[1] if len(sys.argv) > 1 else '.'
src = ''
for f in glob.glob(f'{root}/main.tex') + glob.glob(f'{root}/sections/**/*.tex', recursive=True) + glob.glob(f'{root}/tables/*.tex'):
    src += open(f, encoding='utf8').read() + '\n'
cited = set()
for m in re.finditer(r'\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}', src):
    cited |= {k.strip() for k in m.group(1).split(',')}
refs = open(f'{root}/references.tex', encoding='utf8').read()
listed = set(re.findall(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}', refs))
print(f'cited keys: {len(cited)}   listed references: {len(listed)}')
print('cited but not in list:', sorted(cited - listed) or 'none')
print('listed but never cited:', sorted(listed - cited) or 'none')
# tables and figures actually included
tabs = set(re.findall(r'\\(?:T|G)\{([A-Z]?\d+)\}', src))
figs = set(re.findall(r'\\pic[w]?\{([^}]+)\}', src))
print(f'table files included: {len(tabs)}   figures included: {len(figs)}')
allt = {re.sub(r'^T', '', p.split("/")[-1][:-4]) for p in glob.glob(f'{root}/tables/*.tex')}
print('table files not included:', sorted(x for x in allt if x not in tabs and x.lstrip('T') not in tabs) or 'none')
