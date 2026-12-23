import json,os,sys,urllib.request,concurrent.futures as cf
# Downloads the CC0 models and textures used by render.py from polyhaven.com.
# Usage: python3 art/fetch_assets.py <assets dir>
out=os.path.abspath(sys.argv[1])
H={'User-Agent':'Mozilla/5.0 asset-fetch'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=50).read()
jobs=[]
def add(asset,kind):
    f=json.loads(get('https://api.polyhaven.com/files/'+asset))
    if kind=='model':
        b=f['blend']['2k']['blend']; jobs.append((b['url'],f'{asset}/{asset}.blend'))
        for p,i in b['include'].items(): jobs.append((i['url'],f'{asset}/{p}'))
    elif kind=='hdri': jobs.append((f['hdri']['1k']['hdr']['url'],asset+'.hdr'))
    else:
        for m,n in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
            jobs.append((f[m]['2k']['jpg']['url'],f'{asset}/{n}.jpg'))
A=[('potted_plant_02','model'),('brass_candleholders','model')]+[(t,'t') for t in ('wood_table_001','leather_white','beige_wall_001')]+[('brown_photostudio_02','hdri')]
def dl(j):
    p=os.path.normpath(os.path.join(out,j[1])); assert p.startswith(out+'/'),p
    os.makedirs(os.path.dirname(p),exist_ok=True); d=get(j[0]); open(p,'wb').write(d); return p,len(d)
with cf.ThreadPoolExecutor(8) as x:
    for a,r in zip(A,[x.submit(add,*a) for a in A]):
        try:r.result()
        except Exception as e:print('ERR',a,repr(e))
    for r in x.map(dl,jobs): print(*r)
