"""diagrams.py - draws the node trees of the demo file (nodes.json) as SVG, in the look of Blender's node editor.  svg('flame',0) returns the first section."""
import json, os, html
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=json.load(open(HERE+'/nodes.json'))
W,GAP,RH,COLS=172,26,17,6                                                # node width, gap, row height, columns per row
HEAD=dict(ShaderNodeMath='#246283',ShaderNodeMapRange='#246283',ShaderNodeVectorMath='#3c3c83',ShaderNodeSeparateXYZ='#246283',ShaderNodeCombineXYZ='#246283',ShaderNodeTexNoise='#79461d',ShaderNodeEmission='#2b652b',ShaderNodeAddShader='#2b652b',ShaderNodeMix='#6e6e1d',ShaderNodeOutputMaterial='#6b2a3f',FunctionNodeRandomValue='#246283')
SOCK=dict(VALUE='#a1a1a1',VECTOR='#6363c7',RGBA='#c7c729',SHADER='#63c763',GEOMETRY='#00d6a3',BOOLEAN='#cca6d6',INT='#598c5c',MATERIAL='#eb7582',STRING='#70b2ff')
KIND={'ShaderNodeTexCoord':'Texture Coordinate','ShaderNodeTexNoise':'Noise Texture','ShaderNodeValue':'Value','ShaderNodeMix':'Mix Color'}
HIDE={'GeometryNodeSetPosition':('Selection','Offset'),'GeometryNodeStoreNamedAttribute':('Selection',),'GeometryNodeDeleteGeometry':(),'GeometryNodeMeshToCurve':('Selection',),'GeometryNodeSetMaterial':('Selection',),'GeometryNodeCurveToMesh':('Miter Scale','Miter Scale Limit'),'GeometryNodeMeshLine':('Start Location','Offset'),'ShaderNodeTexNoise':('Lacunarity','Distortion','Offset','Gain','W'),'ShaderNodeEmission':('Weight',),'NodeGroupOutput':('',),'ShaderNodeOutputMaterial':('Displacement','Thickness')}
def fmt(v):
    if isinstance(v,bool): return 'on' if v else 'off'
    if isinstance(v,(int,float)): s=f'{v:.4f}'.rstrip('0').rstrip('.'); return (s if s not in ('','-0') else '0').replace('-','−')
    if isinstance(v,list): return ', '.join(fmt(q) for q in v[:3])
    return '' if v is None else str(v)
def cut(s,n): return s if len(s)<=n else s[:n-1].rstrip()+'…'
def title(n):
    op=[e for e in n['extra'] if e not in ('OFFSET','RADIUS','RGBA','FLOAT','FLOAT_VECTOR','EDGES')]; k=KIND.get(n['type'],n['kind']); o=op[0].replace('_',' ').title() if op else ''
    if n['type']=='ShaderNodeMapRange': o='Smooth Step' if 'SMOOTHSTEP' in n['extra'] else 'Linear'
    if n['type']=='FunctionNodeRandomValue': o='Vector' if 'FLOAT_VECTOR' in n['extra'] else 'Float'
    if n['type'] in('ShaderNodeAttribute','ShaderNodeMix','GeometryNodeInputNamedAttribute'): o=''
    if n['type']=='GeometryNodeDeleteGeometry': o=n['extra'][0].title()+(', Only Edges & Faces' if 'EDGE_FACE' in n['extra'] else '')
    if n['type']=='GeometryNodeStoreNamedAttribute': o='Float, Point'
    return k+(' · '+o if o else '')+(' · Clamp' if n['clamp'] else '')
