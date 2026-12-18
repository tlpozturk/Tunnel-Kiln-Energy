# Drawing of the kiln and car (all five panels); run through 07_kiln_schematics.py.
from common import style, panel_letter
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Rectangle, Circle, Polygon
from scipy.interpolate import PchipInterpolator
style((8,7,7))
TXT='0.15'; FS=7; LINE='0.15'; THIN=0.6; ORANGE='#c8551b'; RED='#b2311f'; BLUE='#1f5fa8'; AMBER='#c98a00'; MAG='#8e3b8e'; GRN='#2f6b60'; STEEL='0.35'
T=lambda ax,x,y,s,**k: ax.text(x,y,s,fontsize=FS,color=TXT,**k)
R=lambda ax,x,y,w,h,ec=LINE,lw=0.7,**k: ax.add_patch(Rectangle((x,y),w,h,fill=False,ec=ec,lw=lw,**k))
L=93.0; wo=0.9; Wi=3.43
x_fire=(30.0,55.0); gx=np.linspace(x_fire[1]-1.8, x_fire[0]+1.8, 7); lx=np.linspace(3,19,6); fcx=np.linspace(23.2,28.2,4); fans=(61,71,81)
pv=np.array([652,668,669,739,841,871,875,814]); sp=np.array([715,715,720,820,875,875,875,840])
step=gx[0]-gx[1]; tcx=np.concatenate([[gx[0]+step],gx])
xs=[0,8,15,22,27,31,35,38,42,46,49,53,57,63,70,78,86,93]; Ts=[50,170,330,520,700,830,865,865,830,740,690,660,640,580,450,300,150,60]
xx=np.linspace(0,L,400); TT=PchipInterpolator(xs,Ts)(xx); m=(xx>=x_fire[0])&(xx<=x_fire[1])
def arrow_left(ax,x0,x1,y,label):
    ax.annotate('',xy=(x1,y),xytext=(x0,y),arrowprops=dict(arrowstyle='-|>,head_length=0.6,head_width=0.25',lw=1.1,color=TXT,shrinkA=0,shrinkB=0),annotation_clip=False)
    T(ax,(x0+x1)/2,y+45,label,ha='center',va='bottom')
