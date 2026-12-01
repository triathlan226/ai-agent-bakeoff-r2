import sys
from PIL import Image
import numpy as np
D=np.asarray(Image.open('../materials/08_design/design_1440.png').convert('RGB')).astype(int)
S=np.asarray(Image.open('shot_1440.png').convert('RGB')).astype(int)
def bb(im,x0,y0,x1,y1,thr=90):
    reg=im[y0:y1,x0:x1]; bg=np.median(reg.reshape(-1,3),axis=0)
    m=np.abs(reg-bg).sum(2)>thr
    ys,xs=np.where(m)
    if len(xs)==0: return None
    return (x0+xs.min(), y0+ys.min(), x0+xs.max(), y0+ys.max())
boxes={
 'logo_text':(165,25,320,65),'nav':(500,30,1000,60),'cta_text':(1215,30,1310,60),'badge_text':(205,192,430,218),
 'h1_l1':(195,245,700,322),'h1_l2':(195,325,700,402),'p_l1':(195,420,760,450),'p_l2':(195,455,760,485),
 'btn1_text':(210,530,330,566),'btn2_text':(366,530,522,566),
 'stat_num':(222,630,440,685),'stat_lbl':(222,686,440,712),
 'sec1':(300,840,1140,900),'sec1sub':(300,905,1140,945),
 'feat_t':(150,1095,480,1135),'feat_p1':(150,1145,490,1175),'feat_p2':(150,1178,490,1205),'ico_txt':(160,1030,200,1070),
 'sec2':(300,1340,1140,1410),'sec2sub':(300,1415,1140,1455),
 'p_title':(150,1575,480,1612),'p_price':(150,1625,300,1685),'p_unit':(295,1650,400,1685),'p_li1':(150,1715,480,1742),'p_btn':(160,1850,460,1880),
 'h_tag':(560,1505,650,1532),'h_title':(560,1540,800,1575),'h_price':(560,1595,700,1660),'h_li1':(560,1680,880,1708),
 'q_l1':(195,2120,940,2170),'q_l2':(195,2175,940,2225),'av':(975,2095,1060,2180),'q_name':(975,2185,1200,2213),'q_meta':(975,2218,1200,2245),
 'foot_l':(115,2425,700,2460),'foot_r':(800,2425,1325,2460)}
for k,b in boxes.items():
    d=bb(D,*b); s=bb(S,*b)
    if d and s: print(f'{k:10s} D{d} S{s}  dx0={s[0]-d[0]} dy0={s[1]-d[1]} dw={(s[2]-s[0])-(d[2]-d[0])} dh={(s[3]-s[1])-(d[3]-d[1])}')
    else: print(k,d,s)
