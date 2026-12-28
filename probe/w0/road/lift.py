# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0f (plans/35): what moros' road, tunnel and bridge routines need, and a trial package of just that.
usage: lift.py <moros lib folder> [<out: a folder with src/ and tests/>  cave water road_plane]"""
import re,sys,glob
L=sys.argv[1]; defs={}; 
for f in glob.glob(L+'/hex_editor/src/*.loft')+glob.glob(L+'/hex_voxel/src/*.loft'):
    t=open(f).read().split('\n'); i=0
    while i<len(t):
        m=re.match(r'(pub )?(fn|struct|const|enum) (\w+)',t[i])
        if m:
            j=i
            if m[2]=='const': 
                while not t[j].rstrip().split('//')[0].rstrip().endswith(';'): j+=1
            else:
                while not (t[j].startswith('}') or (j==i and t[j].rstrip().endswith('}'))): j+=1
            body='\n'.join(re.sub(r'//.*','',x) for x in t[i:j+1]); defs.setdefault(m[3],(f.split('/')[-3]+'/'+f.split('/')[-1],m[2],body)); i=j
        i+=1
def close(roots):
    seen={};Q=list(roots)
    while Q:
        n=Q.pop()
        if n in seen or n not in defs: continue
        seen[n]=defs[n]
        # do not go into the store: it is a boundary
        if defs[n][0].startswith('hex_voxel'): continue
        for w in set(re.findall(r'\w+',defs[n][2])): 
            if w in defs and w not in seen: Q.append(w)
    return seen
for name,roots in (('road_lay (all)',['road_lay','caved_h','spanned_h','shelf_head']),('road_span',['road_span']),('road_cave',['road_cave']),('cave_at',['cave_at']),('slope_settle',['slope_settle']),('road_balance',['road_balance'])):
    c=close(roots); ed={k:v for k,v in c.items() if v[0].startswith('hex_editor')}; vo=[k for k,v in c.items() if v[0].startswith('hex_voxel')]
    print(name,len(ed),'items',sum(sum(1 for x in v[2].split('\n') if x.strip()) for v in ed.values()),'code lines; store:',len(vo))
    if 'all' in name: print('  own:',', '.join(sorted(f"{k}" for k in ed))); print('  store:',', '.join(sorted(vo)))
if len(sys.argv)>2:
    out=sys.argv[2]; import os
    roots=set()
    for t in sys.argv[3:]:
        src=open(f'{L}/hex_editor/tests/{t}.loft').read(); roots|=set(re.findall(r'\w+',re.sub(r'//.*','',src)))
        open(f'{out}/tests/{t}.loft','w').write(src.replace('use hex_editor;','use hex_road::*;').replace('use hex_editor::*;','use hex_road::*;').replace('hex_editor::','hex_road::'))
    c=close(roots); ed=[(k,v) for k,v in c.items() if v[0].startswith('hex_editor')]
    files={}
    order=[]
    for f in sorted(glob.glob(L+'/hex_editor/src/*.loft')):
        for m in re.finditer(r'^(?:pub )?(?:fn|struct|const|enum) (\w+)',open(f).read(),re.M):
            if m[1] in dict(ed) and m[1] not in order: order.append(m[1])
    body='\n\n'.join(('' if c[k][2].startswith('pub ') else 'pub ')+c[k][2] for k in order).replace('hex_editor::','')
    open(out+'/src/hex_road.loft','w').write('use hex_grid::*;\nuse hex_voxel::*;\nuse hex_field;\n\n'+body+'\n')
    print(len(order),'items lifted for the tests;',len([x for x in body.split('\n') if x.strip()]),'lines')
    print(sorted(k for k in order if k not in close(['road_lay','caved_h','spanned_h','shelf_head'])))
