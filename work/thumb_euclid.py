#!/usr/bin/env python3
"""Euclid DR1-Foundation existing-catalogue thumbnail discovery and masked crops."""
import argparse,collections,io,itertools,json,math,re,urllib.parse,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.io.votable import parse_single_table
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from PIL import Image
from lens_thumbnails import make_grid,crop_bounds,stretch,write_atomic,json_out
from thumb_range import RemoteFITS
HOST='https://nasa-irsa-euclid-dr1.s3.amazonaws.com/'
DPDD='https://euclid.esac.esa.int/dr/dr1/dpdd/merdpd/dpcards/mer_bksmosaic.html'
ARCHIVE='https://irsa.ipac.caltech.edu/data/Euclid/docs/overview_dr1.html'
BANDS={'VIS':.73,'NIR-J':1.37,'NIR-H':1.76}
def query(c,survey):
    url='https://irsa.ipac.caltech.edu/SIA?'+urllib.parse.urlencode({'COLLECTION':f'euclid_dr1_{survey}_DpdMerBksMosaic','POS':f'CIRCLE {c.ra.deg} {c.dec.deg} 0.002','MAXREC':300})
    with urllib.request.urlopen(url,timeout=28) as r: raw=r.read(8*1024**2)
    tab=parse_single_table(io.BytesIO(raw)).to_table(use_names_over_ids=True)
    d=collections.defaultdict(dict)
    for r in tab:
        try: a=json.loads(str(r['cloud_access']))['aws']
        except (KeyError,ValueError):continue
        k=a['key'];obs=str(r['obs_id']).rsplit('_',1)[0]
        if a['bucket_name']!='nasa-irsa-euclid-dr1' or not k.endswith('.fits'):continue
        m=re.search(r'EUC_MER_(BGSUB-)?MOSAIC-(VIS|NIR-J|NIR-H)(?:-(FLAG|RMS))?_TILE',k)
        if not m:continue
        kind=m.group(3) or ('SCI' if m.group(1) else None)
        if kind:d[obs][(m.group(2),kind)]=HOST+k
    return d
def plane(u,grid):
    r=RemoteFITS(u,limit=24*1024**2)
    ps=r.headers()
    ext=ps.get('SCI') or ps['PRIMARY'];h,_,shape=ext
    if len(shape)!=2:raise ValueError('2D mosaic required')
    w=WCS(h).celestial
    px,py=w.world_to_pixel(grid);bounds=crop_bounds(px,py,shape)
    a=r.section(ext,bounds)
    return a,w,bounds,np.stack([py-bounds[2],px-bounds[0]]),h
def interp(a,uv,valid):
    g=map_coordinates(valid.astype(float),uv,order=1,mode='constant',cval=0)
    v=map_coordinates(np.where(valid,a,0),uv,order=1,mode='constant',cval=0)
    return np.where(g>=.999999,v,np.nan)
def arm(d,b,grid):
    src,flag,rms=[d[(b,i)] for i in ('SCI','FLAG','RMS')]
    a,w,box,uv,h=plane(src,grid)
    f,_,fbox,fuv,_=plane(flag,grid)
    e,_,ebox,euv,_=plane(rms,grid)
    if not (box==fbox==ebox and np.max(np.abs(fuv-uv))<.025 and np.max(np.abs(euv-uv))<.025):
        raise ValueError('Science/mask WCS mismatch')
    good=np.isfinite(a)&np.isfinite(e)&(e>0)&(e<1e15)&np.isfinite(f)
    z=interp(a,uv,good)
    return z,{'product':src.rsplit('/',1)[-1],'archive':src,'mask_archive':flag,'rms_archive':rms,
        'masks':['RMS in (0, 1e15)','finite; OR-propagated FLAG retained as a diagnostic, not all-zero gate'],'flag_values':np.unique(f[np.isfinite(f)]).astype(int).tolist(),'magzero':float(h['MAGZERO']) if h.get('MAGZERO') is not None else None,'bunit':str(h.get('BUNIT','')),'coverage_fraction':float(np.isfinite(z).mean())}
