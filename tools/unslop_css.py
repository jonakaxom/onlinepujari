"""Rebuilds the legacy stylesheets onto the Online Pujari design tokens.

What it does to every rule (see tools/css/ux.css for the tokens it maps onto):
  colour      every literal colour -> one of the tokens (warm neutral ramp + one saffron accent + semantic green)
  gradients   hue gradients, washes and blobs removed; gradient text becomes solid text
  shadows     coloured glows removed; depth = --sh-1 / --sh-2 or a quiet ring
  spacing     padding / margin / gap snapped to the 4px scale
  type        font-size snapped to the type scale, weights 400-600, no tracking, no uppercase, no italic,
              no text-shadow; font families are set per role in ux.css (display serif for large headlines only)
  radius      snapped to the radius scale; pills become control radius
  motion      loops, hover lifts and blur removed; transitions use one easing and one duration token
  dark mode   legacy [data-theme=dark] rules dropped; the tokens flip instead
"""
import re,colorsys,tinycss2

# ---------- colour parsing ----------
COLOR_RE=re.compile(r'#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b|rgba?\((?:[^()]|\([^()]*\))*\)|hsla?\((?:[^()]|\([^()]*\))*\)|\b(?:white|black)\b')
def parse_color(s):
    s=s.strip().lower()
    if s=='white':return (255,255,255,1.0)
    if s=='black':return (0,0,0,1.0)
    if s.startswith('#'):
        h=s[1:]
        if len(h) in(3,4):h=''.join(c*2 for c in h)
        r,g,b=int(h[0:2],16),int(h[2:4],16),int(h[4:6],16);a=int(h[6:8],16)/255 if len(h)==8 else 1.0
        return (r,g,b,a)
    m=re.match(r'(rgba?|hsla?)\((.*)\)$',s,re.S)
    if not m:return None
    kind,body=m.groups();body=body.replace('var(--h)','285')
    parts=[p for p in re.split(r'[\s,/]+',body.strip()) if p]
    def num(p):
        return float(p[:-1])/100 if p.endswith('%') else float(p)
    try:
        if kind.startswith('rgb'):
            c=[(float(p[:-1])*2.55 if p.endswith('%') else float(p)) for p in parts[:3]]
            a=num(parts[3]) if len(parts)>3 else 1.0
            return (c[0],c[1],c[2],a)
        h=float(parts[0].replace('deg',''));sat=num(parts[1]);l=num(parts[2]);a=num(parts[3]) if len(parts)>3 else 1.0
        r,g,b=colorsys.hls_to_rgb((h%360)/360,l,sat);return (r*255,g*255,b*255,a)
    except Exception:return None
def hsl(c):
    h,l,s=colorsys.rgb_to_hls(c[0]/255,c[1]/255,c[2]/255);return h*360,s,l

DARK_CTX=re.compile(r'(?:^|[\s,>+~])(?:footer|\.ft(?![a-z])|\.ft-|\.cta2?(?![a-z0-9])|\.announce|\.dark\b)')
FG_PROPS={'color','fill','stroke','caret-color','text-decoration-color','-webkit-text-fill-color','text-decoration','accent-color'}
def role_of(prop):
    if prop in FG_PROPS:return 'fg'
    if prop.startswith('background'):return 'bg'
    if prop.startswith('border') or prop.startswith('outline') or prop in('column-rule','border-color'):return 'bd'
    if prop.startswith('--'):return 'bg'
    return None

def is_accent_hue(h,s):return s>=0.45 and (h<=55 or h>=345)
def is_green(h,s):return s>=0.3 and 90<=h<=170

