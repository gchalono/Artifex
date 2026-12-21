import sys,os
from art import *

def wordmark(t,scale=1,x=0,y=0):
    b=[mark(x,y,72*scale,t)]
    b.append(text('Artifex',x+92*scale,y+62*scale,56*scale,'semibold',t['ink'],tracking=-1.3*scale))
    return b

def banner(t):
    b=[]
    b+=wordmark(t,1.05,0,6)
    b.append(text('Verification before delivery.',2,132,25,'medium',t['ink'],tracking=-.2))
    b.append(text('A coding-agent harness that tests, reviews, and gates software changes before they leave the run.',2,162,15,'sans',t['muted']))
    # lifecycle rule
    y=202; stages=['plan','code','verify','review','deliver']; xs=[2,180,358,536,714]
    b.append(f'<line x1="2" y1="{y}" x2="878" y2="{y}" stroke="{t["line"]}" stroke-width="1.2"/>')
    for i,(s,x) in enumerate(zip(stages,xs)):
        gate=s in('verify','review')
        b.append(f'<circle cx="{x+5}" cy="{y}" r="5" fill="{t["accent"] if gate else t["bg"]}" stroke="{t["accent"] if gate else t["line2"]}" stroke-width="1.6"/>')
        b.append(mono(f'0{i+1}  {s}',x,y+28,t,11.5,t['accent'] if gate else t['muted']))
    return svg(880,246,b,'Artifex — verification before delivery','A coding-agent harness that tests, reviews, and gates software changes before they leave the run. Plan, code, verify, review, deliver.')

def logo(t):
    return svg(360,84,wordmark(t,1,0,4),'Artifex','Artifex wordmark')
def symbol(t):
    return svg(128,128,[mark(16,16,96,t)],'Artifex symbol','A slab A whose crossbar is the verification gate.')
def social(t):
    # 1280x640, light paper, generous margin
    b=[f'<rect width="1280" height="640" fill="{t["bg"]}"/>']
    b.append(f'<rect x="0" y="0" width="1280" height="8" fill="{t["accent"]}"/>')
    b+= [mark(96,110,104,t), text('Artifex',232,196,80,'semibold',t['ink'],tracking=-1.8)]
    b.append(text('Verification before delivery.',98,292,38,'medium',t['ink'],tracking=-.3))
    b.append(text('A coding-agent harness that runs the tests itself, asks a fresh',98,344,22,'sans',t['muted']))
    b.append(text('reviewer to judge every criterion, and gates delivery on the record.',98,378,22,'sans',t['muted']))
    y=472; stages=['plan','code','verify','review','deliver']; xs=[98,318,538,758,978]
    b.append(f'<line x1="98" y1="{y}" x2="1182" y2="{y}" stroke="{t["line"]}" stroke-width="1.4"/>')
    for i,(s,x) in enumerate(zip(stages,xs)):
        gate=s in('verify','review')
        b.append(f'<circle cx="{x+6}" cy="{y}" r="6" fill="{t["accent"] if gate else t["bg"]}" stroke="{t["accent"] if gate else t["line2"]}" stroke-width="1.8"/>')
        b.append(mono(f'0{i+1}  {s}',x,y+36,t,15,t['accent'] if gate else t['muted']))
    b.append(mono('experimental research preview  ·  github.com/gchalono/Artifex',98,580,t,14,t['faint']))
    return svg(1280,640,b,'Artifex — verification before delivery','Social preview for the Artifex repository.')

if __name__=='__main__':
    import cairosvg
    os.makedirs('out',exist_ok=True)
    for th,t in THEMES.items():
        for n,fn in [('banner',banner),('logo',logo),('symbol',symbol)]:
            s=fn(t); open(f'out/{n}-{th}.svg','w').write(s)
            i=s.find('</desc>')+7; prev=s[:i]+f'\n<rect width="100%" height="100%" fill="{t["bg"]}"/>'+s[i:]
            open('/tmp/p.svg','w').write(prev); cairosvg.svg2png(url='/tmp/p.svg',write_to=f'out/{n}-{th}.png',output_width=1320 if n=='banner' else 720)
    s=social(LIGHT); open('out/social-preview.svg','w').write(s)
    cairosvg.svg2png(url='out/social-preview.svg',write_to='out/social-preview.png',output_width=1280,output_height=640)
    s=social(DARK); open('out/social-preview-dark.svg','w').write(s)
    print('ok')
