import numpy as np,cv2 as cv,json,subprocess as sp,sys,os
from math import *
from PIL import Image,ImageDraw,ImageFont
from numba import njit
cv.setNumThreads(2)
def ease(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
@njit(cache=True)
def mesh(im,depth,p,col):
 H,W=depth.shape
 for j in range(len(p)-1):
  for i in range(p.shape[1]-1):
   for k in range(2):
    a=p[j+k,i+k];b=p[j,i+1];c=p[j+1,i]
    x,y,z=a
    if min(z,b[2],c[2])<.1:continue
    u,v=b[0]-x,b[1]-y
    r,s=c[0]-x,c[1]-y
    d=u*s-r*v
    if abs(d)<.00001:continue
    for Y in range(max(0,int(min(y,b[1],c[1]))),min(H,int(max(y,b[1],c[1]))+1)):
     for X in range(max(0,int(min(x,b[0],c[0]))),min(W,int(max(x,b[0],c[0]))+1)):
      l=((X-x)*s-(Y-y)*r)/d;m=((Y-y)*u-(X-x)*v)/d;n=1-l-m
      if min(l,m,n)<-.00001:continue
      Z=z*n+b[2]*l+c[2]*m
      if Z<depth[Y,X]:
       depth[Y,X]=Z
       for h in range(3):
        im[Y,X,h]=col[j+k,i+k,h]*n+col[j,i+1,h]*l+col[j+1,i,h]*m

N,L=json.load(open('timing.json'))
def a(*v):return np.array(v,float)
def yaw(t):return a([cos(t),0,sin(t)],[0,1,0],[-sin(t),0,cos(t)])
def roll(t):return a([cos(t),sin(t),0],[-sin(t),cos(t),0],[0,0,1])
def tilt(t):return a([1,0,0],[0,cos(t),sin(t)],[0,-sin(t),cos(t)])
def step(t,b,d):return ease((t-b)/d)
def bell(t,b,d):return exp(-((t-b)/d)**2)
def norm(v):return v/np.linalg.norm(v)
def shot(t):return max(0,np.searchsorted([l[0] for l in L],t,side='right')-1)
def vis(t,i):
 at,end,name,txt,ph=L[i]
 if t<at or t>end:return a(0,.043,0,0)
 out=a(0,.043,0,0);tot=1e-6;prev=' '
 for c,l,h in ph:
  if c in 'ˈˌː':c=prev
  else:prev=c
  q=t-at+.014
  if q<l-.065 or q>h+.07:continue
  w=exp(-(max(l-q,0,q-h)/.027)**2)
  if c in 'mpb':v=a(0,.039,0,0);w*=3
  elif c in 'uoʊɔwɒ':v=a(.026,.022,0,.009)
  elif c in 'æɑaʌɐ':v=a(.040,.047,.23,.019)
  elif c in 'fv':v=a(.009,.037,.8,.002)
  elif c in 'eiɪɛszʃʒθðtʧ':v=a(.014,.05,.60,.006)
  elif c in ' .,?!':v=a(0,.044,0,0)
  else:v=a(.019,.039,.17,.009)
  if h-l>.19 and q>l+.13:v*=a(max(0,1-(q-l-.13)*12),1,1,1)
  out+=w*v;tot+=w
 return (out-a(0,.043,0,0))/tot if tot>.001 else a(0,.043,0,0)
def mouth(img,p,dx,dy,v,who,mask=None):
 h,w,teeth,jaw=v
 if np.linalg.norm(dx)<28:return
 def shape(x,y,color):
  pts=np.round(p+np.outer(x,dx)+np.outer(y,dy)).astype('i')
  cv.fillPoly(img,[pts],color,cv.LINE_AA)
 x=np.linspace(-1,1,31);z=np.sqrt(1-x*x)
 crv=(.008 if who else -.004)*x*x+.004*x
 def band(top,bot,c):
  shape(np.r_[x,-x]*w,np.r_[crv+top,(crv+bot)[::-1]],c)
 band((.004+h*.31)*z,-(.003+h*.69)*z,(31,23,37))
 if h>.006 and teeth>.12:band((h*.31+.0003)*z,(h*.31-h*teeth)*z,(244,240,220))
 if h>.019:band(-h*.37*z,-h*.64*z,(177,86,70))
def project(p): 
 q=(p-eye)@V
 return np.column_stack((q[:,:2]*F/q[:,2:]+[360,480],q[:,2]))
def setcam(origin,aim,f):
 global eye,V,F
 eye=origin;F=f;w=norm(aim-eye);u=norm(np.cross([0,1,0],w));V=np.stack([u,np.cross(u,w),w],1)
@njit(cache=True)
def paint(img,z,pts,col,sh):
 offset=0
 for h,w in sh:
  n=h*w
  mesh(img,z,pts[offset:offset+n].reshape(h,w,3),col[offset:offset+n].reshape(h,w,3))
  offset+=n
actors=[dict(np.load('actor%d.npz'%i)) for i in range(2)]
def anchor(body,who):
 return body+a(.012 if who else .018,.10 if who else .079,-.154 if who else -.143)
def actor(j,t,i,img,depth):
 D=actors[j];sign=1-2*j
 at,end,name,line,_=L[i];speaking=(name=='W')==j
 age=t-at;u=age/(end-at)
 beat=bell(age,.24,.15)+.59*bell(age,.85,.16)
 punch=bell(age,.21,.16)-.62*bell(age,.023,.07)
 look=(.72 if speaking else .89)*sign
 screen=i in [13,14,15,17,18,19,21,29,30,33,34,35,40,41,42,43]
 if screen:look*=.38
 if i in (23,39,43) and j==0:look=.1+.48*step(age,.27,.21)
 if i in (8,24,38,46) and j:look=-.23
 yawhead=look+.034*cos(t*3+j)
 tip=(-.22 if screen else .01)+(-.11*beat if speaking else .06*sin(2.7*t))+.11*(i==23 or i==43)
 lean=sign*(.09+.042*sin(2*t+j))*(1 if speaking else -.55)
 if i in [19,23,37,43,45] and not j:lean=-.22*punch-.105
 facial=vis(t,i) if speaking else a(0,.043,0,0)
 jaw=facial[-1]
 base=a(-.477*sign,.86,.014)
 torso=yaw(sign*.24+.081*sin(t*2.5+j))@tilt(-.107*(screen or speaking)-.055*punch*speaking)
 bounce=.009*sin(t*4+j)+.026*punch*speaking
 neck=a(.02*sign, .602+bounce,-.04)@torso+base
 head=roll(lean)@tilt(tip)@yaw(yawhead)
 for k in range(4):
  key=str(k);X=D['x'+key+'0'];C=D['c'+key]
  if k==3:
   X=X.copy()
   X[:,1]-=jaw*np.clip((.17-X[:,1])*8,0,1)
   blink=max(bell(t,b+j*.38,.056) for b in [15,18,20.4,24,29,32,35,39,41,44,47,50,54,58,61,63,65,68,70.3,73.4,75.1])
   if blink>.01:
    q=X[:169*226];d=q[:,1]-(.201 if j else .189)
    q[:,1]-=d*np.exp(-(d/.037)**2)*(q[:,2]<-.065)*blink*.93
   X=X@head+neck
  else:
   if k:
    inside=k==(1 if j else 2)
    pose=2 if screen else (3 if i in (23,38,43,44,46) else 1+i%2*3)
    weight=(.82 if inside else .42) if speaking else .07
    if not j and i not in (18,19,21,23,29,33,37,39,43):weight*=.17
    if not inside and not j:weight*=.12
    if i==38 and j:weight=.97
    if i in [18,33,34] and inside:weight=1 if speaking else .17
    delay=.05 if inside else .135
    g=step(age,delay,.2)*(1-step(age,end-at-.28,.27))
    amp=weight*g*(.83+.17*sin(age*6))+(.022+.02*sin(t*4))
    X=X*(1-amp)+D['x'+key+str(pose)]*amp
    X[:,1]+=.022*punch*amp
   X=(X-a(0,.86,0))@torso+base+a(0,bounce,0)
  pts=project(X)
  if pts[:,0].max()<0 or pts[:,0].min()>720:continue
  paint(img,depth,pts,C,D['m'+key])
 p=(anchor(a(0,0,0),j)-a(0,jaw*.54,0))@head+neck
 o,r,y=project(np.array([p,p+head[0]*.02,p+head[1]*.02]))[:,:2]
 if 2<o[0]<718 and 2<o[1]<958:mouth(img,o,(r-o)*50,(y-o)*50,facial,j)
from functools import lru_cache
@lru_cache(None)
def font(sz,bold=True):
 return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd' if bold else 'arial')+'.ttf',sz)
cream='#fff2d2';ink='#281d25';red='#d93624';gold='#ffb02e'
def txt(d,p,s,n,c,anchor='mm',bold=True):d.text(p,s,font=font(n,bold),anchor=anchor,fill=c)
def burger(d,y):
 def pill(x,dy,w,h,c,r=28):
  d.rounded_rectangle((360-x,y+dy,360-x+w,y+dy+h),r,c,outline=ink,width=6)
 pill(209,61,418,83,'#df782c',36)
 pill(216,26,432,66,'#63271b')
 d.polygon([(139,y+28),(224,y+87),(359,y+38),(470,y+78),(584,y+25)],gold,ink,5)
 pill(216,-16,432,56,'#803624')
 pill(202,-40,404,39,red)
 for x in range(160,580,41):d.ellipse((x-18,y-65,x+39,y-21),'#80a53a',ink,4)
 d.pieslice((148,y-183,572,y+57),180,360,'#ffad39',ink,6)
 for k in range(17):
  x=207+((k*61)%298);z=y-100-(k*37)%52+int((x-360)**2/650)
  d.ellipse((x,z,x+14,z+6),cream)
def graphic(t,i):
 im=Image.new('RGB',(720,960),cream);d=ImageDraw.Draw(im)
 age=t-L[min(46,i)][0]
 if i==47:
  d.rectangle((0,0,720,960),ink)
  for x in [294,375]:d.rounded_rectangle((x,244,x+52,389),9,gold)
  txt(d,(360,485),'PAUSE',116,cream);txt(d,(360,584),'WEB DESIGN STUDIO',27,gold)
  txt(d,(360,847),'OVER THE COUNTER     /     01',18,cream)
 elif i<12:
  d.rectangle((0,0,720,960),red)
  txt(d,(360,158),'PAUSE    /    01',30,cream)
  txt(d,(360,285),'OVER THE',98,cream)
  txt(d,(360,387),'COUNTER',109,cream)
  burger(d,670-round(30*bell(t,13.12,.2)))
 elif i<25:
  txt(d,(360,90),'GARAGE GRILL',55,ink)
  d.line((65,155,655,155),ink,3)
  if i<18:
   y=245-int(145*min(age,3))
   for n,title in enumerate(['1986   The beginning','1987   The spatula','1988   A second spatula','1989   The very first bun','1990   The long drive']):
    top=y+243*n
    if top<170:continue
    txt(d,(66,top),title,39,red,'lm')
    for l in range(5):d.rounded_rectangle((69,top+48+22*l,629-(l*47)%165,top+55+22*l),4,'#a69279')
  else:
   txt(d,(360,342),'YOU’RE IN!',88,red)
   txt(d,(360,461),'The Garage Grill newsletter',39,ink)
   txt(d,(360,527),'will arrive every Tuesday.',37,ink)
   txt(d,(360,749),'Unsubscribe',28,ink,bold=False)
 else:
  d.rectangle((0,0,720,960),red)
  txt(d,(360,86),'GARAGE GRILL',42,cream)
  if i==40 or i==42:
   txt(d,(360,243),'NEW ORDER',70,cream);txt(d,(360,350),'# 001',110,gold)
   d.rounded_rectangle((63,491,657,810),35,cream)
   txt(d,(360,567),'PICKUP FOR',22,red)
   txt(d,(360,650),'KOLURIN' if i==42 else '•••••••',72,ink)
   txt(d,(360,742),'1 double    +    small fries',30,ink)
  else:
   txt(d,(360,202),'THE DOUBLE',88,cream)
   burger(d,458-int(30*step(age,0,.31)))
   if i>30 or age>.72:txt(d,(360,659),'Platform 4    /    2 min walk',35,cream)
   if i>30 or age>1.48:
    down=i==34 and age>.83
    d.rounded_rectangle((65,734,655,862),57,ink if down else gold)
    txt(d,(360,799),'READY IN 12 MIN' if down else 'ORDER PICKUP   →',43,cream if down else ink)
 return np.asarray(im)
cap=cv.VideoCapture('studio-wide-push.mp4')
wall=cv.GaussianBlur(cv.resize(cap.read()[1][:,:,::-1],(835,1485)),(11,11),3);cap.release()
def studio(t,i):
 start,end,w,txt0,_=L[i];dt=t-start
 if t>L[-1][1]+.57:return graphic(t,47)
 if t<14.28:return graphic(t,8)
 if i in [15,30,34] or (i==21 and dt>.57) or i==42:return graphic(t,i)
 close=i in (9,10,12,16,17,19,23,24,25,26,27,28,29,32,36,37,38,39,41,43,45,46)
 j=1 if w=='W' else 0
 sign=j*2-1
 if close:
  aim=a(.46*sign,1.51,-.06)
  origin=a(-.42*sign,1.49,-1.56+.087*step(dt,.0,1.15)+.16*(i in (23,38,43)))
  f=1210
 else:
  p=.16*sin(.54*t)
  aim=a(.035*sin(.93*t),1.295,-.07)
  origin=a(p,1.48,-2.58+.098*cos(.76*t))
  f=1160
 setcam(origin,aim,f)
 sx=(100 if j else 0) if close else 57
 img=wall[135:1095,sx:sx+720].copy()
 z=np.full((960,720),999.,float)
 for k in ([j] if close else [0,1]):actor(k,t,i,img,z)
 if not close:
  cv.rectangle(img,(0,737),(719,960),(173,105,65),-1)
  cv.rectangle(img,(0,740),(719,923),(238,193,136),-1)
  for b in range(11):cv.line(img,(0,740+b*17),(719,745+b*17),(211,167,111),1)
  x=int(444-166*step(t,32.87,.53)+150*step(t,55.90,.52))
  cv.ellipse(img,(x,832),(183,29),0,0,360,(188,136,93),-1)
  cv.fillConvexPoly(img,np.array([[x-138,636],[x+138,636],[x+122,835],[x-122,835]]),(42,39,44),cv.LINE_AA)
  cv.rectangle(img,(x-128,831),(x+128,841),(81,62,59),-1)
  for b in [-1,1]:cv.rectangle(img,(x+10*b-6,711),(x+10*b+6,752),(255,194,74),-1)
  if i>=40:
   cv.rectangle(img,(x-4,651),(x+4,659),(64,251,153),-1)
 return img
def stationload():
 global heads,cams,lenses
 heads=[]
 for j,o in enumerate([5138,5580]):
  p=np.load('cacheTurn/%d.npz'%j)['p'][:,o:o+6237].reshape(336,63,99,3)[...,[0,2,1]]
  p[...,2]*=-1;heads.append(p)
 cams=np.load('cacheTurn/cam.npy');lenses=np.load('cacheTurn/lens.npy')
def street(img,k,t,i):
 if t>12.67:return graphic(t,8)
 j=int(L[i][2]=='W')
 if not L[i][0]<=t<L[i][1] or (j==0 and 216<=k<274):return img
 setcam(cams[k,1],cams[k,0],lenses[k]*(960/36))
 h=heads[j][k]
 up=norm(h[55].mean(0)-h[8].mean(0));r=norm(h[30,74]-h[30,25]);forward=np.cross(up,r)
 p=h[14 if j else 11,49]+r*(.016 if j else .022)
 if forward@norm(eye-p)<.48:return img
 c,x,y=project(np.array([p,p+r*.02,p+up*.02]))[:,:2]
 u,v=(x-c)*50,(y-c)*50
 if not (0<c[0]<720 and 0<c[1]<960):return img
 mask=cv.imread('reversepasses/%03d-id.png'%k)
 if mask[int(c[1]),int(c[0]),2-j]<125:return img
 profile=vis(t,i)
 if profile[0]>.002:
  c+=v*(-.006 if j else -.002)
  if 216<=k<274:
   pts=np.array([c+u*x+v*y for x,y in [(-.066,.019),(.074,.034),(.051,-.022),(-.063,-.018)]])
   m=np.zeros(img.shape[:2],np.uint8)
   cv.fillConvexPoly(m,np.int32(pts),255)
   m=cv.GaussianBlur(m,(15,15),3)
   cv.copyTo(np.maximum(img,np.array([250,239,220],np.uint8)),m,img)
  mouth(img,c,u,v,profile,j)
 return img
if __name__=='__main__':
 stationload()
 movie=cv.VideoCapture('Turn.mp4')
 pipe=sp.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 720x960 -r 24 -i - -i Counter.wav -c:v libx264 -threads 3 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -b:a 144k -movflags +faststart Counter.mp4'.split(),stdin=sp.PIPE)
 for k in range(N):
  t=k/24;i=shot(t)
  if k<336:im=street(movie.read()[1][:,:,::-1].copy(),k,t,i)
  else:im=studio(t,i)
  if k%96==0:print(k,flush=True)
  if k in (222,360,397,511,677,881,976,1248,1408,1537,1669,1737,1839):cv.imwrite('shot%d.jpg'%k,im[:,:,::-1])
  pipe.stdin.write(im.tobytes())
 pipe.stdin.close();assert pipe.wait()==0