def token_for(c,role,dark):
    r,g,b,a=c
    if a<0.04:return 'transparent'
    h,s,l=hsl(c)
    white=l>=0.97 and s<0.12
    acc=is_accent_hue(h,s)
    if role=='fg':
        if white:return 'var(--inv-text)' if dark else 'var(--on-acc)'
        if is_green(h,s) and l<0.7:return 'var(--pos-text)'
        if acc and l<0.78:return 'var(--inv-text)' if dark and l>0.6 else 'var(--acc-text)'
        if dark:return 'var(--inv-text)' if l>=0.75 else 'var(--inv-muted)'
        if l>=0.78:return 'var(--muted)'
        if l>=0.55:return 'var(--muted)'
        if l>=0.34:return 'var(--text-2)'
        return 'var(--text)'
    if role=='bd':
        if a<1 and dark:return 'var(--inv-hair)'
        if l<0.3 and dark:return 'var(--inv-hair)'
        if (acc or is_green(h,s)) and l<0.75 and s>=0.5 and a>=0.9:return 'var(--hair-2)'
        if l<0.3:return 'var(--hair-2)'
        return 'var(--hair)' if l>=0.8 else 'var(--hair-2)'
    # background
    if a<0.35:return 'transparent'
    if dark and l>=0.9 and a<1:return 'var(--inv-raised)'
    if l<0.30:return 'var(--inv-bg)'
    if acc and 0.28<=l<0.72 and s>=0.5:return 'var(--acc)'
    if is_green(h,s) and l<0.72 and s>=0.4:return 'var(--pos)'
    if l>=0.985:return 'var(--card)'
    if l>=0.95:return 'var(--bg)'
    if l>=0.78:return 'var(--raised)'
    return 'var(--raised)'

LEGACY_VAR={
 'ink':{'fg':'var(--text)','bg':'var(--inv-bg)','bd':'var(--hair-2)'},
 'mut':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair-2)'},
 'bg':{'fg':'var(--on-acc)','bg':'var(--bg)','bd':'var(--hair)'},
 'card':{'fg':'var(--card)','bg':'var(--card)','bd':'var(--hair)'},
 'soft':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair)'},
 'line':{'fg':'var(--muted)','bg':'var(--hair)','bd':'var(--hair)'},
 'dusk':{'fg':'var(--inv-text)','bg':'var(--inv-bg)','bd':'var(--inv-hair)'},
 'saf':{'fg':'var(--acc-text)','bg':'var(--acc)','bd':'var(--hair-2)'},
 'gold':{'fg':'var(--acc-text)','bg':'var(--acc)','bd':'var(--hair-2)'},
 'leaf':{'fg':'var(--pos-text)','bg':'var(--pos)','bd':'var(--hair-2)'},
 'g1':{'fg':'var(--acc-text)','bg':'var(--acc)','bd':'var(--hair-2)'},
 'g2':{'fg':'var(--acc-text)','bg':'var(--acc)','bd':'var(--hair-2)'},
 'g3':{'fg':'var(--acc-text)','bg':'var(--acc)','bd':'var(--hair-2)'},
 'a':{'fg':'var(--acc-text)','bg':'var(--acc)','bd':'var(--hair-2)'},
 'a1':{'fg':'var(--acc-text)','bg':'var(--acc)','bd':'var(--hair-2)'},
 'a2':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair-2)'},
 'a3':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair-2)'},
 'a4':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair-2)'},
 'a5':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair-2)'},
 'a6':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair-2)'},
 'hero1':{'fg':'var(--bg)','bg':'var(--bg)','bd':'var(--hair)'},'hero2':{'fg':'var(--bg)','bg':'var(--bg)','bd':'var(--hair)'},'hero3':{'fg':'var(--bg)','bg':'var(--bg)','bd':'var(--hair)'},
 'pri':{'fg':'var(--acc-text)','bg':'var(--acc)','bd':'var(--hair-2)'},
 'pri-h':{'fg':'var(--acc-h)','bg':'var(--acc-h)','bd':'var(--hair-2)'},
 'on-pri':{'fg':'var(--on-acc)','bg':'var(--acc)','bd':'var(--hair)'},
 'side':{'fg':'var(--text-2)','bg':'var(--card)','bd':'var(--hair)'},
 'on-side':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair)'},
 'ok':{'fg':'var(--pos-text)','bg':'var(--pos)','bd':'var(--hair-2)'},
 'bad':{'fg':'var(--neg)','bg':'var(--neg)','bd':'var(--hair-2)'},
 'warn':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair-2)'},
 'info':{'fg':'var(--text-2)','bg':'var(--raised)','bd':'var(--hair-2)'},
 'hbg':{'fg':'var(--text)','bg':'var(--hdr-bg)','bd':'var(--hair)'},
}
VAR_RE=re.compile(r'var\(\s*--([a-z0-9-]+)\s*(?:,\s*[^)]*)?\)')
LOCAL_KEEP={'shadow':'var(--sh-2)','wave':'none','r':'var(--r-ctl)'}
def map_legacy_vars(v,role,dark):
    def rep(m):
        n=m.group(1)
        if n in LEGACY_VAR and role in('fg','bg','bd'):
            t=LEGACY_VAR[n][role]
            if dark and role=='fg' and n in('gold','saf','a','a1','g1','g2'):return 'var(--inv-text)'
            return t
        if n in LOCAL_KEEP:return LOCAL_KEEP[n]
        return m.group(0)
    return VAR_RE.sub(rep,v)

