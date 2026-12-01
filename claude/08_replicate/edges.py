import sys
from PIL import Image
import numpy as np
D=np.asarray(Image.open('../materials/08_design/design_1440.png').convert('RGB')).astype(int)
S=np.asarray(Image.open('shot_1440.png').convert('RGB')).astype(int)
def runs(im,col,thr=40,y0=0,y1=None):
    y1=y1 or im.shape[0]; out=[]
    for y in range(y0+1,y1):
        if np.abs(im[y,col]-im[y-1,col]).sum()>thr: out.append(y)
    # compress consecutive
    c=[]
    for y in out:
        if not c or y-c[-1][1]>2: c.append([y,y])
        else: c[-1][1]=y
    return [a for a,b in c]
def hrun(im,row,thr=40):
    out=[]
    for x in range(1,im.shape[1]):
        if np.abs(im[row,x]-im[row,x-1]).sum()>thr: out.append(x)
    c=[]
    for x in out:
        if not c or x-c[-1][1]>2: c.append([x,x])
        else: c[-1][1]=x
    return [a for a,b in c]
mode=sys.argv[1]; v=int(sys.argv[2]); y0=int(sys.argv[3]) if len(sys.argv)>3 else 0; y1=int(sys.argv[4]) if len(sys.argv)>4 else None
if mode=='c':
    print('D',runs(D,v,y0=y0,y1=y1)); print('S',runs(S,v,y0=y0,y1=y1))
else:
    print('D',hrun(D,v)); print('S',hrun(S,v))