FWI,FH=6.55,10.0
hS=2.30
XL,XR=-24.0,L+12.0; SPX=-13.0
fl,fr=0.30,7.12; hA,hB=1.46,1.22; yCD=0.05
fig=plt.figure(figsize=(FWI,FH))
def ax_in(x,y,w,h): return fig.add_axes([x/FWI,y/FH,w/FWI,h/FH])
CL=2760; FW=3430; rw=230
yb0,yb1,ym1,yt1,yd0,yd1=300,350,520,560,600,980
sxl,sxr=-62,CL+62; fxl,fxr=-112,FW+960; ylo,yhi=-200,yd1+2050
yB0=FH-0.25-hA-0.35-hS-0.62-hB
ap=ax_in(fl,FH-0.25-hA,fr-fl,hA); at=ax_in(fl,yB0,fr-fl,hB); asx=ax_in(fl,FH-0.25-hA-0.35-hS,fr-fl,hS)
for a_ in (ap,at,asx): a_.set_xlim(XL,XR)
# (b)
for yv in range(100,1001,100): at.axhline(yv,xmin=(0-XL)/(XR-XL),xmax=(L-XL)/(XR-XL),color='0.92',lw=0.5,zorder=0)
R(at,0,0,L,1000,ec='0.55',lw=0.7)
l1,=at.plot(xx,TT,color=AMBER,lw=1.5,zorder=3); at.plot(xx[m],TT[m],color=RED,lw=1.7,zorder=4)
for x in gx: at.plot([x,x],[0,1000],color=ORANGE,lw=0.7,ls=(0,(5,3)),zorder=2)
l2,=at.plot(tcx,sp,'o',ms=4,mfc='white',mec='0.2',mew=0.8,zorder=5); l3,=at.plot(tcx,pv,'o',ms=4,color='0.2',zorder=6)
T(at,np.mean(x_fire),1015,'Firing zone',ha='center',va='bottom')
arrow_left(at,-1,-11.5,480,'Kiln exit'); arrow_left(at,L+12,L+1,480,'Kiln entry')
at.set_ylim(0,1130); at.set_yticks([0,200,400,600,800,1000]); at.set_ylabel('Temperature (°C)')
at.spines['left'].set_position(('data',SPX)); at.spines['left'].set_bounds(0,1000)
at.set_xticks([0,20,40,60,80,93]); at.set_xticklabels(['93','73','53','33','13','0']); at.set_xlabel('Distance from car entry (m)')
for s_ in ('top','right'): at.spines[s_].set_visible(False)
at.spines['bottom'].set_bounds(SPX,XR)
leg=at.legend([l1,l3,l2],['ware temperature (schematic)','thermocouple reading','thermocouple setpoint'],loc='lower left',bbox_to_anchor=(0.0,1.0),ncol=3,frameon=False,fontsize=FS,handlelength=1.6,columnspacing=1.6,borderaxespad=0.2)
fig.canvas.draw(); r=fig.canvas.get_renderer()
bb=at.yaxis.label.get_window_extent(r)
LEFT_in=bb.x0/fig.dpi
xL_data=ap.transData.inverted().transform((bb.x0,0))[0]
xa=(LEFT_in-fl)/(fr-fl)
leg.set_bbox_to_anchor((xa,1.0),transform=at.transAxes)
at.set_title('Firing curve and control-panel thermocouples',loc='left',pad=16,x=xa)
# (a)
R(ap,0,-wo,L,Wi+2*wo,lw=0.9); ap.add_patch(Rectangle((0,0),L,Wi,fill=False,ec=LINE,lw=THIN,ls=(0,(6,3))))
R(ap,-6,-wo*0.6,6,Wi+1.2*wo,lw=THIN); R(ap,L,-wo*0.6,5,Wi+1.2*wo,lw=THIN)
ex,ey,es=xL_data,Wi/2-1.2,2.8
R(ap,ex,ey,4,es,ec=MAG,lw=0.9); ap.plot([ex,ex+4],[ey,ey+es],color=MAG,lw=0.7); ap.plot([ex,ex+4],[ey+es,ey],color=MAG,lw=0.7)
T(ap,ex,ey-0.3,'exit cooling\nfan',ha='left',va='top')
for k,x in enumerate(gx):
    col=AMBER if k==0 else RED
    ap.plot([x,x],[-wo*0.4,Wi+wo*0.4],color=col,lw=0.5,ls=(0,(4,2)))
    ap.plot([x]*9,np.linspace(0.3,Wi-0.3,9),'o',ms=3.0,color=col,mec='none')
    T(ap,x,Wi+wo+0.2,str(k+1),ha='center',va='bottom')
T(ap,np.mean(gx),Wi+wo+0.95,'firing groups',ha='center',va='bottom')
R(ap,lx[0]-1,Wi*0.5-0.3,lx[-1]-lx[0]+2,0.6,ec=BLUE,lw=0.9)
for x in lx: R(ap,x-0.9,Wi*0.5-0.75,1.8,1.5,ec=BLUE,lw=0.9)
T(ap,np.mean(lx),Wi+wo+0.2,'six-leg hot-air duct',ha='center',va='bottom')
R(ap,lx[-1]+0.9,Wi*0.5-0.3,fcx[-1]-lx[-1]+0.2,0.6,ec=BLUE,lw=0.9)
for x in fcx: R(ap,x-0.55,Wi*0.5-0.55,1.1,1.1,ec=BLUE,lw=0.9)
T(ap,np.mean(fcx),Wi+wo+0.2,'fast\ncooling',ha='center',va='bottom')
for x in fans: R(ap,x-1.4,Wi*0.5-0.85,2.8,1.7,ec=GRN,lw=0.9); ap.plot(x,Wi*0.5,'o',ms=6,mfc='none',mec=GRN,mew=0.7)
T(ap,71,Wi+wo+0.2,'3 circulation fans',ha='center',va='bottom')
R(ap,L-3.5,Wi*0.5-0.85,2.4,1.7,ec=STEEL,lw=0.9); T(ap,L-2.3,Wi+wo+0.2,'flue',ha='center',va='bottom')
ap.plot(gx[0]+3.0,-wo-0.6,'o',ms=3.5,color=AMBER,mec='none'); T(ap,gx[0]+3.8,-wo-0.6,'group 1: jet burners, spark ignition',ha='left',va='center')
ap.plot(gx[-1]-24.5,-wo-0.6,'o',ms=3.5,color=RED,mec='none'); T(ap,gx[-1]-23.7,-wo-0.6,'groups 2–7: direct burners',ha='left',va='center')
for x in gx: ap.plot([x,x],[-wo-1.25,-wo-0.95],color=ORANGE,lw=0.6,ls=(0,(5,3)),clip_on=False)
ap.set_ylim(-wo-1.25,Wi+wo+1.6); ap.axis('off')
ap.set_title('Plan of the 93 m tunnel kiln',loc='left',x=xa)

