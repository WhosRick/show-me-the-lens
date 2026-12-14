#!/usr/bin/env python3
"""Build catalogue previews from registered public imaging, never from screenshots."""
import argparse
import contextlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
import warnings
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlparse
from datetime import datetime, timezone
import numpy as np
from scipy.ndimage import map_coordinates
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from PIL import Image, ImageDraw
from thumb_range import RemoteFITS, check_url

VERSION='1.0'
ROOT=Path(__file__).resolve().parents[1]
VALID_ID=re.compile(r'[A-Za-z0-9][A-Za-z0-9_+.-]*\Z')
PROJ='TAN'
def write_atomic(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(data);f.flush()
            os.replace(tmp,path)
        finally:tmp.unlink(missing_ok=True)
def json_out(path,value):
    write_atomic(path,(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode())
def make_grid(center,size,n):
    w=WCS(naxis=2);w.wcs.ctype=['RA---'+PROJ,'DEC--'+PROJ];w.wcs.cunit=['deg','deg'];w.wcs.radesys='ICRS'
    w.wcs.crval=[center.icrs.ra.deg,center.icrs.dec.deg];w.wcs.crpix=[(n+1)/2]*2
    w.wcs.cdelt=[-size/3600/n,size/3600/n]
    y,x=np.indices((n,n),dtype=float)
    return w,w.pixel_to_world(x,y)
def public_url(spec):
    if 'uri' in spec:
        uri=spec['uri']
        if not re.fullmatch(r'mast:(?:HST|JWST)/product/[A-Za-z0-9_.-]+\.fits',uri,re.I):
            raise ValueError('Unsupported MAST product URI')
        return 'https://mast.stsci.edu/api/v0.1/Download/file?uri='+quote(uri,safe='')
    if spec.get('url'):return check_url(spec['url'])
    return None
def source_name(spec):
    if spec.get('uri'):return spec['uri'].rsplit('/',1)[-1]
    if spec.get('url'):return urlparse(spec['url']).path.rsplit('/',1)[-1]
    return Path(spec['local']).name
def cache_roots(values):
    roots=[Path(v).expanduser() for v in values]
    picks=[Path('review_outputs/mast_cache_qso'),Path.home()/'汇总网站/review_outputs/mast_cache_qso',Path('mast_cache'),Path('mast_cache_raw')]
    return list(dict.fromkeys(x.resolve() for x in [*roots,*picks] if x.is_dir()))
def locate(spec,id,cache_dirs,roots):
    name=source_name(spec)
    if spec.get('local'):
        p=Path(spec['local']).expanduser()
        for p in ([p] if p.is_absolute() else [r/p for r in roots]):
            if p.is_file():return p
    for base in cache_dirs:
        for p in (base/id/name,base/name):
            if p.is_file(): return p
    return None
def headers_for(h):
    out={}
    for i,ext in enumerate(h):
        key=ext.name.upper() if i else 'PRIMARY'
        out.setdefault(key,(ext.header,ext,tuple(ext.shape[::-1]) if getattr(ext,'shape',None) else ()))
    return out
def crop_bounds(x,y,shape):
    good=np.isfinite(x)&np.isfinite(y)
    if not np.any(good):raise ValueError('WCS does not map the target')
    nx,ny=shape
    if np.nanmax(x)<0 or np.nanmin(x)>nx-1 or np.nanmax(y)<0 or np.nanmin(y)>ny-1:
        raise ValueError('Target outside FITS image')
    return (max(0,math.floor(float(np.nanmin(x)))-2),min(nx,math.ceil(float(np.nanmax(x)))+3),
            max(0,math.floor(float(np.nanmin(y)))-2),min(ny,math.ceil(float(np.nanmax(y)))+3))
def read_local(ex,b):
    x0,x1,y0,y1=b
    return np.asarray(ex[1].section[y0:y1,x0:x1],dtype=float)
def declared_filter(header,primary):
    raw=' '.join(str(h.get(k,'')) for h in (header,primary) for k in ('FILTER','FILTER1','FILTER2','PUPIL'))
    return set(re.findall(r'\bF\d{2,4}[A-Z]{1,2}\b',raw.upper()))
def epoch(header,primary):
    for k in ('EXPSTART','MJD-BEG','MJD-OBS','MJD-AVG'):
        for h in (primary,header):
            v=h.get(k)
            if isinstance(v,(int,float)) and 40000 < v < 80000:return float(v)
    for k in ('DATE-BEG','DATE-OBS','DATE-AVG'):
        for h in (primary,header):
            if h.get(k):
                try:return float(Time(h[k],scale='utc').mjd)
                except ValueError:pass
    return None
def validate_grid(w,x,y,sky):
    ix=np.rint(np.linspace(0,x.shape[1]-1,3)).astype(int)
    iy=np.rint(np.linspace(0,x.shape[0]-1,3)).astype(int)
    select=np.ix_(iy,ix)
    d=w.pixel_to_world(x[select],y[select]).separation(sky[select]).arcsec
    if not np.isfinite(d).all() or np.max(d)>.01:raise ValueError('WCS forward/backward consistency failed')
    return float(np.max(d))
def fill_wave(images):
    out=np.full(images[0].shape,np.nan)
    s=np.stack(images); a=np.isfinite(s)
    n=a.sum(axis=0)
    np.divide(np.nansum(s,axis=0),n,where=n>0,out=out)
    return out
def plane(spec,band,id,sky,cache_dirs,roots,remote):
    url=public_url(spec);name=source_name(spec)
    loc=locate(spec,id,cache_dirs,roots)
    with contextlib.ExitStack() as stack:
        if loc:
            print(f'[{id} {band}] reuse {loc}',file=sys.stderr)
            hd=stack.enter_context(fits.open(loc,memmap=True))
            hh=headers_for(hd); reader=read_local
        elif remote and url:
            print(f'[{id} {band}] public FITS range {name}',file=sys.stderr)
            hhdu=RemoteFITS(url); hh=hhdu.headers(); reader=hhdu.section; hd=None
        else:raise FileNotFoundError(f'{name} not in existing caches (network off unless --remote)')
        science=hh.get(spec.get('ext','SCI').upper()) or hh['PRIMARY']
        h,_,sh=science; ph=hh['PRIMARY'][0]
        if len(sh)!=2:raise ValueError(f'{name}: SCI is not a 2D image')
        # Never substitute mismatched input filters. Legacy cutouts can be approved by manifest when original headers are absent.
        named=declared_filter(h,ph)
        if named and band.upper() not in named:raise ValueError(f'Filter mismatch: {band} vs {sorted(named)}')
        if not named and not spec.get('filter_verified',False):raise ValueError(f'{name}: no confirmed filter in header')
        w=WCS(h,hd).celestial
        if not w.has_celestial:raise ValueError('No celestial WCS')
        shift=spec.get('wcs_offset_arcsec',[0,0])
        if len(shift)!=2 or any(not np.isfinite(s) or abs(s)>2 for s in shift):raise ValueError('Invalid WCS correction')
        if any(shift) and not spec.get('offset_source'):raise ValueError('WCS correction needs a provenance note')
        if any(shift):sky=sky.spherical_offsets_by(shift[0]*u.arcsec,shift[1]*u.arcsec)
        xx,yy=w.world_to_pixel(sky)
        werr=validate_grid(w,xx,yy,sky)
        b=crop_bounds(xx,yy,sh)
        a=reader(science,b)
        good=np.isfinite(a)
        mask_names=[]
        for key in ('WHT','WMAP','DQ','VAR'):
            if key not in hh:continue
            ext=hh[key]
            if ext[2]!=sh:raise ValueError(f'{key} shape differs from SCI')
            z=reader(ext,b)
            good&=(z==0) if key=='DQ' else (np.isfinite(z)&(z>0))
            mask_names.append(key)
        if not mask_names and not spec.get('allow_finite_only',False):raise ValueError('No WHT/DQ plane; finite-only input must be explicit')
        uv=[yy-b[2],xx-b[0]]
        footprint=map_coordinates(good.astype(float),uv,order=1,mode='constant',cval=0,prefilter=False)
        signal=map_coordinates(np.where(good,a,0),uv,order=1,mode='constant',cval=0,prefilter=False)
        signal=np.where(footprint>=.999999,signal,np.nan)
        cc=np.array(signal.shape)//2
        center_ok=np.isfinite(signal[cc[0]-1:cc[0]+1,cc[1]-1:cc[1]+1]).all()
        prov={'product':name,'archive':url or spec.get('reference'),'program':str(ph.get('PROGRAM',ph.get('PROPOSID',spec.get('program','')))),
              'taken_mjd':epoch(h,ph),'latest_mjd':float(ph['EXPEND']) if isinstance(ph.get('EXPEND'),(float,int)) else None,
              'band_header':sorted(named),'masks':mask_names,'coverage_fraction':float(np.isfinite(signal).mean()),
              'native_scale_arcsec':np.linalg.norm(w.pixel_scale_matrix,axis=0).__mul__(3600).tolist(),
              'wcs_offset_arcsec':shift,'offset_source':spec.get('offset_source'),'wcs_roundtrip_arcsec':werr,
              'center_ok':bool(center_ok),'bunit':str(h.get('BUNIT',ph.get('BUNIT','')))}
        if not prov['archive']:raise ValueError('Each FITS input needs its public source or reference')
        return signal,prov
def stretch(x,common):
    v=x[common];b,h=np.percentile(v,[25,99.75])
    if h<=b:raise ValueError('Blank or constant crop')
    lin=np.clip((x-b)/(h-b),0,None)
    out=np.clip(np.arcsinh(8*lin)/np.arcsinh(8),0,1)
    return np.nan_to_num(out),{'black':float(b),'white':float(h),'curve':'asinh(8x)'}
def anchor_check(planes,w,anchors,threshold):
    """Measure local compact-core offsets; never shift on a color-dependent arc."""
    checks=[]
    yy,xx=np.indices(planes[0].shape)
    scale=abs(w.wcs.cdelt[0])*3600
    for anchor in anchors:
        q=SkyCoord(anchor["position"],unit=(u.hourangle,u.deg)) if isinstance(anchor["position"],str) else SkyCoord(*anchor["position"],unit="deg")
        px,py=w.world_to_pixel(q); rr=np.hypot(xx-px,yy-py)*scale
        result=[]
        for im in planes:
            core=(rr<float(anchor.get("radius_arcsec",.29)))&np.isfinite(im)
            rim=(rr>.33)&(rr<.46)&np.isfinite(im)
            if core.sum()<5 or rim.sum()<5:
                result.append(None);continue
            b=np.median(im[rim]); high=np.max(im[core])-b
            dn=1.4826*np.median(np.abs(im[rim]-b))
            if high<=0 or high<8*dn:
                result.append(None);continue
            wt=np.maximum(im[core]-b-.35*high,0)
            xc=np.sum(xx[core]*wt)/np.sum(wt);yc=np.sum(yy[core]*wt)/np.sum(wt)
            result.append([float((px-xc)*scale),float((yc-py)*scale)])
        ok=all(v is not None for v in result)
        spread=(max(np.linalg.norm(np.array(a)-b) for a in result for b in result) if ok else None)
        checks.append({"anchor":anchor["name"],"offset_en_arcsec_by_band":result,
                       "max_relative_arcsec":float(spread) if ok else None})
    good=[a["max_relative_arcsec"] for a in checks if a["max_relative_arcsec"] is not None]
    if threshold is not None and (not good or len(good)!=len(anchors) or max(good)>threshold):
        raise ValueError(f"Independent compact-core centroid check fails: {good}")
    return checks

def panel(target,rec,args,roots,caches,output):
    id=target['id']
    pos=target.get('center',rec.get('mast_query',''))
    if isinstance(pos,list):cen=SkyCoord(*pos,unit='deg')
    else:cen=SkyCoord(pos,unit=(u.hourangle,u.deg))
    role=target.get('center_role')
    if not role or not target.get('center_source'):raise ValueError('Cutout center needs role and source, separate from catalogue query')
    fov=float(target['fov_arcsec']);n=args.pixels
    if not 1<=fov<=240:raise ValueError('Field size must be 1–240 arcsec')
    w,sky=make_grid(cen,fov,n)
    planes=[]; ledger=[]
    bands=target['bands']
    if not 1<=len(bands)<=3 or len({b['filter'] for b in bands})!=len(bands):raise ValueError('Specify 1–3 distinct actual filters')
    if any(bands[i]['um']>=bands[i+1]['um'] for i in range(len(bands)-1)):raise ValueError('Order actual wavelengths short to long')
    for b in bands:
        imgs=[]; prov=[]
        for src in b['sources']:
            im,q=plane(src,b['filter'],id,sky,caches,roots,args.remote)
            imgs.append(im);prov.append(q)
        if not imgs or len(imgs)>6:raise ValueError('Expected 1–6 registered products per band')
        if len(imgs)>1:
            units={q['bunit'].strip().upper() for q in prov}
            if len(units)!=1 or not all(units): raise ValueError('Cannot mosaic inputs with mismatched or undefined units')
        planes.append(fill_wave(imgs));ledger.append({'filter':b['filter'],'um':b['um'],'products':prov})
    common=np.isfinite(planes).all(axis=0)
    frac=float(common.mean())
    if not common[n//2-1:n//2+1,n//2-1:n//2+1].all() or frac<args.min_coverage:
        raise ValueError(f'Center or common valid coverage fails ({frac:.1%})')
    for point in target.get('required_positions',[]):
        coord=SkyCoord(point,unit=(u.hourangle,u.deg)) if isinstance(point,str) else SkyCoord(*point,unit='deg')
        px,py=np.rint(w.world_to_pixel(coord)).astype(int)
        if not(0<=px<n and 0<=py<n and common[py,px]):
            raise ValueError('An expected image position is outside the common valid footprint')
    is_sn=rec.get('category')=='Lensed SN'
    kind=target.get('scene','lens')
    if is_sn and kind not in ('transient_field','host_field'):raise ValueError('SN rendering must label epoch or host field')
    dates=[q['taken_mjd'] for b in ledger for q in b['products']]
    mjds=[float(j) for j in dates if j is not None]
    if kind=='transient_field':
        if len(dates)!=len(mjds) or max(mjds)-min(mjds)>float(target.get('max_epoch_span_days',3)):
            raise ValueError('Mixed or unknown SN epochs: no transient composite')
        if not target.get('epoch_source'):raise ValueError('Transient field requires an epoch/source note')
    alignment=anchor_check(planes,w,target.get('anchors',[]),target.get('max_relative_arcsec'))
    chans=[]
    for x,b in zip(planes,ledger):
        im,st=stretch(x,common);im[~common]=0
        chans.append((im*255+.5).astype('uint8')[::-1]);b['stretch']=st
    mode={1:'gray',2:'two_band',3:'rgb'}[len(chans)]
    if mode=='rgb':
        pic=Image.fromarray(np.stack(chans[::-1],axis=-1));channels=dict(B=bands[0]['filter'],G=bands[1]['filter'],R=bands[2]['filter'])
    elif mode=='gray':pic=Image.fromarray(chans[0]);channels={'gray':bands[0]['filter']}
    else:
        pic=Image.new('RGB',(2*n+6,n+24),'#171b20')
        for j,(b,a) in enumerate(zip(bands,chans)):
            k=j*(n+6);pic.paste(Image.fromarray(a),(k,24))
            ImageDraw.Draw(pic).text((k+7,5),b['filter'],fill='white')
        channels={'left':bands[0]['filter'],'right':bands[1]['filter']}
    meta={'version':VERSION,'id':id,'mode':mode,'scene':kind,'channels':channels,
       'center_icrs_deg':[float(cen.ra.deg),float(cen.dec.deg)],'center_role':role,'center_source':target['center_source'],
       'fov_arcsec':fov,'pixels_per_band':n,'orientation':'north up, east left','projection':'ICRS TAN',
       'display_only':True,'common_valid_fraction':frac,'bands':ledger,'compact_anchor_checks':alignment,
       'registration_scope':'Independent WCS checks. Relative offsets applied only where listed. Not a PSF-matched or photometric product.',
       'credit':target.get('credit','NASA/ESA/CSA/STScI, public MAST imaging'),'epoch_source':target.get('epoch_source')}
    outpath=output/(id+'.png');mpath=output/(id+'.json')
    from io import BytesIO
    bs=BytesIO();pic.save(bs,format='PNG',optimize=True)
    write_atomic(outpath,bs.getvalue());json_out(mpath,meta)
    return {'id':id,'state':'rendered','mode':mode,'coverage':frac,'thumbnail':str(outpath),'provenance':str(mpath)}
def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--catalogue',type=Path,default=ROOT/'data/systems.json')
    ap.add_argument('--manifest',required=True,type=Path)
    ap.add_argument('--source-root',action='append',default=[],type=Path,help='root for approved relative local inputs')
    ap.add_argument('--cache-dir',action='append',default=[],help='existing v10/v11 FITS cache; not modified')
    ap.add_argument('--out',type=Path,default=Path('review_outputs/generated_thumbnails'))
    ap.add_argument('--target',action='append',default=[])
    ap.add_argument('--pixels',type=int,default=384)
    ap.add_argument('--jobs',type=int,default=2)
    ap.add_argument('--min-coverage',type=float,default=.985)
    ap.add_argument('--include-held',action='store_true',help='inspect held products for diagnostics; never auto-approve them')
    ap.add_argument('--remote',action='store_true',help='read bounded HTTP ranges only for manifest-approved public FITS')
    args=ap.parse_args(argv)
    if not(96<=args.pixels<=1024 and 1<=args.jobs<=4 and .8<=args.min_coverage<=1):ap.error('Invalid grid, worker or coverage limit')
    records={r['id']:r for r in json.loads(args.catalogue.read_text())}
    aa=json.loads(args.manifest.read_text())['targets'];seen=set();targets=[]
    for t in aa:
        id=t['id']
        if not VALID_ID.fullmatch(id) or id not in records or id in seen:ap.error(f'Missing, invalid, or repeated catalogue ID: {id}')
        seen.add(id)
        if not args.target or id in args.target:targets.append(t)
    if set(args.target)-seen:ap.error('Target not present in manifest: '+', '.join(set(args.target)-seen))
    roots=[args.manifest.resolve().parent,*[p.expanduser().resolve() for p in args.source_root]]
    caches=cache_roots(args.cache_dir);args.out.mkdir(parents=True,exist_ok=True)
    warnings.filterwarnings('ignore',module='astropy.wcs')
    def build(t):
        if t.get('review_hold') and not args.include_held:
            return {'id':t['id'],'state':'held','reason':t['review_hold']}
        try:
            q=panel(t,records[t['id']],args,roots,caches,args.out)
            return dict(q,state='held',reason=t['review_hold']) if t.get('review_hold') else q
        except Exception as er:
            # Per-record errors do not substitute a different field or clobber the existing thumbnail.
            print(f"[{t['id']}] blocked: {er}",file=sys.stderr,flush=True)
            return {'id':t['id'],'state':'blocked','reason':str(er)}
    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        res=list(ex.map(build,targets))
    for z in res:print(z)
    json_out(args.out/'run-report.json',{'version':VERSION,'checked_utc':datetime.now(timezone.utc).isoformat(),'targets':res})
    return int(any(z['state']!='rendered' for z in res))
if __name__=='__main__':sys.exit(main())
