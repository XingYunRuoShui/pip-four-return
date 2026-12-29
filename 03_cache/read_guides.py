"""Read support, cap and keyframes directly from the opened native project. No save to blend."""
import bpy,csv,json
from pathlib import Path
base=Path(bpy.data.filepath).resolve().parents[1]
s=bpy.context.scene
units=s.unit_settings.scale_length
table=[]
orig=s.frame_current
for idx in range(1,5):
    seat=bpy.data.objects[f'Key {idx} · spring contact']
    cap=bpy.data.objects[f'Key {idx} · button']
    coil=next(ob for ob in seat.parent.children if ob.name.startswith('Steel return spring'))
    shape=coil.data.shape_keys.key_blocks['Elastic response']
    for frame in range(1,241):
        s.frame_set(frame)
        table.append([idx,frame,(seat.location.z-.998)*units,(cap.location.z-1.078)*units+.00016,seat.delta_location.z*units,shape.value*.1*units])
s.frame_set(orig)
with (base/'03_cache'/'guides.csv').open('w',encoding='utf8',newline='') as dest:
    w=csv.writer(dest)
    w.writerow(['key','frame','guide_m','lid_limit_m','native_delta_m','elastic_shape_m'])
    w.writerows(table)
data={'application':bpy.app.version_string,'release_branch':bpy.app.build_branch.decode(),'build_day':bpy.app.build_date.decode(),'engine':s.render.engine,
   'project_file_version':list(bpy.data.version),'fps':s.render.fps/s.render.fps_base,'nrows':len(table),'unit_scale_m':units,
   'official_versions':'https://www.blender.org/releases/5-2/','official_files':'https://download.blender.org/release/Blender5.2/'}
(base/'08_preview/build.json').write_text(json.dumps(data,indent=2),'utf8')
print(data)

