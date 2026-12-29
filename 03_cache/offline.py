"""Recompute the four spring tracks with CPython's standard library. No network and no bpy.
python 03_cache/offline.py
Compares the independent integration from the read-out guide and cap motion to
both the original contacts table and the actual native Z/shape key displacements.
"""
import csv,json,math
from pathlib import Path
here=Path(__file__).resolve().parent
def table(name):
    with (here/name).open(encoding='utf-8-sig',newline='') as src:
        return list(csv.DictReader(src))
def solve(cfg,g,dt,n):
    m=cfg['mass_g']/1000
    k=cfg['k_N_m']
    damping=2*cfg['damping_ratio']*math.sqrt(k*m)
    pos=previous=float(g[0]['guide_m'])
    old_stop=float(g[0]['lid_limit_m'])
    v=0.
    for line in g:
        frame=int(line['frame'])
        guide=float(line['guide_m'])
        cap=float(line['lid_limit_m'])
        for j in range(n):
            t=(j+1)/n
            ref=(1-t)*previous+t*guide
            stop=(1-t)*old_stop+t*cap
            if frame==cfg['release_frame'] and j==0:v+=cfg['release_speed_m_s']
            v+=dt*(k*(ref-pos)-damping*v)/m
            pos+=v*dt
            if pos>stop:pos,v=stop,min(v,-.09*v)
            if pos<-.00083:pos,v=-.00083,max(0.,-.08*v)
            if (cfg['lock_frame']<=frame<183 and abs(ref)<1e-6 and abs(stop-.00016)<1e-6) or (frame>=225 and abs(pos)<.0000025 and abs(v)<.00025):
                pos=0.
                v=0.
        yield [guide*1000,pos*1000,v*1000,(pos-guide)*1000]
        previous,old_stop=guide,cap

def main():
    cfg=json.loads((here/'contact_config.json').read_text('utf8'))
    guides=table('guides.csv')
    track=table('contacts.csv')
    n=cfg['substeps_per_frame']
    if len(guides)!=960 or len(track)!=960:raise ValueError('Expected 4 x 240 rows')
    worst=[0.]*6
    names=['support_mm','contact_mm','velocity_mm_s','elastic_offset_mm']
    for i,key in enumerate(cfg['keycaps'],1):
        rows=[x for x in guides if int(x['key'])==i]
        refs=[x for x in track if int(x['switch'])==i]
        if len(rows)!=240 or len(refs)!=240:raise ValueError(i)
        for frame,(live,computed,rec) in enumerate(zip(rows,solve(key,rows,1/(24*n),n),refs),1):
            if frame!=int(live['frame']) or frame!=int(rec['frame']):raise ValueError((i,frame))
            errors=[abs(computed[j]-float(rec[name])) for j,name in enumerate(names)]
            errors += [abs(computed[3]-float(live[x])*1000) for x in ('native_delta_m','elastic_shape_m')]
            worst=[max(u,v) for u,v in zip(worst,errors)]
            if i==2 and frame in (90,93,179):
                print('Key 2 frame',frame,'support / contact / offset (mm)',*[round(computed[t],5) for t in (0,1,3)])
    print('Maximum errors [support, contact, speed, offset, transform, shape] in mm or mm/s:',*[format(v,'.4g') for v in worst])
    if any(not math.isfinite(v) or v>tol for v,tol in zip(worst,[.00001,.00001,.0001,.00001,.00001,.00001])):
        raise ValueError('A reported or baked track diverges from integration')
    print('PASS 4 keys x 240 frames x',n,'substeps. Both native channels checked against 960 records.')
if __name__=='__main__':main()