def split_top(s,sep=','):
    out=[];depth=0;cur=''
    for ch in s:
        if ch=='(':depth+=1
        elif ch==')':depth-=1
        if ch==sep and depth==0:out.append(cur);cur=''
        else:cur+=ch
    out.append(cur);return out

def strip_functions(v,names):
    """remove gradient function calls from a value; returns (new value, list of first-colour strings found)"""
    firsts=[];out='';i=0
    pat=re.compile(r'(?:repeating-)?(?:linear|radial|conic)-gradient\(')
    while True:
        m=pat.search(v,i)
        if not m:out+=v[i:];break
        out+=v[i:m.start()];j=m.end();depth=1
        while j<len(v) and depth:
            depth+= (v[j]=='(')-(v[j]==')');j+=1
        body=v[m.end():j-1];firsts.append((body,));out+='\x00GRAD\x00';i=j
    return out,[f[0] for f in firsts]

def gradient_solid(body,dark):
    """a gradient becomes the colour of its first opaque hue stop, or nothing if it is a wash/mask/scrim"""
    stops=[p.strip() for p in split_top(body)]
    cols=[]
    for p in stops:
        m=COLOR_RE.search(p)
        if m:
            c=parse_color(m.group(0))
            if c:cols.append(c)
        elif 'var(--' in p:
            mv=VAR_RE.search(p)
            if mv and mv.group(1) in LEGACY_VAR:cols.append(mv.group(1))
    if not cols:return None
    if 'transparent' in body or any(isinstance(c,tuple) and c[3]<0.9 for c in cols):return None
    first=cols[0]
    if isinstance(first,str):return LEGACY_VAR[first]['bg']
    return token_for(first,'bg',dark)

def transform_color_value(v,role,dark):
    v=map_legacy_vars(v,role,dark)
    protected=[]
    def prot(m):protected.append(m.group(0));return f'\x01{len(protected)-1}\x01'
    v=re.sub(r'url\([^)]*\)',prot,v)
    v=COLOR_RE.sub(lambda m:(lambda c:token_for(c,role,dark) if c else m.group(0))(parse_color(m.group(0))),v)
    return re.sub(r'\x01(\d+)\x01',lambda m:protected[int(m.group(1))],v)

# ---------- scales ----------
FS=[12,13,14,15,16,18,20,24,28,32,36,40,48,56,64,72]
def snap_fs(px):
    if px<12:return 12
    return min(FS,key=lambda x:(abs(x-px),x))
def fmt_rem(px):
    r=px/16;s=('%.4f'%r).rstrip('0').rstrip('.');return s+'rem'
def snap_space_px(px):
    if abs(px)<=3:return px
    return int(round(px/4.0)*4)
LEN_RE=re.compile(r'(?<![\w.#-])(-?\d*\.?\d+)(px|rem)\b')
def snap_lengths(v):
    def rep(m):
        n=float(m.group(1));px=n*(16 if m.group(2)=='rem' else 1)
        s=snap_space_px(px)
        if m.group(2)=='rem':return fmt_rem(s) if s!=0 else '0'
        return f'{int(s)}px' if s!=0 else '0'
    return LEN_RE.sub(rep,v)
def snap_space(v):
    if 'calc(' in v or 'clamp(' in v or 'var(' in v:
        # snap only the plain lengths outside functions
        parts=[];depth=0;cur=''
        for ch in v:
            if ch=='(':
                if depth==0 and cur:parts.append(('t',cur));cur=''
                depth+=1;cur+=ch
            elif ch==')':
                depth-=1;cur+=ch
                if depth==0:parts.append(('f',cur));cur=''
            else:cur+=ch
        if cur:parts.append(('t',cur))
        return ''.join(snap_lengths(t) if k=='t' else t for k,t in parts)
    return snap_lengths(v)
def snap_radius_px(px):
    if px>=90:return 'var(--r-ctl)'
    if px<=0:return '0'
    if px<=4:return f'{int(px)}px'
    if px<=7:return '6px'
    if px<=11:return 'var(--r-ctl)'
    if px<=17:return 'var(--r-card)'
    return 'var(--r-panel)'
