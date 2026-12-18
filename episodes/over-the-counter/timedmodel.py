import re
def enc(n):
 return bytes([n]) if n<128 else bytes([128+n%128])+enc(n>>7)
def read(s,i):
 n=0;k=0
 while s[i]>127:n+=(s[i]-128)<<k;i+=1;k+=7
 return n+(s[i]<<k),i+1
def fields(s):
 i=0
 while i<len(s):
  a=i;t,i=read(s,i)
  if t%8==0:v,i=read(s,i);continue
  if t%8==2:n,i=read(s,i);yield t//8,s[i:i+n],a,i+n;i+=n
  else:i+=4 if t%8==5 else 8
def msg(k,s):return enc(k*8+2)+enc(len(s))+s
raw=memoryview(open('kokoro-v1.0.onnx','rb').read())
g,a,b=next((v,a,b) for k,v,a,b in fields(raw) if k==7)
node=msg(1,msg(1,b'/encoder/Clip_output_0')+msg(2,b'duration')+msg(4,b'Identity'))
out=msg(12,msg(1,b'duration')+msg(2,msg(1,b'\x08\x01')))
with open('timed.onnx','wb') as f:
 for x in [raw[:a],enc(58),enc(len(g)+len(node)+len(out)),g,node,out,raw[b:]]:f.write(x)

