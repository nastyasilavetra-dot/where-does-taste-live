"""Small standard-library SVG helpers for the WDtL white-background figures.

No plotting dependency, private archive or browser is needed to regenerate SVGs.
All text stays selectable. Chrome/PDF rendering is a separate presentation step.
"""
from html import escape
import math

INK='#202830'
SECONDARY='#52616d'
GRID='#dce2e7'
BLUE='#376b91'
GRAY='#89959f'
PALE='#f1f4f6'
WHITE='#ffffff'
ORANGE='#a56f48'


def number(value):
    value=float(value)
    if not math.isfinite(value):raise ValueError('Nonfinite drawing coordinate')
    return ('%.3f'%value).rstrip('0').rstrip('.') if value else '0'


def linear(value,lo,hi,start,end):
    if hi<=lo:raise ValueError('Invalid plot domain')
    return start+(value-lo)/(hi-lo)*(end-start)


def heat_color(value,max_value=100):
    t=max(0.,min(1.,value/max_value))
    lo=(245,247,249);hi=(55,107,145)
    return '#'+''.join('%02x'%round(a+(b-a)*t)for a,b in zip(lo,hi))


def heat_text_color(value,max_value=100):
    color=heat_color(value,max_value)
    rgb=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb]
    luminance=.2126*v[0]+.7152*v[1]+.0722*v[2]
    return WHITE if 1.05/(luminance+.05)>=(luminance+.05)/.05 else '#000000'


class Canvas:
    def __init__(self,width=1440,height=850,title=''):
        self.width,self.height=width,height
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
            '<title>'+escape(title)+'</title>',
            '<style>text{font-family:Arial,Helvetica,sans-serif;font-variant-numeric:tabular-nums}line,polyline{stroke-linecap:round;stroke-linejoin:round}</style>',
            f'<rect width="{width}" height="{height}" fill="{WHITE}"/>']
    def text(self,x,y,s,size=22,fill=INK,anchor='start',weight='normal',rotate=None):
        transform='' if rotate is None else f' transform="rotate({number(rotate)} {number(x)} {number(y)})"'
        self.parts.append(f'<text x="{number(x)}" y="{number(y)}" font-size="{number(size)}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{transform}>'+escape(str(s))+'</text>')
    def multiline(self,x,y,lines,size=22,fill=INK,anchor='start',weight='normal',line_height=None):
        lh=line_height or size*1.35
        for i,line in enumerate(lines):self.text(x,y+i*lh,line,size,fill,anchor,weight)
    def line(self,x1,y1,x2,y2,stroke=GRID,width=1.5,dash=None):
        dashattr='' if not dash else f' stroke-dasharray="{dash}"'
        self.parts.append(f'<line x1="{number(x1)}" y1="{number(y1)}" x2="{number(x2)}" y2="{number(y2)}" stroke="{stroke}" stroke-width="{number(width)}"{dashattr}/>')
    def rect(self,x,y,w,h,fill=WHITE,stroke=None,sw=1.4):
        strokeattr='' if stroke is None else f' stroke="{stroke}" stroke-width="{number(sw)}"'
        self.parts.append(f'<rect x="{number(x)}" y="{number(y)}" width="{number(w)}" height="{number(h)}" fill="{fill}"{strokeattr}/>')
    def circle(self,x,y,r=5,fill=BLUE,stroke=None,sw=1.8):
        strokeattr='' if stroke is None else f' stroke="{stroke}" stroke-width="{number(sw)}"'
        self.parts.append(f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(r)}" fill="{fill}"{strokeattr}/>')
    def polyline(self,points,stroke=BLUE,width: float=2):
        points=' '.join(number(x)+','+number(y)for x,y in points)
        self.parts.append(f'<polyline points="{points}" fill="none" stroke="{stroke}" stroke-width="{number(width)}"/>')
    def polygon(self,points,fill=GRAY,stroke=None,sw=1.5):
        points=' '.join(number(x)+','+number(y)for x,y in points)
        strokeattr='' if stroke is None else f' stroke="{stroke}" stroke-width="{number(sw)}"'
        self.parts.append(f'<polygon points="{points}" fill="{fill}"{strokeattr}/>')
    def panel(self,x,y,letter,title):
        self.text(x,y,letter,size=24,weight='bold')
        self.text(x+36,y,title,size=24,weight='bold')
    def haxis(self,x,y,w,lo,hi,ticks,label='',formatter=None):
        self.line(x,y,x+w,y,stroke=SECONDARY,width=1.5)
        for value in ticks:
            px=linear(value,lo,hi,x,x+w);self.line(px,y,px,y+6,stroke=SECONDARY)
            self.text(px,y+28,formatter(value)if formatter else '%g'%value,size=20,fill=SECONDARY,anchor='middle')
        if label:self.text(x+w/2,y+59,label,size=21,fill=SECONDARY,anchor='middle')
    def vaxis(self,x,y,h,lo,hi,ticks,label='',formatter=None):
        self.line(x,y,x,y+h,stroke=SECONDARY,width=1.5)
        for value in ticks:
            py=linear(value,lo,hi,y+h,y);self.line(x-6,py,x,py,stroke=SECONDARY)
            self.text(x-13,py+7,formatter(value)if formatter else '%g'%value,size=20,fill=SECONDARY,anchor='end')
        if label:self.text(x-64,y+h/2,label,size=21,fill=SECONDARY,anchor='middle',rotate=-90)
    def heat_cell(self,x,y,w,h,value,max_value=100,label=None,outline=False,size=20):
        self.rect(x+1,y+1,w-2,h-2,fill=heat_color(value,max_value),stroke=INK if outline else None,sw=1.4)
        self.text(x+w/2,y+h/2+size*.35,'%.1f'%value if label is None else label,size=size,
                  fill=heat_text_color(value,max_value),anchor='middle')
    def colorbar(self,x,y,w,max_value,label):
        self.text(x,y-14,label,size=20,fill=SECONDARY)
        for i in range(30):self.rect(x+i*w/30,y,w/30+.3,14,fill=heat_color(i/29*max_value,max_value))
        for value in (0,max_value/2,max_value):
            self.text(linear(value,0,max_value,x,x+w),y+40,'%g'%value,size=20,fill=SECONDARY,anchor='middle')
    def finish(self):
        return '\n'.join(self.parts+['</svg>'])+'\n'