def snap_radius(v):
    if '%' in v and v.strip() in('50%','100%','50% 50%'):return '50%'
    def rep(m):
        n=float(m.group(1));px=n*(16 if m.group(2)=='rem' else 1);return snap_radius_px(px)
    return re.sub(r'(?<![\w.#-])(-?\d*\.?\d+)(px|rem)\b',rep,v)

def weight_fix(w):
    w=w.strip()
    if w in('600','700','800','900','bold','bolder'):return '600'
    return w

# ---------- shadows ----------
def transform_shadow(v,dark):
    if v.strip() in('none','inherit','initial'):return v
    keep=[];blur=0;ydim=0;has=False
    for sh in split_top(v):
        sh=sh.strip()
        if not sh:continue
        inset='inset' in sh
        nums=[float(x) for x in re.findall(r'(?<![\w.#-])(-?\d*\.?\d+)(?:px)?(?=\s|$)',re.sub(COLOR_RE,'',sh).replace('inset',''))]
        x,y,b,sp=(nums+[0,0,0,0])[:4] if len(nums)>=2 else (0,0,0,0)
        cm=COLOR_RE.search(sh);c=parse_color(cm.group(0)) if cm else None
        if b==0 and sp>0 and x==0 and y==0:   # ring (focus / outline look)
            if c and (is_accent_hue(*hsl(c)[:2]) or hsl(c)[2]<0.6) and c[3]>0.4 and hsl(c)[1]>0.3:col='var(--ring)'
            else:col='var(--hair-2)'
            keep.append(f'0 0 0 {int(sp) if sp==int(sp) else sp}px {col}');continue
        if inset or (b==0 and sp==0 and x==0 and y==0):continue
        has=True;blur=max(blur,b);ydim=max(ydim,abs(y))
    if has:keep.append('var(--sh-2)' if (blur>=20 or ydim>=8) else 'var(--sh-1)')
    return ','.join(keep) if keep else 'none'

# ---------- transitions ----------
TIME_RE=re.compile(r'^-?\d*\.?\d+m?s$')
GOOD_PROPS={'color','background','background-color','border-color','border','opacity','transform','fill','stroke','outline-color','visibility'}
def transform_transition(v):
    items=[]
    for it in split_top(v):
        toks=it.strip().split()
        if not toks:continue
        prop=toks[0]
        if prop in('none',):return 'none'
        if prop=='all':
            items+=['color var(--d) var(--ease)','background-color var(--d) var(--ease)','border-color var(--d) var(--ease)','opacity var(--d) var(--ease)','transform var(--d) var(--ease)'];continue
        if prop in GOOD_PROPS:items.append(f'{prop} var(--d) var(--ease)')
    return ','.join(dict.fromkeys(items)) if items else 'none'

SPACE_PROPS=re.compile(r'^(padding|margin)(-(top|right|bottom|left|block|inline)(-(start|end))?)?$|^(gap|row-gap|column-gap)$')
KILL={'letter-spacing','text-shadow','filter','backdrop-filter','-webkit-backdrop-filter','will-change','mix-blend-mode','font-variant-caps','animation-delay'}
SPINNER=re.compile(r'spin|loader|\.sp\b|busy|skel',re.I)

