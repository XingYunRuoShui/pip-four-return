"""Original compact controller. Rebuild using Blender in background with factory defaults."""
import bpy as b, math as m, sys
from mathutils import Vector
from pathlib import Path
from math import sin, cos, pi, atan2, radians, sqrt
BASE=Path(__file__).resolve().parent
DEST=BASE.parent/'rebuild'
for name in ('01_project','04_render/shot01','07_output','08_preview'):
    (DEST/name).mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.name='PIP 04   /   01   ·   Lift and lock'
S.unit_settings.system='METRIC';S.unit_settings.scale_length=.021
def layer(name):
    global L
    L=b.data.collections.new(name);S.collection.children.link(L)
    return L
def add(obj,p=None,xyz=(0,0,0)):
    L.objects.link(obj);obj.parent=p;obj.location=xyz
    return obj
def ctrl(name,xyz,p=None,size=.24):
    obj=add(b.data.objects.new(name,None),p,xyz)
    obj.empty_display_type='CIRCLE';obj.empty_display_size=size
    return obj
def rgb(s):
    def c(x):
        a=int(x,16)/255
        return ((a+.055)/1.055)**2.4 if a>.04045 else a/12.92
    return tuple(c(s[k:k+2]) for k in (0,2,4))+(1.,)
def surface(name,hexcode,rough=.34,metal=0,coat=.0,grain=0,emit=0):
    mat=b.data.materials.new(name);mat.diffuse_color=rgb(hexcode);mat.use_nodes=True
    nt=mat.node_tree;bs=nt.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=rgb(hexcode)
    bs.inputs["Metallic"].default_value=metal;bs.inputs["Roughness"].default_value=rough
    bs.inputs['Coat Weight'].default_value=coat;bs.inputs['Coat Roughness'].default_value=.23
    if grain:
        pos=nt.nodes.new('ShaderNodeTexCoord');pos.location=(-815,10)
        tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=grain
        tex.inputs['Detail'].default_value=2;tex.inputs['Roughness'].default_value=.5;tex.location=(-602,10)
        bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.31
        bump.inputs['Distance'].default_value=.004;bump.location=(-310,10)
        nt.links.new(pos.outputs['Object'],tex.inputs['Vector']);nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    if emit:
        bs.inputs['Emission Color'].default_value=rgb(hexcode);bs.inputs['Emission Strength'].default_value=emit
    return mat
bone=surface('Porcelain   /   warm moulded PC','F3EDDA',.37,0,.09,134)
putty=surface('Warm stone   /   inlay','D3CCB8',.35,0,.08,140)
rust=surface('Mandarin   /   soft touch','FF4611',.44,0,.085,154)
spice=surface('Paprika  /  underside','BB2B0C',.36,0,.1,110)
teal=surface('Petrol   /   graphite','143A42',.31,.08,.15,110)
rub=surface('Graphite   /   rubber','15252B',.46,0,0,112)
blind=surface('Deep shadow   /   wells','060C11',.38)
ink=surface('Marking   /   blue-black','15333B',.37)
pearl=surface('Offwhite   /   pad print','FFFCEE',.33)
metal=surface('Satin aluminium','CAD4CF',.24,.87,.15)
brass=surface('Precision copper','E9AE61',.23,.78,.18)
gun=surface('Machined gunmetal','3E5057',.27,.74)
mist=surface('Sea glass','78CAB5',.29,.05,.23)
led=surface('Light pipe  /  amber','FF8831',.23,.05,.12,0,3.5)
floor=surface('Sweep   /   mineral green','364679',.51,0)
def mesh(name,verts,faces,mat,p=None,xyz=(0,0,0),smooth=True):
    data=b.data.meshes.new(name)
    data.from_pydata(verts,[],faces);data.update()
    data.materials.append(mat)
    obj=add(b.data.objects.new(name,data),p,xyz)
    if smooth:
        for f in data.polygons:f.use_smooth=len(f.vertices)==4
    return obj
