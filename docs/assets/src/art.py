import sys
sys.path.insert(0,'.')
from textpath import text,width,esc

LIGHT=dict(bg='#FFFFFF',ink='#1B1E23',muted='#5A626E',faint='#8A929D',line='#D9DDE3',line2='#C3C9D1',
 panel='#F7F8F9',panel2='#EFF1F3',accent='#A8441F',accent_bg='#FAF0EB',good='#1F6B4A',good_bg='#EDF4F0',
 slate='#3E5568',slate_bg='#EEF2F5',warn='#8A5A12',warn_bg='#F8F2E4',inv='#1B1E23',inv_text='#F2F4F6',inv_muted='#AEB6BF')
DARK=dict(bg='#0D1117',ink='#E8EBEE',muted='#A3ABB6',faint='#7C858F',line='#2C333D',line2='#3D4653',
 panel='#141A22',panel2='#1A212C',accent='#E07C50',accent_bg='#2A1D16',good='#5FBF94',good_bg='#14241C',
 slate='#8FB0C9',slate_bg='#16202B',warn='#D9A94E',warn_bg='#26200F',inv='#E8EBEE',inv_text='#14181E',inv_muted='#4A535F')
THEMES={'light':LIGHT,'dark':DARK}

def mark(x,y,s,t,ink=None,acc=None):
    ink=ink or t['ink']; acc=acc or t['accent']; u=s/64
    # Slab A: two legs, apex gap, crossbar spanning inner gap only (the gate)
    # legs: left outer 6->24, inner 18->30 ; right mirrored. crossbar y 40-45 inner x approx
    return (f'<g transform="translate({x} {y}) scale({u:.4f})">'
      f'<path d="M6 58 L24 6 h6.5 L17 58 Z" fill="{ink}"/>'
      f'<path d="M33.5 6 H40 L58 58 H47 Z" fill="{ink}"/>'
      f'<rect x="11" y="39" width="42" height="6" fill="{acc}"/></g>')

def svg(w,h,body,title,desc,bg=None):
    b=f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n'
      f'<title id="t">{esc(title)}</title>\n<desc id="d">{esc(desc)}</desc>\n{b}\n'+"\n".join(body)+'\n</svg>\n')

def eyebrow(s,x,y,t,color=None,anchor='start'):
    return text(s.upper(),x,y,11,'semibold',color or t['accent'],anchor=anchor,tracking=1.6)
def label(s,x,y,t,size=12.5,color=None,anchor='start',font='sans'):
    return text(s,x,y,size,font,color or t['muted'],anchor=anchor)
def mono(s,x,y,t,size=11,color=None,anchor='start'):
    return text(s,x,y,size,'mono',color or t['muted'],anchor=anchor)

def card(x,y,w,h,t,fill=None,stroke=None,r=10,dash=None,sw=1.2):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill or t["panel"]}" stroke="{stroke or t["line"]}" stroke-width="{sw}"{d}/>'

def node(x,y,w,h,t,title,lines=(),kind='plain',title_size=15,align='left'):
    # kind: plain | controller(ink) | model(slate tint) | gate(accent tint) | external(dashed) | good | store
    fills={'plain':t['panel'],'controller':t['inv'],'model':t['slate_bg'],'gate':t['accent_bg'],'external':'none','good':t['good_bg'],'store':t['panel2'],'warn':t['warn_bg']}
    strokes={'plain':t['line'],'controller':t['inv'],'model':t['line2'],'gate':t['accent'],'external':t['line2'],'good':t['good'],'store':t['line'],'warn':t['warn']}
    tc=t['inv_text'] if kind=='controller' else t['ink']
    mc=t['inv_muted'] if kind=='controller' else t['muted']
    out=[card(x,y,w,h,t,fill=fills[kind],stroke=strokes[kind],dash='5 4' if kind=='external' else None,sw=1.4 if kind in('gate','good') else 1.2)]
    if kind=='gate':
        out.append(f'<rect x="{x}" y="{y+12}" width="3" height="{h-24}" rx="1.5" fill="{t["accent"]}"/>')
    tx=x+w/2 if align=='center' else x+16
    anch='middle' if align=='center' else 'start'
    if lines:
        total=title_size+8+len(lines)*16.5
        ty=y+(h-total)/2+title_size-2
    else:
        ty=y+h/2+title_size*0.36
    out.append(text(title,tx,ty,title_size,'semibold',tc,anchor=anch))
    for i,l in enumerate(lines):
        f='mono' if l.startswith('`') else 'sans'; s=l.replace('`','')
        out.append(text(s,tx,ty+10+(i+1)*16.5-6,11 if f=='mono' else 12,f,mc,anchor=anch))
    return '\n'.join(out)