def transform_decl(name,value,sel,dark,rule_ctx):
    """returns list of (name,value) or [] to drop"""
    n=name.lower();v=value.strip()
    important=''
    if v.endswith('!important'):v=v[:-10].strip();important=' !important'
    def out(nm,val):return [(nm,val+important)]
    if n in KILL:return []
    if n.startswith('animation'):
        if n=='animation' and SPINNER.search(sel) and 'infinite' in v and 'spin' in v:return out(n,v)
        return []
    if n in('text-transform',):
        return [] if 'uppercase' in v else out(n,v)
    if n=='font-style':return [] if 'italic' in v or 'oblique' in v else out(n,v)
    if n=='font-family':return []     # families are set per role in ux.css
    if n=='font-weight':return out(n,weight_fix(v))
    if n=='font-size':
        m=re.fullmatch(r'(-?\d*\.?\d+)(px|rem)',v)
        if m:
            px=float(m.group(1))*(16 if m.group(2)=='rem' else 1);return out(n,fmt_rem(snap_fs(px)))
        mc=re.fullmatch(r'clamp\(([^,]+),([^,]+),([^)]+)\)',v)
        if mc:
            mx=re.fullmatch(r'(-?\d*\.?\d+)(rem|px)',mc.group(3).strip())
            if mx:
                px=float(mx.group(1))*(16 if mx.group(2)=='rem' else 1)
                tok='clamp(2.25rem,1.2rem + 3.6vw,4rem)' if px>=52 else 'clamp(1.75rem,1.2rem + 1.6vw,2.5rem)' if px>=34 else '1.5rem' if px>=26 else '1.25rem' if px>=19 else '1.125rem'
                return out(n,tok)
        me=re.fullmatch(r'(\d*\.?\d+)em',v)
        if me:
            e=float(me.group(1));return out(n,'.75rem' if e<0.8 else '.875rem' if e<0.95 else v)
        return out(n,v)
    if n=='font':
        mm=re.match(r'^(?:(italic|oblique)\s+)?(\d{3}|bold|normal)?\s*(\d*\.?\d+)(px|rem)(?:\s*/\s*([\d.]+(?:px|rem)?))?\s+(.*)$',v)
        res=[]
        if mm:
            px=float(mm.group(3))*(16 if mm.group(4)=='rem' else 1)
            res.append(('font-size',fmt_rem(snap_fs(px))))
            if mm.group(2) and mm.group(2) not in('normal',):res.append(('font-weight',weight_fix(mm.group(2))))
            if mm.group(5):res.append(('line-height',mm.group(5)))
        return [(a,b+important) for a,b in res]
    if n=='border-radius' or re.match(r'^border-(top|bottom)-(left|right)-radius$',n):return out(n,snap_radius(v))
    if SPACE_PROPS.match(n):return out(n,snap_space(v))
    if n=='transition':return out(n,transform_transition(v))
    if n=='transform' and re.search(r':(hover|focus|active)',sel) and not re.search(r'\.mm|\.menu|nav|dialog|dlg|toast|drawer|\.dd',sel) and not rule_ctx.get('has_vis'):
        return []
    if n in('box-shadow',):return out(n,transform_shadow(v,dark))
    if n=='text-decoration' and not COLOR_RE.search(v):return out(n,v)
    role=role_of(n)
    if role:
        if n.startswith('background') and re.search(r'gradient\(',v):
            stripped,bodies=strip_functions(v,None)
            parts=split_top(stripped)
            res=[]
            for p in parts:
                if '\x00GRAD\x00' in p:
                    body=bodies.pop(0) if bodies else ''
                    sol=gradient_solid(body,dark)
                    if sol and n=='background' and len(parts)==1:res.append(sol)
                    elif sol and n=='background-color':res.append(sol)
                    elif sol:res.append(('SOLID',sol))
                else:res.append(p)
            solids=[r[1] for r in res if isinstance(r,tuple)]
            rest=[r for r in res if not isinstance(r,tuple)]
            if n=='background-image':
                return out(n,','.join(rest)) if rest else out(n,'none')
            if rest:
                nv=','.join(rest)
                nv=transform_color_value(nv,'bg',dark)
                if solids:return out('background',nv)+ [('background-color',solids[0])]
                return out(n,nv)
            if solids:return out('background-color',solids[0])
            return out('background-image','none')
        if n.startswith('background') and n not in('background','background-color','background-image'):return out(n,v)
        if n in('border-image',):return []
        return out(n,transform_color_value(v,role,dark))
    if n.startswith('--'):
        return out(n,transform_color_value(v,'bg',dark)) if (COLOR_RE.search(v) or VAR_RE.search(v)) else out(n,v)
    if COLOR_RE.search(v) or 'var(--' in v:
        return out(n,transform_color_value(v,'fg',dark))
    return out(n,v)

def fix_pairs(decls,sel,dark):
    d=dict()
    for nm,v in decls:d[nm]=v
    bg=d.get('background-color') or d.get('background');fg=d.get('color')
    if bg and fg:
        b=bg.strip();f=fg.strip()
        if 'var(--acc)' == b.replace(' !important','') and f in('var(--text)','var(--text-2)','var(--muted)','var(--acc-text)','var(--inv-bg)'):
            decls=[(n,'var(--on-acc)') if n=='color' else (n,v) for n,v in decls]
        elif b.startswith('var(--inv-bg)') and f in('var(--text)','var(--text-2)','var(--muted)','var(--acc-text)'):
            decls=[(n,'var(--inv-text)') if n=='color' else (n,v) for n,v in decls]
        elif b.split()[0] in('var(--raised)','var(--card)','var(--bg)','var(--hair)') and f.startswith('var(--on-acc)'):
            decls=[(n,'var(--text-2)') if n=='color' else (n,v) for n,v in decls]
    return decls

