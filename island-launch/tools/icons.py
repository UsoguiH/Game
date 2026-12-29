#!/usr/bin/env python3
"""lucide icon nodes -> js/icons.js  (ISC licence).  python3 icons.py icon-nodes.json name:lucide ..."""
import json,sys
D=json.load(open(sys.argv[1])); o={}
def p(t,a):
    g=lambda k:float(a.get(k,0))
    if t=='path': return a['d']
    if t=='line': return f"M{a['x1']} {a['y1']}L{a['x2']} {a['y2']}"
    if t=='circle': x,y,r=g('cx'),g('cy'),g('r'); return f"M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0"
    if t=='rect':
        x,y,w,h,r=g('x'),g('y'),g('width'),g('height'),float(a.get('rx',a.get('ry',0)))
        return f"M{x+r} {y}h{w-2*r}a{r} {r} 0 0 1 {r} {r}v{h-2*r}a{r} {r} 0 0 1 {-r} {r}h{2*r-w}a{r} {r} 0 0 1 {-r} {-r}v{2*r-h}a{r} {r} 0 0 1 {r} {-r}z"
    if t in('polyline','polygon'): v=a['points'].replace(',',' ').split(); return 'M'+'L'.join(f'{v[i]} {v[i+1]}' for i in range(0,len(v),2))+('z' if t=='polygon' else '')
    raise SystemExit(t)
for s in sys.argv[2:]:
    n,l=s.split(':'); o[n]=[p(t,a) for t,a in D[l]]
print('// Icon outlines on a 24 grid, from Lucide (ISC licence).\nexport const ICONS = '+json.dumps(o).replace('], ','],\n  ')+';')