# (b) longitudinal section with cars
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import Polygon as Poly, Ellipse
S=asx; S.set_ylim(-1.35,4.45); S.axis('off')
cmapT=LinearSegmentedColormap.from_list('t',['#efe3c8','#e9b36e','#d8702f','#b2311f'])
Tf=PchipInterpolator(xs,Ts)
# data units per inch, to draw round wheels
ux=(XR-XL)/(fr-fl); uy=(4.45+1.35)/hS
def car(x0,w,T):
    col=np.array(to_rgb(cmapT((T-50)/(880-50)))); light=1-(1-col)*0.55
    S.add_patch(Rectangle((x0+0.25,0.30),w-0.5,0.14,fc='white',ec=ORANGE,lw=0.5))          # steel frame
    S.add_patch(Rectangle((x0,0.44),w,0.22,fc='#d9cfc0',ec=ORANGE,lw=0.5))               # refractory deck
    pw=(w-0.30)/2; nl=8; lh=1.25/nl
    for k_ in range(2):
        px=x0+0.10+k_*(pw+0.10)
        for j in range(nl):
            S.add_patch(Rectangle((px,0.66+j*lh),pw,lh,fc=light if j%2==0 else col,ec='none'))
        S.add_patch(Rectangle((px,0.66),pw,1.25,fill=False,ec=tuple(col*0.75),lw=0.5))
    ry=0.075; rx=ry/uy*ux
    for xw in (x0+0.75,x0+w-0.75):
        S.add_patch(Ellipse((xw,ry+0.005),2*rx,2*ry,fc='white',ec='0.2',lw=0.5))
    S.add_patch(Rectangle((x0+0.25,0.16),w-0.5,0.14,fc='none',ec=ORANGE,lw=0.4))
S.plot([-12,104],[0,0],color='0.35',lw=1.0)
from matplotlib.patches import FancyArrowPatch
def fan_sym(x,cy,ry,col):
    rx=ry/uy*ux
    S.add_patch(Ellipse((x,cy),2*rx,2*ry,fc='white',ec=col,lw=0.9,zorder=5))
    for a0 in (90,210,330):
        th=np.radians(np.array([a0-14,a0+14]))
        S.add_patch(Poly([[x,cy],[x+0.88*rx*np.cos(th[0]),cy+0.88*ry*np.sin(th[0])],[x+0.88*rx*np.cos(th[1]),cy+0.88*ry*np.sin(th[1])]],closed=True,fc=col,ec='none',alpha=0.85,zorder=6))
    return rx
def small_arrow(x,y0,y1,col):
    S.add_patch(FancyArrowPatch((x,y0),(x,y1),arrowstyle='-|>,head_length=2.0,head_width=1.3',lw=0.7,color=col,shrinkA=0,shrinkB=0,zorder=7))
def pipe(xs_,ys_,col,lw=2.6):
    S.plot(xs_,ys_,color=col,lw=lw,solid_capstyle='butt',zorder=3); S.plot(xs_,ys_,color='white',lw=lw-1.4,solid_capstyle='butt',zorder=3)