def loft(name,profiles,mat,p=None,xyz=(0,0,0),close=False):
    n=len(profiles[0]);count=len(profiles)
    vs=[v for row in profiles for v in row]
    fs=[]
    if not close:fs.append(tuple(reversed(range(n))))
    for r in range(count if close else count-1):
        j=r*n;k=(r+1)%count*n
        fs.extend((j+i,j+(i+1)%n,k+(i+1)%n,k+i) for i in range(n))
    if not close:fs.append(tuple(range((count-1)*n,count*n)))
    return mesh(name,vs,fs,mat,p,xyz)
def turn(name,p,xyz,profile,mat,n=96,closed=False):
    return loft(name,[[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for i in range(n)]for r,z in profile],mat,p,xyz,closed)
def fillet(length,rad,n=5):
    rr=min(length*.49,rad)
    off=[]
    for up in (0,1):
        for i in range(n+1):
            a=pi*.5*(i/n-1+up)
            off.append((rr*(1-cos(a)), (length/2-rr)*(1 if up else -1)+rr*sin(a)))
    return off
def disc(name,p,xyz,r,h,mat,edge=.013,n=80):
    return turn(name,p,xyz,[(r-dr,z) for dr,z in fillet(h,min(edge,r*.9),4)],mat,n)
def ring(name,p,xyz,ro,ri,h,mat,edge=.007,n=96):
    cuts=fillet(h,min(edge,(ro-ri)*.48),3)
    return turn(name,p,xyz,[(ro-dr,z) for dr,z in cuts]+[(ri+dr,z) for dr,z in reversed(cuts)],mat,n,True)
def soft(name,p,xyz,w,d,h,r,edge,mat,n=8):
    r=min(w*.499,d*.499,r)
    profiles=[]
    for dr,z in fillet(h,min(edge,r*.97),4):
        row=[]
        for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(n+1):
                q=(j+i/n)*pi/2
                row.append((a*(w/2-r)+(r-dr)*cos(q),b*(d/2-r)+(r-dr)*sin(q),z))
        profiles.append(row)
    return loft(name,profiles,mat,p,xyz)
def line(name,p,points,r,mat,cycle=False,depth=3):
    typ=b.data.curves.new(name,'CURVE');typ.dimensions='3D';typ.resolution_u=4
    typ.bevel_depth=r;typ.bevel_resolution=depth;typ.use_fill_caps=True
    seq=typ.splines.new('POLY');seq.points.add(len(points)-1)
    for pt,xyz in zip(seq.points,points):pt.co=(*xyz,1)
    seq.use_cyclic_u=cycle;typ.materials.append(mat)
    return add(b.data.objects.new(name,typ),p)
def arc(name,p,x,y,z,r,a,span,wide,mat):
    return line(name,p,[(x+r*cos(a+span*i/52),y+r*sin(a+span*i/52),z) for i in range(53)],wide,mat)
def locs(obj,vals):
    for f,xyz in vals:
        obj.location=xyz;obj.keyframe_insert(data_path='location',frame=f)
def tilts(obj,vals):
    for f,xyz in vals:
        obj.rotation_euler=tuple(radians(v)for v in xyz);obj.keyframe_insert(data_path='rotation_euler',frame=f)
def lift(obj,f0,f1,level,f2,f3,delta=(0,0)):
    home=obj.location.copy();v=Vector((delta[0],delta[1],level))
    locs(obj,[(f0,home),(f1,home+v),(f2,home+v),(f3,home)])
def outline():
    curves=[[(0,1.45),(.64,1.45),(1.46,1.53),(1.89,1.53)],
       [(1.89,1.53),(2.98,1.53),(3.35,.85),(3.45,-.21)],
       [(3.45,-.21),(3.54,-1.17),(3.27,-1.99),(2.43,-1.99)],
       [(2.43,-1.99),(1.89,-1.99),(1.70,-1.39),(.84,-1.39)],
       [(.84,-1.39),(.53,-1.39),(.32,-1.39),(0,-1.39)]]
    q=[]
    for curve in curves:
        a1,a2,a3,a4=map(Vector,curve)
        for i in range(22):
            t=i/22;u=1-t
            q.append(a1*u**3+3*a2*t*u**2+3*a3*t*t*u+a4*t**3)
    return list(reversed(q+[Vector((0,-1.39))]+[Vector((-pt.x,pt.y)) for pt in q[:0:-1]]))
