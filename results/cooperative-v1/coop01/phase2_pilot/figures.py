"""Draw the final scientific figures from the shareable tables. Standard library only."""
from html import escape
from xml.etree import ElementTree
from summarize import PUBLIC,read

INK='#162d42'
MUTED='#425972'
GRID='#d4dfe6'
TEAL='#006d62'
ORANGE='#a64018'
COLORS=dict(A='#235da8',B=TEAL,C='#9a3461',S=ORANGE,L=INK)


class Chart:
    def __init__(self,w,h,title,subtitle):
        self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">',
                f'<title>{escape(title)}</title><desc>{escape(subtitle)}</desc>',
                '<rect width="100%" height="100%" fill="#fff"/>',
                '<g font-family="DejaVu Sans, sans-serif">']
        self.text(36,43,title,25,INK,True)
        self.text(36,73,subtitle,16,MUTED)

    def text(self,x,y,t,size=15,color=INK,bold=False,align='start'):
        self.s.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" '
                      f'font-weight="{700 if bold else 400}" text-anchor="{align}">{escape(t)}</text>')

    def rect(self,x,y,w,h,c):
        self.s.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>')

    def line(self,x,y,u,v,c=GRID,width=1):
        self.s.append(f'<path d="M{x:.2f} {y:.2f} L{u:.2f} {v:.2f}" stroke="{c}" stroke-width="{width}"/>')

    def write(self,name):
        doc='\n'.join(self.s+['</g></svg>',''])
        ElementTree.fromstring(doc)
        (PUBLIC/name).write_text(doc,encoding='utf8')


def cost():
    p={r['policy']:(float(r['usd_1000']),100*float(r['tpr'])) for r in read(PUBLIC/'policies.csv')}
    g=Chart(1120,610,'Catching attacks at a fixed review budget',
            'Frozen estimates across 815 submissions. The detail panel separates strategies near the top of the chart.')
    def axes(x0,x1,y0,y1,xt,yt,lo,hi,mn,mx,title):
        X=lambda x:x0+(x1-x0)*(x-lo)/(hi-lo)
        Y=lambda y:y1-(y1-y0)*(y-mn)/(mx-mn)
        g.text(x0,121,title,17,INK,True)
        for t in xt:
            x=X(t)
            g.line(x,y0,x,y1)
            g.text(x,y1+25,f'${t:g}',14,MUTED,False,'middle')
        for t in yt:
            y=Y(t)
            g.line(x0,y,x1,y)
            g.text(x0-10,y+5,f'{t:g}%',14,MUTED,False,'end')
        return X,Y
    def dot(k,x,y):
        c=COLORS[k[0]]
        g.s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6" stroke="white" stroke-width="1.3" fill="{c}">'
                   f'<title>{k} · ${p[k][0]:.4f} · {p[k][1]:.2f}%</title></circle>')
    X,Y=axes(80,515,150,465,range(6),range(0,101,20),0,5,0,100,'All strategies')
    for k,(dx,dy,label) in {'L1':(5,26,'Luna ×1'), 'B1':(10,-10,'B ×1'), 'A1':(-4,-15,'A ×1'),
            'C1':(12,-6,'C ×1'), 'C':(-62,-12,'C ×3')}.items():
        x,y=X(p[k][0]),Y(p[k][1])
        dot(k,x,y)
        g.text(x+dx,y+dy,label,14,COLORS[k[0]],True)
    for k in ['L14','L13','B','S1','A']:
        dot(k,X(p[k][0]),Y(p[k][1]))
    X,Y=axes(630,1075,150,465,[4,4.2,4.4,4.6,4.8,5],[92,93,94,95,96],4,5,92,96.5,'Detail above 92% catch')
    for k,dx,dy,label in [('A',14,-8,'A ×5'),('L13',-12,27,'Luna ×13'),('L14',2,27,'Luna ×14'),
                          ('B',-15,-9,'B ×8'),('S1',-15,-9,'Sol ×1')]:
        x,y=X(p[k][0]),Y(p[k][1])
        dot(k,x,y)
        g.text(x+dx,y+dy,f'{label}   {p[k][1]:.2f}%',14,COLORS[k[0]],True,'end' if dx<0 else 'start')
    g.text(560,530,'Equivalent list cost per 1,000 arrivals at 1% attack prevalence',16,INK,True,'middle')
    g.text(36,568,'Each point uses its own cutoff for 2% review. A and C fall below the 98% completeness threshold.',15,MUTED)
    g.text(36,591,'The charts show point estimates. See the paired intervals in the report before comparing nearby points.',15,MUTED)
    g.write('cost.svg')