S.add_patch(Rectangle((0,2.3),L,0.35,fc='#cfc8b8',ec=LINE,lw=0.7))
S.add_patch(Rectangle((-6,2.3),6,0.2,fc='none',ec=LINE,lw=THIN)); S.add_patch(Rectangle((L,2.3),5,0.2,fc='none',ec=LINE,lw=THIN))
nc=33; w=L/nc
for i in range(nc):
    x0=i*w; car(x0+0.04,w-0.08,float(Tf(x0+w/2)))
car(99.3,w-0.08,40); car(-9.6,w-0.08,60)
T(S,99.3+w/2,2.05,'dried\nware',ha='center',va='bottom'); T(S,-9.6+w/2,2.05,'fired\nware',ha='center',va='bottom')
S.add_patch(Rectangle((gx[-1]-1.3,3.02),gx[0]-gx[-1]+2.6,0.2,fc='white',ec=RED,lw=0.9,zorder=4))
pipe([np.mean(gx),np.mean(gx)],[3.22,4.1],RED,lw=2.2)
T(S,np.mean(gx)+0.8,4.05,'gas and combustion air',ha='left',va='center')
for k,x in enumerate(gx):
    colk=AMBER if k==0 else RED
    S.plot([x,x],[2.3,3.02],color=colk,lw=1.0)
    S.add_patch(Rectangle((x-0.45,2.65),0.9,0.16,fc=colk,ec='none'))
    S.add_patch(Poly([[x-0.75,2.3],[x+0.75,2.3],[x,2.0]],closed=True,fc=colk,ec='none'))
for x in lx:
    pipe([x,x],[2.65,3.62],BLUE)
    S.add_patch(Rectangle((x-0.55,2.65),1.1,0.12,fc=BLUE,ec='none'))
    small_arrow(x,1.97,2.27,BLUE)
S.add_patch(Rectangle((lx[0]-1,3.62),fcx[-1]-lx[0]+2,0.26,fc='white',ec=BLUE,lw=0.9,zorder=4))
for x in fcx:
    pipe([x,x],[2.65,3.62],BLUE,lw=2.0)
    S.add_patch(Rectangle((x-0.4,2.65),0.8,0.12,fc=BLUE,ec='none'))
    small_arrow(x,1.97,2.27,BLUE)
T(S,np.mean(fcx),3.95,'fast cooling',ha='center',va='bottom')
T(S,np.mean(lx),3.95,'six legs',ha='center',va='bottom')
pipe([lx[0]-1,lx[0]-3.0,lx[0]-3.0],[3.75,3.75,4.25],BLUE)
S.add_patch(FancyArrowPatch((lx[0]-3.0,4.2),(lx[0]-3.0,4.42),arrowstyle='-|>,head_length=2.6,head_width=1.6',lw=1.0,color=BLUE,shrinkA=0,shrinkB=0))
T(S,lx[0]-3.9,4.3,'to dryer',ha='right',va='center')
from matplotlib.patches import FancyArrowPatch, Arc
for x in fans:
    # housing on the roof, suction and return ducts
    S.add_patch(Rectangle((x-1.9,2.65),3.8,0.22,fc='white',ec=GRN,lw=0.8))
    for dx,y0,y1 in ((-1.25,2.87,2.03),(1.25,2.03,2.87)):
        S.plot([x+dx-0.32,x+dx-0.32],[2.3,2.65],color=GRN,lw=0.6); S.plot([x+dx+0.32,x+dx+0.32],[2.3,2.65],color=GRN,lw=0.6)
        S.add_patch(FancyArrowPatch((x+dx,y0),(x+dx,y1),arrowstyle='-|>,head_length=2.2,head_width=1.4',lw=0.8,color=GRN,shrinkA=0,shrinkB=0))
    # fan wheel: circle with three blades
    ry=0.30; rx=ry/uy*ux; cy=3.32
    S.plot([x,x],[2.87,cy-ry],color=GRN,lw=0.8)
    S.add_patch(Ellipse((x,cy),2*rx,2*ry,fc='white',ec=GRN,lw=0.9))
    for a0 in (90,210,330):
        th=np.radians(np.array([a0-14,a0+14]))
        S.add_patch(Poly([[x,cy],[x+0.88*rx*np.cos(th[0]),cy+0.88*ry*np.sin(th[0])],[x+0.88*rx*np.cos(th[1]),cy+0.88*ry*np.sin(th[1])]],closed=True,fc=GRN,ec='none',alpha=0.85))
    S.add_patch(Ellipse((x,cy),0.25*rx,0.25*ry,fc='white',ec=GRN,lw=0.6))
    # curved arrow showing the loop: down into the kiln, along it, back up
    import matplotlib.patheffects as pe
    fa=FancyArrowPatch((x-1.25,2.03),(x+1.25,2.03),connectionstyle='arc3,rad=1.0',arrowstyle='-|>,head_length=2.4,head_width=1.6',lw=1.1,color=GRN,shrinkA=0,shrinkB=0,zorder=6)
    fa.set_path_effects([pe.withStroke(linewidth=2.4,foreground='white')]); S.add_patch(fa)
