import json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor as T
def g(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'kit/1.0'}),timeout=120).read()
def one(a):
    n,r=(a.split(':')+['1k'])[:2]
    d=json.loads(g('https://api.polyhaven.com/files/'+n)); base=f'ph/{n}/'
    if 'hdri' in d: 
        x=d['hdri'][r]['hdr']; os.makedirs('ph/hdri',exist_ok=True); open(f'ph/hdri/{n}.hdr','wb').write(g(x['url'])); return n
    x=d['blend'][r if r in d['blend'] else '1k']['blend']; J=[(x['url'],n+'.blend')]+[(v['url'],k) for k,v in x.get('include',{}).items()]
    for u,k in J:
        p=base+k; os.makedirs(os.path.dirname(p),exist_ok=True)
        if not os.path.exists(p): open(p,'wb').write(g(u))
    return n
for r in T(8).map(lambda a:(lambda:one(a))() , sys.argv[1:]): print(r,end=' ')
