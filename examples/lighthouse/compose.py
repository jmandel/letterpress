"""Run from the directory containing excerpt.txt and fonts/."""
from typeset import *
from check_type import audit
import cairosvg
A,B,L,R='Anton','Bevan','Lobster','Righteous'
X=1024
def caps(s,n=A,t=26):
    s=s.upper()
    w,h,items=shape(s,n,t)
    # Hang tails of commas partly outside the optical cap box.
    cap=shape('H',n)[1]
    h0=cap+max(0,h-cap)*.39
    def draw(x,y,z):
        scale=z/h0
        art.append(f'<g aria-label="{escape(s)}">')
        for key,dx,dy in items:
            f=.69 if n==B and key=="comma" else 1
            lift=5 if key=="comma" and s in ("SHAPE,","SANDS,") else 0
            place(n,key,x+(dx-w/2)*scale,y+(dy-h0/2)*scale-lift,0,scale*f)
        art.append('</g>')
    return w/h0,draw
a=caps
b=lambda s:caps(s,B)
r=lambda s:caps(s,R)
l=script
v=lambda s:up(s.upper(),A)
C=lambda *p:chain(*p,g=.145)
S=lambda *p:stack(*p,g=.045)
y=140
def row(p,w,g=0.16):
    global y
    ratio,draw=p
    h=w/ratio
    draw(X,y+h/2,h)
    y+=h+min(12,g*h)
def ornament(s,n,x,y,h,ang=0):
    settype(s,n,X+x,y,h=h,a=ang,ornament=True)
# Roof, lantern room and gallery
ornament('!',B,0,108,54,180)
row(b('The'),76)
row(b('rocky'),158)
row(a('ledge runs far'),222)
row(b('into the sea,'),298,.24)
row(a('and on its outer point,'),355)
row(b('some miles away,'),400)
row(C(v('the'),a('Lighthouse')),447)
row(b('lifts its massive masonry,'),530)
y+=4
light=y+79
for s in [-1,1]:
    ornament('I','DejaVuSans',s*187,light,158)
    ornament('I','DejaVuSans',s*118,light,158)
ornament('☀','DejaVuSans',0,light,150)
def beam(s,n,side):
    s=s.upper()
    w,h,glyphs=shape(s,n,36)
    # Exponential progression by distance along the run.
    k=side*1.22
    def project(x):
        return (np.exp(k*x/w)-1)/np.expm1(k)*644
    art.append(f'<g aria-label="{escape(s)}">')
    for key,dx,dy in glyphs:
        p=BoundsPen(font(n)[0]);font(n)[0][key].draw(p)
        mid=(p.bounds[0]+p.bounds[2])/2
        u=dx+mid
        scale=k/w*np.exp(k*u/w)/np.expm1(k)*644
        place(n,key,X+(224 if side>0 else -868)+project(u)-mid*scale,light+(dy-shape('H',n)[1]/2)*scale,0,scale)
    art.append('</g>')
beam('A pillar of fire by night,',A,-1)
beam('of cloud by day.',R,1)
y+=167
row(a('Even at this distance I can see the tides,'),657)
row(a('Upheaving, break unheard along its base,'),580,.23)
row(a('A speechless wrath, that rises and subsides'),495)
row(a('In the white lip and tremor of the face.'),422)
# Each nested group is read across, beginning with the leftmost stack.
tower=[
a('And as the evening'),
C(a('darkens,'),l('lo!')),
C(v('how'),b('bright,')),
C(l('Through'),S(a('the deep'),a('purple'))),
a('of the twilight air,'),
b('Beams'),
C(a('forth'),S(a('the sudden'),a('radiance'))),
C(S(b('of'),a('its')),b('light')),
a('With strange, unearthly'),
a('splendor in the glare!'),
C(b('Not one'),l('alone;')),
a('from each projecting cape'),
a('And perilous reef along'),
a("the ocean's verge, Starts"),
C(S(a('into life'),a('a dim,')),a('gigantic')),
b('shape,'),
a("Holding its lantern o'er"),
a('the restless surge.')]
start=y
for p in tower:row(p,366+(y-start)*.255,.18)

# The ledge
row(C(S(a('Like the'),a('great')),b('giant'),a('Christopher')),798)
row(a('it stands Upon the brink of the tempestuous wave,'),1030)
row(C(l('Wading'),S(a('far out among'),a('the rocks and')),b('sands,')),1260,.21)
row(a("The night-o'ertaken mariner to save."),1470)
def wave(s,n,t):
    s=s.upper()
    w,h,items=shape(s,n,t)
    xx=np.linspace(X-881,X+881,5000)
    yy=y+22*np.sin(5*pi*(xx-X+881)/1762-.7)
    z=np.r_[0,np.hypot(np.diff(xx),np.diff(yy)).cumsum()]
    angle=np.arctan2(np.gradient(yy),np.gradient(xx))
    scale=z[-1]/w
    art.append(f'<g aria-label="{escape(s)}">')
    for key,dx,dy in items:
        p=BoundsPen(font(n)[0]);font(n)[0][key].draw(p)
        mid=(p.bounds[0]+p.bounds[2])/2
        x,beta,ang=[np.interp((dx+mid)*scale,z,q) for q in (xx,yy,angle)]
        u,j=-mid*scale,(dy-shape("H",n)[1]/2)*scale
        place(n,key,x+u*cos(ang)-j*sin(ang),beta+u*sin(ang)+j*cos(ang),ang*180/pi,scale)
    art.append('</g>')
    return shape("H",n)[1]*scale
# Space the curved baselines by cap height, keeping the last comma clear.
y+=79
for i,s in enumerate(Path('excerpt.txt').read_text().strip().splitlines()[-4:]):
    n=[B,A,A,B][i]
    t=[38,95,152,38][i]
    w,_,_=shape(s.upper().strip(),n,t)
    y+=shape("H",n)[1]*1780/w/2
    y+=wave(s.strip(),n,t)/2+19
W,H=2048,3072

save('lighthouse.svg',W,H)


from xml.etree import ElementTree as ET
ET.register_namespace('','http://www.w3.org/2000/svg')
svg=ET.parse('lighthouse.svg')
svg.getroot().set('width','16in')
svg.getroot().set('height','24in')
svg.write('lighthouse.svg',encoding='utf-8')
audit('lighthouse.svg','fonts','excerpt.txt')
svg.getroot()[0].set('fill','#122F46')
for group in svg.getroot()[0]:
    if group.get('aria-label') in ('☀','A PILLAR OF FIRE BY NIGHT,','OF CLOUD BY DAY.'):
        group.set('fill','#DB5725')
svg.write('color.svg',encoding='utf-8')
cairosvg.svg2png(url='color.svg',write_to='proof.png',background_color='#fff8e8',output_width=3200,output_height=4800)

audit('color.svg','fonts','excerpt.txt')
from PIL import Image
with Image.open('proof.png') as im:
    im.save('proof.png',dpi=(200,200))