shape=outline()
def body(name,profile,mat,p):
    sections=[]
    for inset,z in profile:
        row=[]
        for j,pt in enumerate(shape):
            tan=(shape[(j+1)%len(shape)]-shape[j-1]).normalized()
            v=pt+Vector((-tan.y,tan.x))*inset
            row.append((v.x,v.y,z))
        sections.append(row)
    return loft(name,sections,mat,p)
layer('01    Case  /  milled control deck')
root=ctrl('PIP 04   ·   whole controller',(0,0,0),size=3.65)
body('Bottom · fire clay',[(.39,.065),(.30,.070),(.236,.09),(.155,.14),(.080,.22),(.036,.30),(.012,.40),(.011,.478),(.019,.497),(.037,.512)],spice,root)
body('Split line · shadow gasket',[(.043,.486),(.036,.51),(.036,.568),(.049,.58)],rub,root)
body('Top · lower lip',[(.032,.538),(.012,.547),(.002,.562),(.0,.62),(.002,.65),(.005,.665)],bone,root)
shell=body('Deck · bored and radiused',[(.005,.665),(.008,.726),(.022,.801),(.056,.885),(.114,.96),(.186,1.012),(.263,1.039),(.309,1.047),(.343,1.05),(.372,1.05),(.395,1.05)],bone,root)
for side in [-1,1]:
    soft('Anti-slip shoe',root,(2.18*side,-.35,.038),1.16,1.97,.076,.55,.02,rub)
    soft('Shoulder socket',root,(2.07*side,1.39,.65),1.57,.46,.382,.21,.062,rub).rotation_euler[2]=side*-.121
    soft('Sculpted trigger',root,(2.07*side,1.535,.695),1.404,.395,.36,.192,.087,teal).rotation_euler[2]=side*-.121
    soft('Trigger pip',root,(2.11*side,1.61,.877),.43,.046,.009,.022,.002,bone).rotation_euler[2]=side*-.121
sticks=[(-2.135,.377),(1.06,-.634)]
buttons=[(2.196+.545*cos(a*pi/2),.267+.545*sin(a*pi/2)) for a in range(4)]
pad=(-1.03,-.646)
wells=[(x,y,.55)for x,y in sticks]+[(x,y,.252)for x,y in buttons]+[(*pad,.565)]
layer('02    Native circular cuts')
# A single editable cutter mesh for the blind bores. Hidden from the camera.
verts=[];faces=[]
for x,y,r in wells:
    a=len(verts);n=96
    for z in (.718,1.45):
        for i in range(n):verts.append((x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z))
    faces += [tuple(reversed(range(a,a+n))),tuple(range(a+n,a+n*2))]
    faces.extend([(a+i,a+(i+1)%n,a+(i+1)%n+n,a+i+n)for i in range(n)])
cutter=mesh('Switch openings  /  live Boolean',verts,faces,blind,root,smooth=False)
cutter.hide_render=True;cutter.display_type='WIRE';cutter.hide_set(True)
cut=shell.modifiers.new('Control recesses','BOOLEAN');cut.object=cutter;cut.operation='DIFFERENCE';cut.solver='EXACT'
bevel=shell.modifiers.new('Edge glints','BEVEL');bevel.width=.012;bevel.segments=3;bevel.limit_method='ANGLE';bevel.angle_limit=.655
bevel.harden_normals=True
layer('03    Case details  /  index marks')
for side in [-1,1]:
    # recessed speaker slit groups
    for j in range(5):
        d=.018*abs(j-2)
        soft('Tuned aperture',root,(side*(2.13+.109*j),-.946+.049*(j-2)**2*.4,1.052),.049,.215-d,.009,.024,.002,ink).rotation_euler[2]=-side*.27
    soft('Side lock',root,(.685*side,.605,1.056),.43,.189,.034,.092,.011,blind)
    soft('Options key',root,(.685*side,.605,1.10),.377,.142,.093,.071,.022,teal)
    soft('Option symbol',root,(.685*side,.605,1.148),.10,.017,.004,.008,.001,pearl)
    if side==1:soft('Option cross',root,(.685*side,.605,1.148),.017,.098,.004,.008,.001,pearl)
    for j in range(4):
        a=side*(-.04+j*.10)
        # Short grip markings
        soft('Grip inlay',root,(side*(2.57+.093*j),-1.361+.042*j,1.052),.041,.076,.007,.020,.002,putty).rotation_euler[2]=-.58*side
