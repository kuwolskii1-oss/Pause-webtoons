from kokoro_onnx import Kokoro
import os,json,numpy as np,soundfile as sf
tts=Kokoro('timed.onnx','voices-v1.0.bin')
os.makedirs('cast',exist_ok=True)
for i,row in enumerate(open('episode.txt')):
 who,start,line=row.strip().split('|')
 v='am_echo' if who=='W' else 'am_fenrir'
 a,r,ph=tts.create_timed(line,voice=v,speed=(1.09 if who=='W' else .96),lang='en-us')
 sf.write('cast/%02d.wav'%i,a,r)
 json.dump([[p.phoneme,p.start,p.end] for p in ph],open('cast/%02d.json'%i,'w'))
 print(i,len(a)/r,line,flush=True)

