"""Synthesize the fasteners, spring release, air drag and contact sounds. No samples or music."""
import math,wave
import numpy as np
from scipy.signal import butter,sosfilt
from pathlib import Path
D=Path(__file__).resolve().parent
D.mkdir(exist_ok=True,parents=True)
rate=48000
rng=np.random.default_rng(47021)
bus=np.zeros((10*rate,2),dtype=np.float64)
def source(sec,f1,f2):
    t=np.arange(round(sec*rate))/rate
    y=sosfilt(butter(2,[f1,f2],fs=rate,btype='bandpass',output='sos'),rng.normal(size=len(t)))
    return t,y/np.std(y)
def send(y,frame,pan,amp,offset=0):
    idx=round(((frame-1)/24+offset)*rate)
    q=(pan+1)*math.pi/4
    gains=np.array([math.cos(q),math.sin(q)])
    n=min(len(bus)-idx,len(y))
    bus[idx:idx+n]+=y[:n,None]*gains[None,:]*amp
def click(frame,pan,force=1,hard=False):
    # Fast polymer impact, damped casing, recoil and a smaller return click.
    for f1,f2,lag,decay,weight in [(2350,8200 if hard else 5700,0,.003,.32),(890,2100,.0019,.007,.34),(247,510,.002,.013,.37),(1520,4890,.022,.004,.17)]:
        t,s=source(.14,f1,f2)
        env=(1-np.exp(-t/.0004))*np.exp(-t/decay)
        send(s*env,frame,pan,force*weight,lag)
    if hard:
        t,s=source(.19,3100,3570)
        send(s*np.exp(-t/.028)*(1-np.exp(-t/.001)),frame,pan,.094*force,.010)
def slide(a,b,pan,lev,lo=120,hi=510):
    t,s=source((b-a)/24,lo,hi)
    c=t/t[-1];env=np.sin(np.pi*c)**2.7
    send(s*env,a,pan,.41*lev)
    t,air=source((b-a)/24,850,3200)
    send(air*env*env,a,pan,.115*lev,.008)
# Two rubber pivots and a natural perspective pull-back.
slide(2,23,-.36,.044,250,740);click(23,-.39,.37);click(42,-.27,.26)
slide(15,58,-.18,.072,70,285)
slide(49,104,-.48,.079);slide(60,113,.41,.065,210,526)
for i,f in enumerate([54,59,64,69,75,79]):
    click(f,[-.6,.45,-.55,.3,.46,.56][i],.42 if i%2 else .33,not i%2)
slide(82,132,.25,.02,88,245)
slide(129,178,.24,.079,77,338);slide(134,172,-.38,.058,276,810)
for f,pan,scale in [(157,.24,.36),(161,-.44,.48),(164,.47,.39),(166,.14,.61),(168,.38,.37),(172,.61,.45),(174,-.47,.85),(178,.46,.57)]:
    click(f,pan,scale,hard=f in (161,166,174,178))
for f,pan in [(187,-.31),(192,.38),(203,.54),(212,.16)]:
    click(f,pan,.62);click(f+3,pan,.24)
slide(179,200,-.3,.053,215,520);slide(205,231,.24,.033,80,292)
# Very short, non-resonant studio reflections.
dry=bus.copy()
for dt,vol in [(.016,.087),(.025,.055),(.041,.043),(.057,.032),(.081,.015)]:
    n=int(rate*dt);bus[n:]+=dry[:-n,::-1]*vol
bus=np.tanh(bus*1.15);bus*=.67/np.max(np.abs(bus))
with wave.open(str(D/'Pip04_Foley.wav'),'wb')as f:
    f.setparams((2,2,rate,0,'NONE','NONE'))
    f.writeframes((bus*32767).astype('<i2').tobytes())
print('Foley',len(bus)/rate,'sec, peak dBFS',round(20*math.log10(np.max(abs(bus))),2))