cxh=L-2.3
S.add_patch(Poly([[cxh-1.5,2.65],[cxh+1.5,2.65],[cxh+1.0,3.95],[cxh-1.0,3.95]],closed=True,fc='#e6e2da',ec=STEEL,lw=0.9,zorder=4))
for dx,dy,rr in ((0.0,4.08,0.09),(0.9,4.2,0.11),(2.0,4.3,0.1)):
    S.add_patch(Ellipse((cxh+dx,dy),2*rr/uy*ux,2*rr,fc='white',ec='0.55',lw=0.6,zorder=5))
small_arrow(cxh,1.97,2.27,STEEL)
T(S,cxh-1.9,3.3,'flue',ha='right',va='center')
rxf=fan_sym(xL_data+2.3,1.25,0.28,MAG)
S.annotate('',xy=(-11.2,1.25),xytext=(xL_data+2.3+rxf,1.25),arrowprops=dict(arrowstyle='-|>,head_length=0.5,head_width=0.2',lw=1.0,color=BLUE,shrinkA=0,shrinkB=0))
T(S,xL_data,1.62,'ambient\ncooling air',ha='left',va='bottom')
for (x0,x1,c,lab) in ((0,x_fire[0],'#dbe6ef','Cooling'),(x_fire[0],x_fire[1],'#f3cdbd','Firing'),(x_fire[1],L,'#efe6d3','Preheating')):
    S.add_patch(Rectangle((x0,-0.48),x1-x0,0.36,fc=c,ec='none')); T(S,(x0+x1)/2,-0.30,lab,ha='center',va='center')
S.annotate('',xy=(L,-0.78),xytext=(0,-0.78),arrowprops=dict(arrowstyle='-|>,head_length=0.5,head_width=0.2',lw=1.0,color=BLUE,shrinkA=0,shrinkB=0))
S.text(-1.5,-0.78,'gas flow',ha='right',va='center',fontsize=FS,color=BLUE)
S.annotate('',xy=(0,-1.2),xytext=(L,-1.2),arrowprops=dict(arrowstyle='-|>,head_length=0.5,head_width=0.2',lw=1.0,color=TXT,shrinkA=0,shrinkB=0))
T(S,-1.5,-1.2,'car movement',ha='right',va='center')
S.set_title('Longitudinal section with kiln cars (vertical scale exaggerated)',loc='left',x=xa)

# (c, d) one scale
gap=0.30; avail=fr-LEFT_in-gap
s=((sxr-sxl)+(fxr-fxl))/avail; hCD=(yhi-ylo)/s
ac=ax_in(LEFT_in,yCD,(sxr-sxl)/s,hCD); af=ax_in(LEFT_in+(sxr-sxl)/s+gap,yCD,(fxr-fxl)/s,hCD)
for a_,(x0,x1) in ((ac,(sxl,sxr)),(af,(fxl,fxr))): a_.set_xlim(x0,x1); a_.set_ylim(ylo,yhi); a_.axis('off')
def packet(ax,x0,y0,w,h,ncol,nrow,perf0=0):
    rh=h/nrow
    for r_ in range(nrow):
        yy=y0+r_*rh; perf=(r_%2==perf0); n=7 if perf else 5; cw=w/n
        for c in range(n):
            R(ax,x0+c*cw,yy,cw,rh,ec=AMBER,lw=0.5)
            if perf:
                for a_ in np.linspace(x0+c*cw+cw*0.22,x0+(c+1)*cw-cw*0.22,3):
                    for b_ in np.linspace(yy+rh*0.25,yy+rh*0.75,3): ax.add_patch(Rectangle((a_-cw*0.06,b_-rh*0.08),cw*0.12,rh*0.16,fc=AMBER,ec='none',alpha=0.75))