for side in [-1,1]:
    disc('Security bolt',root,(side*.346,-1.011,1.051),.049,.009,gun,.003,48)
    disc('Internal hex',root,(side*.346,-1.011,1.057),.021,.005,blind,.001,6)
# An original, moulded three-ridge emblem. No external type or image assets.
disc('Brand seat',root,(0,.26,1.06),.316,.039,putty)
disc('Centre key',root,(0,.26,1.085),.285,.064,teal,.022)
for j in [-1,0,1]:
    soft('Flight emblem',root,(j*.099,.26+(.039 if j==0 else 0),1.118),.061,.208 if j==0 else .143,.011,.03,.003,rust if j==0 else bone).rotation_euler[2]=-.38
soft('Light pipe socket',root,(0,-.293,1.051),.462,.071,.011,.035,.004,ink)
for j in range(4):
    mtl=led if not j else led.copy()
    mtl.name='Status '+str(j+1)+' / amber'
    node=mtl.node_tree.nodes.get('Principled BSDF')
    brightness=node.inputs['Emission Strength'];tint=node.inputs['Base Color']
    for fr,on in [(1,j==0),(48,j==0),(55,False),(174+5*j,False),(178+5*j,True),(207,True),(221+2*j,j==0)]:
        brightness.default_value=5.9 if on else 0;brightness.keyframe_insert(data_path='default_value',frame=fr)
        tint.default_value=rgb('FF7123' if on else '63797C');tint.keyframe_insert(data_path='default_value',frame=fr)
    disc('Lamp '+str(j),root,((j-1.5)*.102,-.293,1.061),.024,.014,mtl,.004,32)
for j in (-1,1):
    # rear hardware
    soft('Rear pad',root,(j*.37,1.455,.754),.125,.024,.05,.012,.007,gun)