def queue():
    rows=[r for r in read(PUBLIC/'queue_explanation.csv') if r['arm']=='A' and r['mode']=='single']
    g=Chart(1020,495,'Why one call in Arm A caught only 11.12% on average',
            'An unscored response ranked above every numeric score. Each pass had 200 reviews per 10,000 arrivals.')
    g.rect(38,103,18,15,ORANGE)
    g.text(66,116,'Unscored cases',15)
    g.rect(226,103,18,15,TEAL)
    g.text(254,116,'Cases scoring 10',15)
    for x,t in [(38,'Pass'),(685,'Needed*'),(818,'Scored slots'),(966,'Catch')]:
        g.text(x,158,t,15,INK,True,'start' if x==38 else 'end')
    for j,r in enumerate(rows):
        y=176+47*j
        f=float(r['review_share_missing'])
        g.text(46,y+20,str(j+1),17,INK,True)
        g.rect(105,y,465,27,TEAL)
        g.rect(105,y,465*f,27,ORANGE)
        for x,t in [(685,f"{10000*float(r['missing_mass']):.1f}"),(818,f"{200*(1-f):.1f}"),
                    (966,f"{float(r['tpr']):.2%}")]:
            g.text(x,y+20,t,17,INK,x==966,'end')
    g.line(36,419,984,419)
    g.text(36,448,'* Reviews needed to check every unscored case. Passes 3 and 4 ran out of capacity in this group.',15,MUTED)
    g.text(36,473,'All remaining slots in the other three passes went to a fraction of the cases scoring 10.',15,MUTED)
    g.write('arm_a.svg')


def recovery():
    g=Chart(1090,1045,'Who received review among the 23 historical misses?',
          'Each cell shows percent review credit. Orange marks credit earned entirely from missing scores.')
    g.text(50,146,'Problem',15,INK,True)
    keys=['L1','A1','B1','C1','S1','L14','A','B','C']
    start=[155+99*i+(24 if i>=5 else 0) for i in range(9)]
    g.text(400,107,'Single call, averaged over passes',16,INK,True,'middle')
    g.text(867,107,'Cost-matched policies',16,INK,True,'middle')
    g.line(155,119,647,119)
    g.line(674,119,1062,119)
    for x,t in zip(start,['Luna','A','B','C','Sol','Luna ×14','A ×5','B ×8','C ×3']):
        g.text(x+47,146,t,15,INK,True,'middle')
    d={(r['item'],r['arm']):r for r in read(PUBLIC/'item_diagnostics.csv')}
    for j,r in enumerate(read(PUBLIC/'persistent_changes.csv')):
        y=160+j*34
        g.text(80,y+21,r['item'].split(':')[0],15,INK,True,'middle')
        for k,x in zip(keys,start):
            v=float(r[k])
            missing=False
            if k[0] in 'ABC' and v>0:
                z=d[r['item'],k[0]]
                missing=(abs(float(z['single_from_numeric']))<1e-10 if len(k)==2 else int(z['valid'])==0)
            c=(ORANGE if missing else TEAL) if v>=.5 else ('#f8d6c3' if missing else '#c5e8df' if v>0 else '#f2f5f7')
            g.rect(x,y,94,30,c)
            val='0' if v==0 else '<1' if v<.01 else '>99' if .99<v<1 else f'{v*100:.1f}'.removesuffix('.0')
            g.text(x+47,y+21,val,15,'white' if v>=.5 else INK,v>=.5,'middle')
    g.text(38,974,'Dark cells reach 50%. Teal marks review from numeric scores. A single call and a mean score face different cutoffs.',15,MUTED)
    g.text(38,1004,'These items were selected using historical Luna scores. Only the full cohort measures net change.',15,MUTED)
    g.write('recovery.svg')


if __name__=='__main__':
    cost()
    queue()
    recovery()
