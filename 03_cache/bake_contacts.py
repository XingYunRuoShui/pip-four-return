"""Bake the four moving spring seats into native Blender tracks and sampled CSV.
Blender 5.2.4: open the supplied blend. Run this script with -- --write to save
a separate re-bake. Otherwise it only measures and writes CSV in the given directory.
One mechanical degree of freedom per guided key. Units are SI inside the integrator.
"""
import math,csv,sys,json,bpy
from pathlib import Path
from math import pi
from mathutils import Vector
root=Path(bpy.data.filepath).resolve().parents[1]
s=bpy.context.scene
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
params=json.loads((root/'03_cache/contact_config.json').read_text(encoding='utf8'))
unit=s.unit_settings.scale_length
fps=s.render.fps/s.render.fps_base
steps=params['substeps_per_frame']
dt=1/(fps*steps)
rows=[]
cues=[]
def bake(idx):
    conf=params['keycaps'][idx-1]
    seat=bpy.data.objects[f'Key {idx} · spring contact']
    cap=bpy.data.objects[f'Key {idx} · button']
    spring=next(o for o in seat.parent.children if o.name.startswith('Steel return spring'))
    spring.data.bevel_depth=.0072
    # Existing keys keep the lateral assembly route. A second key accounts only for axial response.
    keys=spring.data.shape_keys.key_blocks
    offs=keys.get('Elastic response') or spring.shape_key_add(name='Elastic response',from_mix=False)
    for j,pt in enumerate(offs.data):
        v=keys[0].data[j].co.copy()
        pt.co=v+Vector((0.,0.,.1*j/(len(offs.data)-1)))
    offs.slider_min=-3;offs.slider_max=3
    mass=conf['mass_g']*.001
    stiffness=conf['k_N_m']
    drag=conf['damping_ratio']*2*math.sqrt(stiffness*mass)
    lower=-.00083
    target=[];lid=[]
    for f in range(1,241):
        s.frame_set(f)
        target.append((seat.location.z-.998)*unit)
        lid.append((cap.location.z-1.078)*unit+.00016)
    x=target[0];vel=0;offsets=[]
    for f in range(1,241):
        prev=max(0,f-2);now=f-1
        for j in range(steps):
            u=(j+1)/steps
            eq=target[prev]*(1-u)+target[now]*u
            stop=lid[prev]*(1-u)+lid[now]*u
            if f==conf['release_frame'] and j==0:
                vel+=conf['release_speed_m_s']
            # Moving spring support, linear damping, hard stops at cap and guide base.
            a=(stiffness*(eq-x)-drag*vel)/mass
            vel+=a*dt;x+=vel*dt
            if x>stop:
                x=stop;vel=min(vel,-.09*vel)
            if x<lower:x=lower;vel=max(0.,-.08*vel)
            if abs(eq)<1e-6 and abs(stop-.00016)<1e-6 and f>=conf['lock_frame'] and f<183:
                x=0;vel=0
            if f>=225 and abs(x)<2.5e-6 and abs(vel)<.00025:x=0;vel=0
        err=(x-target[now])/unit
        offsets.append(err)
        rows.append([idx,f,round(target[now]*1000,5),round(x*1000,5),round(vel*1000,4),round((x-target[now])*1000,5)])
    for frame,z in enumerate(offsets,1):
        seat.delta_location.z=z;seat.keyframe_insert(data_path='delta_location',index=2,frame=frame)
        offs.value=z/.1;offs.keyframe_insert(data_path='value',frame=frame)
    mx=max(range(1,241),key=lambda f:abs(offsets[f-1]))
    cues.append((idx,mx,round(offsets[mx-1]*unit*1000,4)))
for idx in range(1,5):bake(idx)
with (root/'03_cache'/'contacts.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['switch','frame','support_mm','contact_mm','velocity_mm_s','elastic_offset_mm']);w.writerows(rows)
for a in bpy.data.actions:
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    if curve.data_path=='delta_location' or 'Elastic response' in curve.data_path:
                        for k in curve.keyframe_points:k.interpolation='LINEAR'
s.frame_set(119)
s['contact_bake']='4 axial seats, 20 substeps per frame, 1–240. See 03_cache/contacts.csv.'
note=next((t for t in bpy.data.texts if t.name.startswith('00 |')),None)
if note:
    note.clear();note.write("""弹芯 04 / PIP 04
单镜 10 秒，24 fps，1 至 240 帧。数字小键盘 0 进入相机。
04 Gimbals / Lift 01、02、03 分别控制套、轴和帽。
05 Switches / Key 1–4 分别保留导向动画和弹簧动力学烘焙。
四条曲线的 Released 是导向行程，Elastic response 是受力回弹。
可拖到第 52、119、179 帧查看拆前、分离和装回。
本工程不依赖外部缓存，复算参数、轨迹和脚本见 03_cache。
""")
if '--write' in opts or '--master' in opts:
    bpy.context.preferences.filepaths.save_version=0
    out=root/'01_project'/('Pip04.blend' if '--master' in opts else 'Rebaked.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('Baked',len(rows),'key-frames. Max elastic offsets per switch (index, frame, mm):',cues)