layer('04    Gimbals  /  two lever stacks')
for idx,(x,y) in enumerate(sticks):
    side='Left' if idx==0 else 'Right';sign=-1 if idx==0 else 1
    pivot=ctrl(side+' · mounting plate',(x,y,0),root)
    disc('Well floor',pivot,(0,0,.815),.544,.185,blind)
    ring('Well lining',pivot,(0,0,.893),.547,.496,.318,rub)
    disc('Copper carrier',pivot,(0,0,.912),.416,.033,brass)
    disc('Hall module',pivot,(0,0,.935),.280,.049,teal)
    disc('Hall seat',pivot,(0,0,.972),.158,.038,metal)
    ring('Spline seat',pivot,(0,0,.996),.084,.057,.031,gun)
    for j in range(3):
        a=2*pi*j/3+.37
        disc('Seat bolt',pivot,(.343*cos(a),.343*sin(a),.934),.033,.023,gun,.006,12)
    ring('Panel rim',pivot,(0,0,1.05),.571,.504,.043,putty,.009)
    ring('Track',pivot,(0,0,1.069),.532,.464,.054,teal,.013)
    ring('Metal edge',pivot,(0,0,1.095),.516,.501,.009,metal,.003)
    bearing=ctrl(side+' · Lift 01 / collar',(0,0,1.006),pivot)
    ring('Collar · lower lip',bearing,(0,0,-.019),.427,.376,.073,gun,.012)
    ring('Collar · contact',bearing,(0,0,-.05),.380,.344,.023,brass,.006)
    turn('Spherical dust seal',bearing,(0,0,0),[(.414,-.021),(.446,.003),(.449,.036),(.422,.071),(.367,.131),(.282,.191),(.232,.214),(.175,.229),(.141,.227),(.135,.214),(.135,.156),(.29,.092),(.376,.002)],rub,96,True)
    ring('Dust seal · accent',bearing,(0,0,.078),.42,.393,.015,spice if not idx else mist,.006)
    stick=ctrl(side+' · pivot',(0,0,1.022),pivot)
    rod=ctrl(side+' · Lift 02 / shaft',(0,0,0),stick)
    turn('Turned aluminium  /  hollow',rod,(0,0,0),[(.057,-.115),(.065,-.10),(.065,-.029),(.107,-.024),(.119,.01),(.119,.302),(.129,.319),(.129,.339),(.116,.35),(.073,.35),(.073,.431),(.067,.446)],metal)
    ring('Brass spline',rod,(0,0,.361),.096,.071,.035,brass,.006)
    ring('Grease groove',rod,(0,0,.281),.123,.109,.022,gun,.003)
    cap=ctrl(side+' · Lift 03 / thumb pad',(0,0,.389),stick,size=.43)
    capmat=rust if idx==0 else teal
    captrim=spice if idx==0 else rub
    ring('Cap centre fit',cap,(0,0,.004),.196,.095,.09,captrim,.016)
    turn('Thumb grip · concave',cap,(0,0,0),[(.19,.017),(.291,.025),(.392,.062),(.433,.103),(.445,.127),(.445,.229),(.442,.26),(.432,.281),(.392,.308),(.346,.309),(.289,.293),(.248,.277),(.174,.266),(.078,.257),(.032,.256)],capmat,128)
    for k in range(60):
        a=k*2*pi/60
        grip=soft('Radial knurl',cap,(.445*cos(a),.445*sin(a),.186),.019,.023,.091,.008,.007,capmat,n=3)
        grip.rotation_euler[2]=a
    for j in range(3):
        r=.218-j*.044
        ring('Thumbprint ridges',cap,(0,0,.272-j*.004),r,r-.013,.013,capmat,.004,96)
    if idx==0:
        lift(bearing,64,106,.44,129,161)
        lift(rod,59,103,.975,132,167)
        lift(cap,52,104,1.568,136,173,(-.11,.09))
        tilts(cap,[(55,(0,0,0)),(105,(6,-12,-24)),(136,(6,-12,-24)),(173,(0,0,0))])
        tilts(stick,[(1,(-9,-6,0)),(24,(5,13,0)),(42,(0,0,0)),(184,(0,0,0)),(192,(-5,-15,0)),(200,(0,6,0)),(209,(0,0,0))])
    else:
        lift(bearing,77,113,.278,130,157)
        lift(rod,73,111,.498,133,161)
        lift(cap,70,110,.931,138,166,(-.225,0))
        tilts(stick,[(1,(0,0,0)),(194,(0,0,0)),(206,(9,-4,0)),(214,(0,0,0))])