def decls_text(decls):return ';'.join(f'{n}:{v}' for n,v in decls)

class Compiler:
    def __init__(s):s.keyframes={};s.anim_used=set()
    def selector_ok(s,sel):
        return not re.search(r'\[data-theme=["\']?dark["\']?\]',sel) and not re.search(r'\.dark\b(?!-)',sel)
    def rule(s,prelude,content,at_ctx=''):
        sel=tinycss2.serialize(prelude).strip()
        sels=[x.strip() for x in split_top(sel) if x.strip()]
        sels=[x for x in sels if s.selector_ok(x)]
        if not sels:return ''
        sel_s=','.join(sels)
        dark=bool(DARK_CTX.search(sel_s))
        decls=[(d.name,tinycss2.serialize(d.value).strip()+(' !important' if d.important else '')) for d in tinycss2.parse_declaration_list(content,skip_comments=True,skip_whitespace=True) if d.type=='declaration']
        # legacy token definitions are replaced by ux.css
        if sel_s.strip() in(':root','html'):decls=[(n,v) for n,v in decls if not n.startswith('--')]
        names={n.lower() for n,_ in decls}
        # gradient text -> solid text
        if any(n.lower() in('background-clip','-webkit-background-clip') and v.startswith('text') for n,v in decls):
            decls=[(n,v) for n,v in decls if not (n.lower().startswith('background') or n.lower()=='-webkit-text-fill-color')]
            if 'color' not in names:decls.append(('color','var(--text)'))
            else:pass
        ctx={'has_vis':bool(names&{'opacity','visibility','pointer-events'})}
        res=[]
        for n,v in decls:res+=transform_decl(n,v,sel_s,dark,ctx)
        res=fix_pairs(res,sel_s,dark)
        for n,v in res:
            if n=='animation':
                m=re.search(r'\b([a-z][\w-]*)\b',v)
        if not res:return ''
        return f'{sel_s}{{{decls_text(res)}}}'
    def sheet(s,css,top=True):
        out=[]
        for r in tinycss2.parse_stylesheet(css,skip_comments=True,skip_whitespace=True):
            if r.type=='qualified-rule':out.append(s.rule(r.prelude,r.content))
            elif r.type=='at-rule':
                k=r.lower_at_keyword
                if k in('media','supports'):
                    cond=tinycss2.serialize(r.prelude).strip()
                    if 'prefers-color-scheme' in cond and 'dark' in cond:continue
                    inner=s.sheet_rules(tinycss2.parse_rule_list(r.content,skip_comments=True,skip_whitespace=True)) if r.content else ''
                    if inner:out.append(f'@{k} {cond}{{{inner}}}')
                elif k=='font-face':out.append('@font-face{'+tinycss2.serialize(r.content).strip()+'}')
                elif k=='keyframes' or k.endswith('keyframes'):pass   # all loops removed; spinner keyframes live in ux.css
                elif k in('import','charset'):pass
                else:out.append('@'+k+' '+tinycss2.serialize(r.prelude).strip()+('{'+tinycss2.serialize(r.content)+'}' if r.content else ';'))
        return '\n'.join(x for x in out if x)
    def sheet_rules(s,rules):
        out=[]
        for r in rules:
            if r.type=='qualified-rule':out.append(s.rule(r.prelude,r.content))
            elif r.type=='at-rule' and r.lower_at_keyword in('media','supports'):
                cond=tinycss2.serialize(r.prelude).strip()
                if 'prefers-color-scheme' in cond and 'dark' in cond:continue
                inner=s.sheet_rules(tinycss2.parse_rule_list(r.content,skip_comments=True,skip_whitespace=True)) if r.content else ''
                if inner:out.append(f'@{r.lower_at_keyword} {cond}{{{inner}}}')
        return '\n'.join(x for x in out if x)

def compile_css(css):return Compiler().sheet(css)

if __name__=='__main__':
    import sys
    print(compile_css(open(sys.argv[1]).read()))
