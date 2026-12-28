"""Measure the single disassembly motion from a freshly opened .blend. Writes a readable CSV."""
import bpy,csv,json,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
d=Path(bpy.data.filepath).parent.parent
parts=[o for o in s.objects if 'Lift 0'in o.name or ' · button' in o.name or ' · spring contact' in o.name]
positions={}
for frame in (52,119,179):
    s.frame_set(frame)
    g=bpy.context.evaluated_depsgraph_get()
    positions[frame]={o.name:o.evaluated_get(g).matrix_world.copy()for o in parts}
scale=s.unit_settings.scale_length*1000
rows=[]
for name,a in sorted(positions[52].items()):
    mid,end=positions[119][name],positions[179][name]
    z=(mid.translation.z-a.translation.z)*scale
    err=(end.translation-a.translation).length*scale
    rad=a.to_quaternion().rotation_difference(end.to_quaternion()).angle
    rows.append([name,round(z,3),round(err,5),round(rad,6)])
with (d/'08_preview'/'回位实测.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f);w.writerow(['控制器','119相对52帧的抬升量 mm','179相对52帧的位置偏差 mm','179相对52帧的方向偏差 rad']);w.writerows(rows)
libraries=len(bpy.data.libraries)
images=[i.name for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file]
data={'version':bpy.app.version_string,'controller_count':len(rows),'max_offset_mm':max(q[2]for q in rows),'max_rotation_rad':max(q[3]for q in rows),'external_libraries':libraries,'unpacked_textures':images,'number_of_shape_key_springs':len([o for o in s.objects if o.name.startswith('Steel return spring') and o.data.shape_keys]),'camera_animation':bool(s.camera.animation_data),'fps':s.render.fps,'frames':[s.frame_start,s.frame_end],'render_dimensions':[s.render.resolution_x,s.render.resolution_y]}
(d/'08_preview'/'检查结果.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(data)