def deck(ax,x0,w):
    R(ax,x0,yd0,w,yd1-yd0-50,ec=ORANGE,lw=0.9); ax.add_patch(Rectangle((x0,yd1-50),w,50,fill=False,ec=ORANGE,lw=0.6,hatch='////'))
ac.plot([sxl,sxr],[0,0],color='0.45',lw=0.8,ls=(0,(10,4)))
R(ac,40,yb0,CL-80,yb1-yb0,ec=ORANGE,lw=0.8); R(ac,40,yb1,CL-80,ym1-yb1,ec=ORANGE,lw=0.9); R(ac,0,ym1,CL,yt1-ym1,ec=ORANGE,lw=0.8)
for x in np.linspace(260,CL-260,7): R(ac,x-25,yt1,50,yd0-yt1+40,ec=ORANGE,lw=0.6)
deck(ac,0,CL)
for x0,sgn in ((0,-1),(CL,1)):
    ac.plot([x0,x0+sgn*60,x0+sgn*60,x0+sgn*20],[yd0+120,yd0+120,yb0-20,yb0-80],color=ORANGE,lw=0.9)
for x in (560,CL-560):
    ac.add_patch(Circle((x,rw),rw+40,fill=False,ec=STEEL,lw=0.6,ls=(0,(4,2))))
    ac.add_patch(Circle((x,rw),rw,fill=False,ec=LINE,lw=0.9)); ac.add_patch(Circle((x,rw),rw*0.82,fill=False,ec=LINE,lw=0.5))
    R(ac,x-90,rw-45,180,90,lw=0.8); R(ac,x-60,rw-25,120,50,lw=0.5)
    for dx in (-70,70): ac.add_patch(Circle((x+dx,rw-35),12,fill=False,ec=LINE,lw=0.5))
    R(ac,x-130,yb0-20,260,yb1-yb0+20,ec=ORANGE,lw=0.6)
packet(ac,180,yd1,1100,1620,5,10,perf0=1); packet(ac,CL-180-1100,yd1,1100,1620,5,10,perf0=1)
ac.plot([CL/2,CL/2],[-150,yd1+1620+100],color=RED,lw=0.6,ls=(0,(12,3,2,3)))
for x in (560,CL-560): ac.plot([x,x],[-80,yb1+80],color=RED,lw=0.5,ls=(0,(8,3,2,3)))
ac.annotate('',xy=(0,yd1+1800),xytext=(CL,yd1+1800),arrowprops=dict(arrowstyle='<|-|>,head_length=0.4,head_width=0.15',lw=0.6,color=TXT,shrinkA=0,shrinkB=0)); T(ac,CL/2,yd1+1850,'2,760 mm',ha='center',va='bottom')
ac.set_title('Kiln car, side view',loc='left')
af.plot([fxl,FW+110],[0,0],color='0.45',lw=0.8,ls=(0,(10,4)))
R(af,60,yb1,FW-120,ym1-yb1,ec=ORANGE,lw=0.9); R(af,-40,ym1,FW+80,yt1-ym1,ec=ORANGE,lw=0.8)
deck(af,0,FW)
for x0,sgn in ((-40,-1),(FW+40,1)):
    af.plot([x0,x0,x0+sgn*40,x0+sgn*70],[ym1,yb0-60,yb0-110,yb0-200],color=ORANGE,lw=1.0)
    af.plot([x0-sgn*25,x0-sgn*25],[ym1,yb0-40],color=ORANGE,lw=0.5)