def arrow(x1,y1,x2,y2,t,color=None,dash=None,sw=1.4,label_text=None,lx=None,ly=None,anchor='middle',lcolor=None,lsize=11.5):
    c=color or t['line2']; d=f' stroke-dasharray="{dash}"' if dash else ''
    # orthogonal if both differ: caller should use path; here straight + arrowhead oriented
    import math
    a=math.atan2(y2-y1,x2-x1); L=7; sp=0.42
    p1=(x2-L*math.cos(a-sp),y2-L*math.sin(a-sp)); p2=(x2-L*math.cos(a+sp),y2-L*math.sin(a+sp))
    out=[f'<line x1="{x1}" y1="{y1}" x2="{x2-2*math.cos(a):.1f}" y2="{y2-2*math.sin(a):.1f}" stroke="{c}" stroke-width="{sw}"{d}/>',
         f'<path d="M{x2} {y2} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z" fill="{c}"/>']
    if label_text:
        out.append(text(label_text,lx if lx is not None else (x1+x2)/2,ly if ly is not None else (y1+y2)/2-7,lsize,'medium',lcolor or t['muted'],anchor=anchor))
    return '\n'.join(out)

def elbow(points,t,color=None,dash=None,sw=1.4,label_text=None,lx=None,ly=None,anchor='middle',lcolor=None,head=True):
    c=color or t['line2']; d=f' stroke-dasharray="{dash}"' if dash else ''
    path='M'+' L'.join(f'{x} {y}' for x,y in points)
    out=[f'<path d="{path}" fill="none" stroke="{c}" stroke-width="{sw}"{d} stroke-linejoin="round"/>']
    if head:
        (x1,y1),(x2,y2)=points[-2],points[-1]
        import math; a=math.atan2(y2-y1,x2-x1); L=7; sp=0.42
        p1=(x2-L*math.cos(a-sp),y2-L*math.sin(a-sp)); p2=(x2-L*math.cos(a+sp),y2-L*math.sin(a+sp))
        out.append(f'<path d="M{x2} {y2} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z" fill="{c}"/>')
    if label_text:
        for i,l in enumerate(label_text.split('\n')):
            out.append(text(l,lx,ly+i*15,11.5,'medium',lcolor or t['muted'],anchor=anchor))
    return '\n'.join(out)

def caption(s,x,y,t,w=None,anchor='start'):
    return text(s,x,y,12,'sans',t['faint'],anchor=anchor)
def pill(x,y,s,t,color,bg):
    w=width(s.upper(),10,'semibold',1.2)+20
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="21" rx="10.5" fill="{bg}" stroke="{color}" stroke-width="1"/>\n'
            +text(s.upper(),x+w/2,y+14.5,10,'semibold',color,anchor='middle',tracking=1.2)),w
def wrap(s,maxw,size=12.5,font='sans'):
    words=s.split(); lines=[]; cur=''
    for w_ in words:
        c=(cur+' '+w_).strip()
        if width(c,size,font)<=maxw: cur=c
        else: lines.append(cur); cur=w_
    if cur: lines.append(cur)
    return lines
