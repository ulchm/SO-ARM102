import json,struct,zipfile,uuid,os,sys,glob
S=sys.argv[1]; SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','camera-mount',''); OUT=sys.argv[2]
cfg=json.load(open(S+'/base_project_settings.config'))
# --- resolve the user's PIF preset through its system parents
pif=json.load(open(os.path.expanduser('~/.config/OrcaSlicer/user/default/process/ELDIO - PIF.json')))
full=dict(pif); full.update({'enable_support':'0','support_threshold_angle':'30','support_on_build_plate_only':'0'})
olddiff=cfg['different_settings_to_system'][0].split(';')
skip={'type','name','from','inherits','setting_id','instantiation','version','compatible_printers','print_settings_id','is_custom_defined','print_extruder_id','print_extruder_variant','description','compatible_printers_condition'}
changed={}
for k,v in full.items():
    if k in skip or k not in cfg: continue
    new=v
    if isinstance(cfg[k],list) and not isinstance(v,list): new=[v]*len(cfg[k])
    if isinstance(v,list) and not isinstance(cfg[k],list): new=v[0]
    if cfg[k]!=new: changed[k]=(cfg[k],new); cfg[k]=new
print('process values reset from the old project to PIF:'); [print('  ',k,a,'->',b) for k,(a,b) in changed.items()]
diff=[k for k in olddiff if k in pif]
d=cfg['different_settings_to_system']; d[0]=';'.join(diff); cfg['different_settings_to_system']=d
cfg['print_settings_id']='ELDIO - PIF'
def stl(f):
    b=open(SRC+f,'rb').read(); n=struct.unpack('<I',b[80:84])[0]; idx={};V=[];T=[]
    for i in range(n):
        v=struct.unpack('<9f',b[96+50*i:132+50*i]); t=[]
        for j in range(3):
            p=tuple(round(c,5) for c in v[3*j:3*j+3])
            if p not in idx: idx[p]=len(V); V.append(p)
            t.append(idx[p])
        if len(set(t))==3: T.append(t)
    return V,T
parts=[('Camera tray','camera-tray.stl',1,(150,125)),('Camera clamp','camera-clamp.stl',1,(150,175)),('Camera plate','camera-plate.stl',2,(150,110)),('Camera arm','camera-arm.stl',2,(150,175))]
names={1:'1 Shrink test - tray + clamp',2:'2 Camera plate + arm'}
U=lambda: str(uuid.uuid4())
H='<?xml version="1.0" encoding="UTF-8"?>\n'; NS='<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
res='';build='';rels='';ms='';plates={1:'',2:''}
z=zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED)
for i,(n,f,pl,(x,y)) in enumerate(parts):
    mid,oid=2*i+1,2*i+2; V,T=stl(f); path=f'/3D/Objects/{n}_{i+1}.model'
    xs=[p[0] for p in V]; ys=[p[1] for p in V]; print(n,'triangles',len(T),'size %.2f x %.2f'%(max(xs)-min(xs),max(ys)-min(ys)))
    z.writestr(path[1:],H+NS+' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'+f'  <object id="{mid}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n'+''.join(f'     <vertex x="{a}" y="{b}" z="{c}"/>\n' for a,b,c in V)+'    </vertices>\n    <triangles>\n'+''.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a,b,c in T)+'    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n')
    res+=f'  <object id="{oid}" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="{path}" objectid="{mid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n'
    build+=f'  <item objectid="{oid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {x+360*(pl-1)} {y} 0" printable="1"/>\n'
    rels+=f' <Relationship Target="{path}" Id="rel-{i+1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
    ms+=f'  <object id="{oid}">\n    <metadata key="name" value="{n}"/>\n    <metadata key="extruder" value="1"/>\n    <part id="{mid}" subtype="normal_part">\n      <metadata key="name" value="{n}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="source_file" value="{f}"/>\n      <metadata key="source_object_id" value="0"/>\n      <metadata key="source_volume_id" value="0"/>\n      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n  </object>\n'
    plates[pl]+=f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{100+i}"/>\n    </model_instance>\n'
for pl in plates: ms+=f'  <plate>\n    <metadata key="plater_id" value="{pl}"/>\n    <metadata key="plater_name" value="{names[pl]}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n    <metadata key="filament_maps" value="1"/>\n{plates[pl]}  </plate>\n'
z.writestr('3D/3dmodel.model',H+NS+' <metadata name="Application">BambuStudio-02.08.01.55</metadata>\n <metadata name="OrcaSlicer">2.5.1</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">robo-arm-dove</metadata>\n <resources>\n'+res+' </resources>\n <build p:UUID="'+U()+'">\n'+build+' </build>\n</model>\n')
z.writestr('3D/_rels/3dmodel.model.rels',H+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'+rels+'</Relationships>')
z.writestr('_rels/.rels',H+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>')
z.writestr('[Content_Types].xml',H+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>')
z.writestr('Metadata/project_settings.config',json.dumps(cfg,indent=4,ensure_ascii=False))
z.writestr('Metadata/model_settings.config',H+'<config>\n'+ms+'</config>\n')
z.close()