for xr in (700,FW-700):
    R(af,xr-210,yb0-140,420,yb1-yb0+150,ec=STEEL,lw=0.5)
    R(af,xr-35,10,70,2*rw-10,lw=0.9); R(af,xr-55,10,110,40,lw=0.6)
    for s_ in (-1,1): R(af,xr+s_*55+(0 if s_>0 else -110),rw-50,110,100,lw=0.7); R(af,xr+s_*165+(0 if s_>0 else -40),rw-30,40,60,lw=0.5)
    af.plot([xr-170,xr+170],[rw,rw],color=LINE,lw=0.5)
    rx=xr; af.add_patch(Polygon([[rx-45,0],[rx+45,0],[rx+15,-25],[rx+15,-95],[rx+50,-120],[rx-50,-120],[rx-15,-95],[rx-15,-25]],closed=True,fill=False,ec=AMBER,lw=0.8))
cx=FW/2
af.add_patch(Polygon([[cx-90,yb1-40],[cx+90,yb1-40],[cx+90,yb1-80],[cx+20,yb1-80],[cx+20,yb0-150],[cx+90,yb0-150],[cx+90,yb0-190],[cx-90,yb0-190],[cx-90,yb0-150],[cx-20,yb0-150],[cx-20,yb1-80],[cx-90,yb1-80]],closed=True,fill=False,ec=LINE,lw=0.7))
pw=1000; pg=(FW-3*pw)/4
for i in range(3): packet(af,pg+i*(pw+pg),yd1,pw,1620,5,10)
af.plot([cx,cx],[-150,yd1+1620+100],color=RED,lw=0.6,ls=(0,(12,3,2,3)))
af.annotate('',xy=(0,yd1+1800),xytext=(FW,yd1+1800),arrowprops=dict(arrowstyle='<|-|>,head_length=0.4,head_width=0.15',lw=0.6,color=TXT,shrinkA=0,shrinkB=0)); T(af,cx,yd1+1850,'3,430 mm (kiln inner width)',ha='center',va='bottom')
T(af,FW+200,yd1+800,'6 packets\n2,100 blocks\n≈ 6.6 t',ha='left',va='center')
af.set_title('Kiln car, front view',loc='left')
# panel letters: a, b, c in one column, d beside its title
fig.canvas.draw(); r=fig.canvas.get_renderer()
xlet=(LEFT_in-0.22)/FWI
for ax_,let in ((ap,'a'),(asx,'b'),(at,'c'),(ac,'d'),(af,'e')):
    tb=ax_._left_title.get_window_extent(r)
    x_=xlet if let!='e' else (tb.x0/fig.dpi-0.22)/FWI
    fig.text(x_,(tb.y0+tb.y1)/2/fig.dpi/FH,let,fontsize=9,fontweight='bold',color='black',va='center',ha='left')
# Methods:
# 1. Plan of the plant's 93 m tunnel kiln (inner width 3.43 m) redrawn after the plant's AutoCAD kiln diagram: 7 firing groups of 9 roof burners (group 1 jet burners with spark ignition), 3 circulation fans over the preheating zone, six-leg hot-air duct over the cooling zone with the fast-cooling openings next to the firing zone, both ducted to the dryer, flue at the car entry, exit cooling fan.
# 1b. Longitudinal section: the 33 cars in the kiln, a dried car at the entry and a fired car at the exit; ware shaded by the schematic ware temperature of panel c at each car position, in alternating layers; burners with their manifold, the six legs and the fast-cooling openings joined to one duct to the dryer, circulation fans and flue at the plan positions; vertical scale exaggerated.
# 2. Points: readings and setpoints of the 8 firing-zone thermocouples on the kiln control panel, placed in panel order from the preheating side (positions assumed); line: schematic ware-temperature curve drawn through them.
# 3. Kiln car redrawn after the plant's AutoCAD car drawing at one common scale for side and front views: car length 2,760 mm, frame, sand-seal skirts, wheel sets with axle boxes, central guide and rails; six packets of the 13.5 block (2,100 blocks, about 6.6 t). Undercarriage dimensions approximate.
pass
pass
plt.close(fig)