layer('05    Switches  /  sprung buttons')
for idx,(x,y) in enumerate(buttons):
    base=ctrl('Key '+str(idx+1)+' / guide',(x,y,0),root,.2)
    disc('Key well',base,(0,0,.796),.249,.137,blind)
    ring('POM sleeve',base,(0,0,.925),.247,.212,.246,rub,.009)
    ring('Seat lip',base,(0,0,1.05),.263,.231,.024,putty,.007)
    disc('Contact pad',base,(0,0,.873),.179,.024,teal)
    disc('Touch point',base,(0,0,.892),.078,.024,brass)
    cup=ctrl('Key '+str(idx+1)+' · spring contact',(0,0,.998),base,.14)
    disc('Brass hub',cup,(0,0,-.015),.159,.073,brass,.009)
    disc('Carrier ledge',cup,(0,0,.028),.192,.043,gun,.008)
    disc('Switch pillar',cup,(0,0,.077),.093,.066,putty,.01)
    key=ctrl('Key '+str(idx+1)+' · button',(0,0,1.078),base,.21)
    ring('Guide tabs',key,(0,0,-.023),.145,.095,.082,rub,.007)
    keymat=[rust,putty,teal,mist][idx]
    top=[pearl,ink,pearl,ink][idx]
    turn('Keycap '+str(idx+1),key,(0,0,0),[(.192,-.038),(.202,-.032),(.203,.10),(.197,.124),(.182,.141),(.138,.151),(.054,.156)],keymat)
    # Pips replace letter labels and use geometry for legibility.
    offset=.054
    placements=[[(0,0)],[(0,-.05),(0,.05)],[(0,.059),(-.059,-.039),(.059,-.039)],[(i*offset,j*offset)for i in (-1,1)for j in(-1,1)]]
    for u,v in placements[idx]:
        disc('Dot '+str(idx+1),key,(u,v,.157),.027,.007,top,.003,32)
    start=[58,52,64,70][idx];up=[1.09,1.62,1.31,.77][idx];arrive=[172,178,168,164][idx]
    ang=idx*pi/2
    dirx=.18*cos(ang)+(.29 if idx==3 else 0);diry=.13*sin(ang)
    lift(cup,start+4,start+45,up*.39,130+idx,arrive-5,(.38*dirx,.38*diry))
    lift(key,start,start+43,up,134+idx,arrive,(dirx,diry))
    tilts(key,[(start,(0,0,0)),(start+42,(7*sin(ang),8*cos(ang),-14)),(134+idx,(7*sin(ang),8*cos(ang),-14)),(arrive,(0,0,0))])
    spring=line('Steel return spring',base,[(.099*cos(i*2*pi/40),.099*sin(i*2*pi/40),i/160*.099)for i in range(161)],.011,metal)
    spring.location.z=.85
    spring.shape_key_add(name='Seated')
    ext=spring.shape_key_add(name='Released')
    for j,pt in enumerate(ext.data):
        pt.co.x+=.38*dirx*j/160;pt.co.y+=.38*diry*j/160;pt.co.z+=up*.39*j/160
    for frame,opening in [(start+4,0),(start+45,1),(130+idx,1),(arrive-5,0)]:
        ext.value=opening;ext.keyframe_insert(data_path='value',frame=frame)
    if idx in (0,3):
        t=199 if idx==0 else 188
        locs(key,[(t,(0,0,1.078)),(t+4,(0,0,1.044)),(t+9,(0,0,1.078))])
        locs(cup,[(t,(0,0,.998)),(t+4,(0,0,.964)),(t+9,(0,0,.998))])
        ext.slider_min=-.25
        for frame,amount in [(t,0),(t+4,-.034/(up*.39)),(t+9,0)]:
            ext.value=amount;ext.keyframe_insert(data_path='value',frame=frame)
layer('06    Directional pad')
dp=ctrl('Rocker · axis',(*pad,0),root)
disc('Recess floor',dp,(0,0,.96),.561,.176,blind)
ring('Rocker lip',dp,(0,0,1.047),.581,.542,.029,putty,.011)
disc('Pivot dish',dp,(0,0,1.057),.535,.029,gun,.013)
disc('Rocker axle',dp,(0,0,1.078),.276,.045,rub,.02)
hat=ctrl('Four way switch',(0,0,1.077),dp)
# Continuous one-piece cross, radiused top profile and a concave thumb seat
cross=[(.146,.489),(-.146,.489),(-.146,.146),(-.489,.146),(-.489,-.146),(-.146,-.146),(-.146,-.489),(.146,-.489),(.146,-.146),(.489,-.146),(.489,.146),(.146,.146)]
crossbody=loft('One-piece D pad',[[(x,y,z)for x,y in cross]for z in [0,.146]],teal,hat)
for f in crossbody.data.polygons:f.use_smooth=False
mod=crossbody.modifiers.new('Soft thumb edges','BEVEL');mod.width=.05;mod.segments=5;mod.harden_normals=True
for j in range(4):
    a=j*pi/2
    pt=soft('Direction marker',hat,(.372*cos(a),.372*sin(a),.146),.075,.042,.007,.02,.002,mist)
    pt.rotation_euler[2]=a
