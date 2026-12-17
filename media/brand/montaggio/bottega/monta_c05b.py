import sys,subprocess,json,cv2,numpy as np,librosa
from PIL import Image
import testi as T
W,H=1080,1920;raw=json.load(open('raw.json'))
def vid(p):
    c=cv2.VideoCapture(p);o=[]
    while 1:
        k,f=c.read()
        if not k:return o
        o.append(f if f.shape[0]==H else cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4))
v,_=librosa.load('voce_ok.wav',sr=16000)
def f(x):
    x=x+np.random.default_rng(0).standard_normal(len(x))*1e-3;m=librosa.feature.mfcc(y=x,sr=16000,n_mfcc=14,hop_length=160,n_fft=400);m=np.vstack([m,librosa.feature.delta(m)]);return (m-m.mean(1,keepdims=True))/(m.std(1,keepdims=True)+1e-6)
def mappa(w,a0,a1,v0,v1,c0,c1):
    a,_=librosa.load(w,sr=16000);D,wp=librosa.sequence.dtw(f(a[int(a0*16000):int(a1*16000)]),f(v[int(v0*16000):int(v1*16000)]),metric='euclidean',step_sizes_sigma=np.array([[1,1],[1,2],[2,1]]));wp=wp[::-1]
    t=np.arange(c0,c1+.1,1/30);m=np.interp(t,v0+wp[:,1]*.01,a0+wp[:,0]*.01);m=np.where(t<v0,np.maximum(0,a0-(v0-t)),m);m=np.where(t>v1,a1+(t-v1),m);return np.convolve(np.pad(m,3,mode='edge'),np.ones(7)/7,'valid')
R=lambda i:raw[i][0];E=lambda i:raw[i][1];cut=lambda i:round((E(i-1)+R(i))/2,3)
TOT=49.3;c=[0,cut(2),cut(3),cut(4),cut(8),cut(13),cut(16),cut(18),cut(22),cut(24),TOT]
m1=mappa('n1.wav',.43,3.60,0.03,E(1)+.05,0,c[1]);m8=mappa('k8.wav',.41,4.02,R(22)-.03,E(23)+.05,c[8],c[9]);m9=mappa('k9.wav',.55,7.22,R(24)-.03,E(26)+.05,c[9],TOT)
print(np.round(m8[::12],2),np.round(m9[::20],2))
VF=[x for x in('n1.mp4','n2.mp4','n3.mp4','k4.mp4','k5.mp4','k6.mp4','k6b.mp4','k7.mp4','k8.mp4','k9.mp4')];N=len(VF);V={}
LEN=[4.0,6.0,6.0,6.0,7.0,6.0,4.0,6.0,5.0,8.0]
DY=[0,0,85,0,55,0,0,0,0,0]
def src(i,t):
    if i==0:return m1[min(int(t*30),len(m1)-1)]
    if i==8:return m8[min(int(t*30),len(m8)-1)]
    if i==9:return m9[min(int(t*30),len(m9)-1)]
    d=c[i+1]-c[i];L=LEN[i]
    if i==2:return t+.3
    return t*min(1,(L-.05)/d) if d>L else t*min(1.12,(L-.05)/d)
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','muto3.mp4'],stdin=subprocess.PIPE)
for k in range(int(TOT*30)):
    t=k/30;i=max(j for j in range(N) if c[j]<=t)
    if i not in V:
        V.clear();V[i]=vid(VF[i])
        if i==2:V[i]=[f[:,::-1].copy() for f in V[i]]
    s=V[i][min(int(round(src(i,t-c[i])*24)),len(V[i])-1)]
    if DY[i]: s=cv2.warpAffine(s,np.float32([[1,0,0],[0,1,DY[i]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    if t>=c[i] and k%450==0: print(t,flush=True)
    ff.stdin.write(np.array(T.render(Image.fromarray(s[:,:,::-1]),t)).tobytes())
ff.stdin.close();ff.wait()
