from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import functools

FONTS={
 'sans':'/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf',
 'medium':'/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf',
 'semibold':'/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf',
 'bold':'/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf',
 'mono':'/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf',
 'mono-medium':'/usr/share/fonts/truetype/noto/NotoSansMono-Medium.ttf',
}
@functools.lru_cache()
def load(name):
    f=TTFont(FONTS[name]); return f, f.getBestCmap(), f.getGlyphSet(), f['head'].unitsPerEm, f['hmtx']
def width(s,size,font='sans',tracking=0):
    f,cmap,gs,upm,hmtx=load(font); w=0
    for ch in s:
        g=cmap.get(ord(ch),'.notdef'); w+=hmtx[g][0]/upm*size+tracking
    return w-tracking if s else 0
def text(s,x,y,size=14,font='sans',fill='#000',anchor='start',tracking=0,opacity=None):
    if not s: return ''
    f,cmap,gs,upm,hmtx=load(font); sc=size/upm; w=width(s,size,font,tracking)
    if anchor=='middle': x-=w/2
    elif anchor=='end': x-=w
    parts=[]; cx=0
    for ch in s:
        g=cmap.get(ord(ch),'.notdef')
        if ch!=' ':
            pen=SVGPathPen(gs); tp=TransformPen(pen,(sc,0,0,-sc,cx,0)); gs[g].draw(tp)
            d=pen.getCommands()
            if d: parts.append(d)
        cx+=hmtx[g][0]/upm*size+tracking
    o=f' opacity="{opacity}"' if opacity else ''
    return f'<path transform="translate({x:.2f} {y:.2f})" fill="{fill}"{o} d="{" ".join(parts)}"/>'
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')
