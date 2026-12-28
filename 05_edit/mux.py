# Rebuild delivery without modifying the original movie. Python 3 + FFmpeg.
from pathlib import Path
from subprocess import run
p=Path(__file__).resolve().parents[1]
run(['ffmpeg','-nostdin','-n','-framerate','24','-start_number','1','-i','04_render/shot01/pip_%04d.png','-i','06_audio/Pip04_Foley.wav','-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','medium','-crf','16','-c:a','aac','-b:a','192k','-movflags','+faststart','07_output/Pip04_rebuild.mp4'],cwd=p,check=True)