tilts(hat,[(1,(0,0,0)),(182,(0,0,0)),(187,(0,6,0)),(192,(0,0,0))])
layer('07    Seamless stage  /  key and rim')
mesh('Mineral sweep',[(-100,-100,-.001),(100,-100,-.001),(100,100,-.001),(-100,100,-.001)],[(0,1,2,3)],floor)
def area(name,xyz,point,w,h,power,color):
    d=b.data.lights.new(name,'AREA');d.energy=power
    d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=rgb(color)[:3]
    ob=add(b.data.objects.new(name,d),None,xyz);ob.rotation_euler=(Vector(point)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    return ob
area('Key · parchment',(-4.8,-3,8),(0,0,.8),4.2,4.4,1125,'FFF3D9')
area('Long strip · edge',(2.6,4.2,5.2),(0,0,.8),4.9,.86,870,'F5FCFF')
area('Cool card · right',(6,-2.8,3),(0,0,.8),2.7,4,285,'EDF4FF')
area('Front bounce',(-2,-6,1.9),(0,0,.8),6,3.6,146,'FFE6C9')
W=b.data.worlds.new('Soft neutral studio')
W.use_nodes=True;W.node_tree.nodes.get('Background').inputs['Color'].default_value=rgb('C3E1DB')
W.node_tree.nodes.get('Background').inputs['Strength'].default_value=.37;S.world=W
layer('08    Shot 01  /  animated camera')
focus=ctrl('Look here',(0,0,.9),None,size=.32)
camdata=b.data.cameras.new('Product  /  58 mm');cam=add(b.data.objects.new('Camera 01',camdata))
camdata.lens=58;camdata.sensor_width=36
camdata.dof.use_dof=True;camdata.dof.focus_object=focus;camdata.dof.aperture_blades=9
tracking=cam.constraints.new('TRACK_TO');tracking.target=focus;tracking.track_axis='TRACK_NEGATIVE_Z';tracking.up_axis='UP_Y'
S.camera=cam
shots=[
 (1,(-1.95,.343,1.52),(-4.84,-3.01,4.87),1.15),
 (21,(-1.64,.185,1.34),(-5.15,-5.51,6.79),1.75),
 (52,(-.09,-.29,.69),(-3.72,-10.46,10.98),4.8),
 (86,(-.08,-.21,1.21),(-1.98,-12.57,9.83),5.6),
 (119,(.04,-.18,1.43),(1.87,-13.41,9.36),5.6),
 (147,(.07,-.16,1.28),(3.80,-12.97,9.65),4.9),
 (177,(.13,-.27,.75),(4.41,-10.7,10.51),4.6),
 (201,(.125,-.29,.73),(4.26,-9.78,11.43),3.8),
 (240,(.06,-.22,.69),(2.65,-9.44,12.43),4.6)]
locs(focus,[(f,v)for f,v,c,a in shots]);locs(cam,[(f,c)for f,v,c,a in shots])
for f,v,c,ap in shots:
    camdata.dof.aperture_fstop=ap;camdata.dof.keyframe_insert(data_path='aperture_fstop',frame=f)
for name,f in [('Macro',1),('Whole',52),('Collars',88),('Exploded',119),('Align',148),('Seated',179),('Click',192),('Hero',240)]:
    S.timeline_markers.new(name,frame=f)
# Soft clamping prevents the parts from drifting through each other while at rest.
for act in b.data.actions:
    for l in act.layers:
        for s in l.strips:
            for bag in s.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
S.frame_start=1;S.frame_end=240;S.render.fps=24;S.render.fps_base=1
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
S.render.engine='CYCLES';S.cycles.device='GPU';S.cycles.samples=36;S.cycles.preview_samples=12
S.cycles.use_denoising=True;S.cycles.denoiser='OPTIX';S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.0375
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=3
S.cycles.sample_clamp_indirect=4
S.render.use_motion_blur=True;S.render.motion_blur_shutter=.30
S.render.use_persistent_data=True;S.render.use_file_extension=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='16'
S.render.image_settings.compression=24;S.render.filepath='//../04_render/shot01/pip_'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-.39
S.render.film_transparent=False
S.frame_set(119)
notes=b.data.texts.new('00 | 阅读我  ·  Studio notes')
notes.write("""弹芯 04  /  PIP 04
10 秒，24 fps，第 1 至 240 帧。镜头从左侧摇杆转向整体，分件后装回。
04 Gimbals 的 Lift 01/02/03 分别控制防尘套、金属轴和摇杆帽。
05 Switches 的每个 Key 另有独立变换轨道。
119 帧对照分件，179 帧观察回位。用小键盘 0 进入镜头。
本件为程序化原创产品广告。无外链贴图、字体、模拟缓存、音频或外部插件。
若无 NVIDIA 设备，可选 CPU 并将降噪器改为 OpenImageDenoise。
""")
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.overlay.show_overlays=False
            v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=16
            v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(DEST/'01_project'/'Pip04.blend'),compress=True)
print('PIP04',len(S.objects),'objects')
