"""export_nodes.py - reads the node trees of the demo file and writes them as data for the diagrams in the guide.  Blender -b spark_and_flame_demo.blend -P build/export_nodes.py"""
import bpy, json, os
def val(s):
    if not hasattr(s,'default_value'): return None
    v=s.default_value
    if getattr(s,'type','')=='MATERIAL': return v.name if v else None
    if isinstance(v,(float,int,bool,str)): return round(v,5) if isinstance(v,float) else v
    try: return [round(float(q),4) for q in v]
    except Exception: return None
def dump(t):
    N=[]; idx={}
    for n in t.nodes:
        if n.bl_idname=='NodeFrame': continue
        idx[n.name]=len(N); x,y=n.location; f=n.parent
        while f: x+=f.location.x; y+=f.location.y; f=f.parent
        extra=[getattr(n,a) for a in ('operation','interpolation_type','data_type','domain','mode','attribute_name') if hasattr(n,a)]
        N.append(dict(id=n.name,type=n.bl_idname,kind=n.bl_label,label=n.label,section=n.parent.label if n.parent else '',x=round(x),y=round(y),extra=[str(e) for e in extra if e not in ('',None)],clamp=bool(getattr(n,'use_clamp',False)),inputs=[dict(name=s.name,type=s.type,value=val(s),id=s.identifier) for s in n.inputs if s.enabled and not s.hide],outputs=[dict(name=s.name,type=s.type,id=s.identifier,value=val(s) if n.bl_idname=='ShaderNodeValue' else None) for s in n.outputs if s.enabled and not s.hide]))
    return dict(nodes=N,links=[dict(a=l.from_node.name,ao=l.from_socket.identifier,b=l.to_node.name,bi=l.to_socket.identifier) for l in t.links],sections=[f.label for f in sorted([n for n in t.nodes if n.bl_idname=='NodeFrame'],key=lambda f:-f.location.y)])
out=dict(flame=dump(bpy.data.materials['Butane flame'].node_tree),spark=dump(bpy.data.materials['Hot spark'].node_tree),sparks=dump(bpy.data.node_groups['Flint sparks']),burst=dump(bpy.data.node_groups['Strike burst'])); g=bpy.data.node_groups['Flint sparks']; out['inputs']=[dict(name=s.name,type=s.socket_type,value=val(s) if hasattr(s,'default_value') else None) for s in g.interface.items_tree if s.in_out=='INPUT']
m=bpy.data.objects['Flying sparks'].modifiers[0]; json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+'/nodes.json','w'),indent=0); print('NODES',{k:(len(v['nodes']),len(v['links'])) for k,v in out.items() if isinstance(v,dict)},out['sparks']['sections'])