def name(n): return n['label'] or {'ShaderNodeMath':title(n).split(' · ')[-1].lower()}.get(n['type'],n['kind'])
def svg(tree,k):
    T=DATA[tree]; sec=T['sections'][k]; N=[n for n in T['nodes'] if n['section']==sec]; ALL={n['id']:n for n in T['nodes']}; IN={(l['b'],l['bi']):l for l in T['links']}; used={(l['a'],l['ao']) for l in T['links']}
    xs=sorted({n['x'] for n in N}); col={n['id']:xs.index(n['x']) for n in N}; row={i:c//COLS for i,c in col.items()}; P={}; y0=0; H=0; body=[]; wires=[]
    near=lambda l,n: l['a'] in col and row[l['a']]==row[n['id']] and col[l['a']]==col[n['id']]-1      # wires only between neighbouring columns, everything else is named
    def rows(n):
        r=[]
        for s in n['inputs']:
            l=IN.get((n['id'],s['id']))
            if s['name'] in HIDE.get(n['type'],()) and not l: continue
            if n['type'] in ('ShaderNodeSeparateXYZ','ShaderNodeOutputMaterial') and not l: continue
            r.append((s,l))
        return r
    for w in range(max(row.values())+1):
        low=y0
        for c in range(w*COLS,(w+1)*COLS):
            y=y0
            for n in sorted([n for n in N if col[n['id']]==c],key=lambda n:-n['y']):
                outs=[o for o in n['outputs'] if (n['id'],o['id']) in used]; r=rows(n); h=40+RH*len(r)+(RH*len(outs) if len(outs)>1 or n['type']=='ShaderNodeValue' else 0)+7; P[n['id']]=(((c-w*COLS)*(W+GAP)),y,h,r,outs); y+=h+14
            low=max(low,y)
        y0=low+18
    H=y0-32; ncol=min(COLS,len(xs)); width=ncol*W+(ncol-1)*GAP
    def outpos(i,o):
        x,y,h,r,outs=P[i]; many=len(outs)>1 or ALL[i]['type']=='ShaderNodeValue'; j=[q['id'] for q in outs].index(o); return x+W,(y+40+RH*(len(r)+j)+9) if many else y+13
    for n in N:
        x,y,h,r,outs=P[n['id']]; hc=HEAD.get(n['type'],'#1d725e' if n['type'].startswith('GeometryNode') and 'Input' not in n['type'] else '#83314a')
        body.append(f'<g transform="translate({x} {y})"><rect width="{W}" height="{h}" rx="5" fill="#303033" stroke="#141416"/><path d="M0 5a5 5 0 0 1 5-5h{W-10}a5 5 0 0 1 5 5v19H0z" fill="{hc}"/><text x="9" y="17" class="t">{html.escape(cut(name(n),27))}</text><text x="9" y="36" class="k">{html.escape(cut(title(n),32))}</text>')
        for j,(s,l) in enumerate(r):
            yy=40+RH*j; c=SOCK.get(s['type'],'#a1a1a1'); lab={'Value':'value'}.get(s['name'],s['name']); far=l and not near(l,n)
            if l:
                body.append(f'<circle cx="0" cy="{yy+9}" r="4" fill="{c}" stroke="#141416"/>')
                if far:
                    src=ALL[l['a']]; o=[q['name'] for q in src['outputs'] if q['id']==l['ao']]; nm=name(src) if src['type'] not in ('ShaderNodeSeparateXYZ',) else o[0].lower(); body.append(f'<text x="9" y="{yy+13}" class="f">← {html.escape(cut(nm,25))}</text>')
                else: body.append(f'<text x="9" y="{yy+13}" class="k">{html.escape(lab)}</text>')
            else:
                v=s['value']; sw=''
                if s['type']=='RGBA' and isinstance(v,list): q=[min(255,int(255*max(0,min(1,(1.055*a**(1/2.4)-.055) if a>.0031308 else 12.92*a)))) for a in v[:3]]; sw=f'<rect x="{W-9-13}" y="{yy+3}" width="13" height="12" rx="2" fill="rgb({q[0]},{q[1]},{q[2]})"/>'
                body.append(f'<text x="9" y="{yy+13}" class="k">{html.escape(lab)}</text><text x="{W-9-(18 if sw else 0)}" y="{yy+13}" class="v" text-anchor="end">{html.escape(fmt(v))}</text>{sw}')
        many=len(outs)>1 or n['type']=='ShaderNodeValue'
        for j,o in enumerate(outs):
            yy=40+RH*(len(r)+j)+9 if many else 13
            if many: body.append(f'<text x="{W-9}" y="{yy+4}" class="k" text-anchor="end">{html.escape(o["name"]+(" "+fmt(o["value"]) if o.get("value") is not None else ""))}</text>')
            body.append(f'<circle cx="{W}" cy="{yy}" r="4" fill="{SOCK.get(o["type"],"#a1a1a1")}" stroke="#141416"/>')
        body.append('</g>')
        for j,(s,l) in enumerate(r):
            if l and near(l,n):
                a=outpos(l['a'],l['ao']); b=(x,y+40+RH*j+9); so=[q for q in ALL[l['a']]['outputs'] if q['id']==l['ao']][0]; d=max(14,(b[0]-a[0])*.5); wires.append(f'<path d="M{a[0]} {a[1]}C{a[0]+d:.0f} {a[1]} {b[0]-d:.0f} {b[1]} {b[0]} {b[1]}" stroke="{SOCK.get(so["type"],"#a1a1a1")}"/>')
    return f'<svg class="nodes" viewBox="-8 -8 {width+16} {H+16}" width="{width+16}" height="{H+16}" role="img" aria-label="Node diagram"><g fill="none" stroke-width="1.6" opacity=".85">{"".join(wires)}</g>{"".join(body)}</svg>',len(N)
if __name__=='__main__':
    o='<style>body{background:#1b1b1d;margin:20px}svg{display:block;margin-bottom:40px}.t{font:600 11.5px "Avenir Next",Helvetica,sans-serif;fill:#fff}.k{font:500 10.5px "Avenir Next",Helvetica,sans-serif;fill:#c9c9cc}.v{font:600 10.5px "Avenir Next",Helvetica,sans-serif;fill:#fff}.f{font:600 10.5px "Avenir Next",Helvetica,sans-serif;fill:#f0c674}</style>'
    for t in ('flame','spark','sparks'):
        for k in range(len(DATA[t]['sections'])): s,n=svg(t,k); print(t,k,n,s[s.index('width'):s.index(' role')]); o+=s
    open(HERE+'/diagrams_test.html','w').write(o)