def handle(r,fields,out,n):
    id=r['id'];c=SkyCoord(r['mast_query'],unit=(u.hourangle,u.deg))
    surveys=tuple(fields[id][2:]) or (('deep','wide') if fields[id][1] else ('wide',))
    d={}
    for s in surveys:
        d.update(query(c,s))
        if d:break
    tile,obs,*_=fields[id]
    options=[(k,v) for k,v in d.items() if k.startswith(tile+'_') and (not obs or k.endswith('_'+obs))]
    if not options:raise ValueError('No expected DR1 tile in returned collection')
    oid,v=max(options,key=lambda t:sum((b,k) in t[1] for b in BANDS for k in ('SCI','FLAG','RMS')))
    size=max(6,min(23,2*float(r.get('separation_arcsec') or 2)+3))
    _,grid=make_grid(c,size,n)
    data={};errors={}
    # Prefer two independent angular resolutions only as separate display planes unless all band masks agree.
    for b in BANDS:
        try:
            z,info=arm(v,b,grid)
            if np.isfinite(z).mean()<.98 or not np.isfinite(z[n//2-1:n//2+1,n//2-1:n//2+1]).all():
                raise ValueError('masked coverage below threshold or target pixel masked')
            data[b]=(z,info)
        except Exception as e:errors[b]=str(e)
    if 'VIS' not in data:raise ValueError('VIS did not pass mask checks: '+str(errors))
    use=[b for b in BANDS if b in data]
    mask=np.isfinite(np.stack([data[b][0] for b in use])).all(axis=0)
    if mask.mean()<.98 or len(use)==2:
        use=['VIS'];mask=np.isfinite(data['VIS'][0])
    arr=[];meta=[]
    for b in use:
        x,p=data[b];z,s=stretch(x,mask);z[~mask]=0
        arr.append((z[::-1]*255+.5).astype('uint8'));meta.append(dict(filter=b,um=BANDS[b],products=[p],stretch=s))
    mode='rgb' if len(use)==3 else 'gray'
    m=Image.fromarray(np.stack(arr[::-1],axis=-1) if mode=='rgb' else arr[0])
    out.mkdir(parents=True,exist_ok=True);buf=io.BytesIO();m.save(buf,format='PNG',optimize=True)
    write_atomic(out/(id+'.png'),buf.getvalue())
    json_out(out/(id+'.json'),dict(id=id,mode=mode,channels=dict(zip('BGR',use)) if mode=='rgb' else {'gray':'VIS'},scene='lens',source='Euclid DR1-Foundation',tile=tile,observation_group=oid,center_icrs_deg=[float(c.ra.deg),float(c.dec.deg)],
    center_role='Known catalogue lens',center_source=r.get('coordinate_source') or r.get('castles_url') or ARCHIVE,fov_arcsec=size,pixels_per_band=n,orientation='north up, east left',projection='ICRS TAN',
    credit='ESA/Euclid/Euclid Consortium/NASA; DR1-Foundation via NASA/IPAC IRSA.',archive_description=DPDD,display_only=True,common_valid_fraction=float(mask.mean()),bands=meta,
    epoch_source='Euclid DR1-Foundation MER mosaics; VIS and NISP angular resolutions differ. Display stretch only.',band_errors=errors))
    return dict(id=id,state='rendered',mode=mode,coverage=float(mask.mean()),tile=tile)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--catalogue',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--pixels',type=int,default=160);p.add_argument('--target',action='append',default=[])
    a=p.parse_args();x=json.loads(a.catalogue.read_text());fields=json.loads(a.manifest.read_text())
    sel=[q for q in x if q['id'] in fields and (not a.target or q['id'] in a.target)]
    def f(r):
        try:return handle(r,fields,a.out,a.pixels)
        except Exception as e:return dict(id=r['id'],state='blocked',reason=str(e))
    with ThreadPoolExecutor(max_workers=4) as ex:
        results=list(ex.map(f,sel))
    json_out(a.out/'run-report.json',dict(targets=results))
    print(results)
if __name__=='__main__':main()
