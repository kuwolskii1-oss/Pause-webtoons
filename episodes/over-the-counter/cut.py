from scipy.io import wavfile
from scipy.signal import butter,sosfilt
import numpy as np,json,math
R=24000; N=R*110
tracks=np.zeros((3,N))
lines=[];end=0
for i,row in enumerate(open('episode.txt')):
 who,start,words=row.strip().split('|')
 path='cast/%02d'%i
 r,x=wavfile.read(path+'.wav');assert r==R
 a=x.astype(float)/32768
 j=np.where(abs(a)>.004)[0];x=a[:j[-1]+1150].copy()
 x*=np.minimum(1,np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/125)
 x*=min(.74/max(abs(x)),.114/np.sqrt(np.mean(x*x)))
 gap={8:.24,14:.23,15:.42,18:.15,19:.57,21:.34,25:.41,29:.38,30:.28,34:.31,38:.37,40:.61,42:.44,46:.55}.get(i,.076)
 at=max(float(start or 0),end+gap-j[0]/R)
 k=round(at*R);end=(k+len(x))/R
 tracks[who=='W' and 1 or 0,k:k+len(x)]+=x
 lines.append([round(at,4),round(end,4),who,words,json.load(open(path+'.json'))])
 print(i,round(at,2),round(end,2),words)
frames=math.ceil((end+2.5)*24)
json.dump([frames,lines],open('timing.json','w'))
tracks=tracks[:,:frames*1000]
N=tracks.shape[1];t=np.arange(N)/R
rng=np.random.default_rng(426)
fx=tracks[2]
fx[:14*R]=wavfile.read('Turn.wav')[1][::2].mean(1)/32768*1.46
fx+=sosfilt(butter(2,950,fs=R,output='sos'),rng.normal(size=N))*.012
def ping(at,f,vol=.07,d=.5,click=False):
 a=round(at*R);b=min(N,a+round(d*R));v=np.arange(b-a)/R
 fx[a:b]+=vol*np.exp(-v*5/d)*(1-np.exp(-v*850))*(np.sin(6.283*v*f)+.22*np.sin(6.283*v*f*2.01)+(.5 if click else .01)*rng.normal(size=len(v)))
for i in [14,18,21,30,34,40,42]:
 at=lines[i][0]
 for j in range(2 if i in (34,40) else 1):ping(at-.19+.117*j,392*1.5**j,.085,.44)
for i in (15,18,30,33,34,39):
 for j in range(3):ping(lines[i][0]+j*.131,110+j*36,.061,.062,True)
for i in range(92):
 a=13.86+i*.734
 if a>lines[40][0]:break
 f=[98,123.47,146.83,185,110,146.83,164.81,123.47][i%8]
 ping(a,f,.039,.72);ping(a+.367,f*3,.017,.32)
for i,f in enumerate([196,294,370,494]):ping(end+.37+i*.148,f,.08,1.35)
for track,name in zip(tracks,['Kolurin','Kuwolskii','Score-FX']):wavfile.write(name+'.wav',R,(track*32000).astype('<i2'))
mix=tracks.sum(0)
wavfile.write('Counter.wav',R,(mix*.91*32000).clip(-32000,32000).astype('<i2'))
with open('Counter-script.txt','w',encoding='utf8') as f:
 f.write('PAUSE    /    OVER THE COUNTER\n\n')
 for a,b,w,line,_ in lines:f.write(f'{a:06.2f}   {("Kuwolskii" if w=="W" else "Kolurin"):10}  {line}\n')

