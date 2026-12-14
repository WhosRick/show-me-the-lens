#!/usr/bin/env python3
"""Build explicitly marked unresolved sky-context thumbnails, not lens detections."""
import argparse,collections,io,json,math,re,urllib.parse,urllib.request,warnings
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from PIL import Image,ImageDraw
from lens_thumbnails import make_grid,stretch,write_atomic,json_out
from thumb_catalogue import kind
LS='https://www.legacysurvey.org/viewer/fits-cutout'
PS='https://ps1images.stsci.edu/cgi-bin/'
DSS='https://archive.stsci.edu/cgi-bin/dss_search'
C={'DR10':'DESI Legacy Imaging Surveys DR10 (NOIRLab/LBNL and Legacy Surveys collaboration).',
   'DR9':'DESI Legacy Imaging Surveys DR9 (NOIRLab/LBNL and Legacy Surveys collaboration).',
   'PS1':'Pan-STARRS1 Surveys / University of Hawaiʻi and STScI MAST.',
   'DSS2':'Digitized Sky Survey (DSS2 blue), STScI and the photographic sky survey teams.'}
def get(url,**kw):
    t=url+'?'+urllib.parse.urlencode(kw)
    with urllib.request.urlopen(t,timeout=13) as f:
        d=f.read(8*1024**2+1)
        if len(d)>8*1024**2:raise ValueError('Exceeded cutout limit')
    return d,t
def vac(z,w,sky,zero_bad=False):
    x,y=w.world_to_pixel(sky)
    if not all(np.isfinite(i).all() for i in (x,y)):raise ValueError('WCS invalid')
    ok=np.isfinite(z)
    if zero_bad:ok&=(z!=0)
    v=map_coordinates(ok.astype(float),[y,x],order=1,mode='constant',cval=0)
    a=map_coordinates(np.where(ok,z,0),[y,x],order=1,mode='constant',cval=0)
    out=np.where(v>=.999999,a,np.nan)
    if np.isfinite(out).mean()<.985 or np.nanpercentile(out,99.5)<=np.nanpercentile(out,25):raise ValueError('Blank/partial imaging')
    return out
def legacy(c,size,sky,release):
    raw,url=get(LS,ra=c.ra.deg,dec=c.dec.deg,layer='ls-'+release.lower(),pixscale=.262,size=math.ceil(size/.262)+14,bands='grz')
    with fits.open(io.BytesIO(raw)) as h:
        a=h[0].data;band=h[0].header.get('BANDS','');w=WCS(h[0].header).celestial
        if a.ndim!=3 or band!='grz' or len(a)!=3:raise ValueError('Incorrect Legacy bands')
        return [(b,vac(z,w,sky,True),url) for b,z in zip(band,a)]
def ps1(c,size,sky):
    raw,_=get(PS+'ps1filenames.py',ra=c.ra.deg,dec=c.dec.deg,filters='gri')
    rows=[dict(zip(raw.decode().splitlines()[0].split(),x.split())) for x in raw.decode().splitlines()[1:] if x.strip()]
    result=[]
    for b in 'gri':
        for r in rows:
            if r.get('filter')!=b or r.get('badflag')!='0':continue
            try:
                a,u=get(PS+'fitscut.cgi',ra=c.ra.deg,dec=c.dec.deg,red=r['filename'],size=math.ceil(size/.25)+16,format='fits')
                with fits.open(io.BytesIO(a)) as f:
                    result.append((b,vac(f[0].data,WCS(f[0].header).celestial,sky),u));break
            except (ValueError,OSError):continue
    if not result:raise ValueError('No covered PS1 bands')
    return result
def dss(c,size,sky):
    raw,url=get(DSS,v='poss2ukstu_blue',r=c.ra.deg,d=c.dec.deg,e='J2000',h=max(.6,size/60+.18),w=max(.6,size/60+.18),f='fits',c='none')
    with fits.open(io.BytesIO(raw)) as h:return [('DSS2-blue',vac(h[0].data,WCS(h[0].header).celestial,sky),url)]
def render(row,args):
    id=row['id'];c=SkyCoord(row['mast_query'],unit=(u.hourangle,u.deg))
    sep=float(row.get('separation_arcsec') or 2)
    fov=min(60,max(17,sep*2.2+6))
    n=args.pixels
    _,grid=make_grid(c,fov,n)
    order=['DR9','PS1','DR10','DSS2'] if c.dec.deg>33 else (['DR10','DR9','PS1','DSS2'] if c.dec.deg>-31 else ['DR10','DR9','DSS2'])
    errs={}
    for source in order:
        try:
            channels=ps1(c,fov,grid) if source=='PS1' else dss(c,fov,grid) if source=='DSS2' else legacy(c,fov,grid,source)
            common=np.isfinite(np.stack([z[1] for z in channels])).all(axis=0)
            if common.mean()<.98:raise ValueError('Joint channel footprint too small')
            ims=[];bands=[]
            for b,a,url in channels:
                z,st=stretch(a,common);z[~common]=0
                ims.append((z[::-1]*255+.5).astype('uint8'))
                bands.append({'filter':b,'products':[{'product':source+' online FITS cutout','archive':url,'masks':['finite pixels / footprint'],'coverage_fraction':float(np.isfinite(a).mean())}],'stretch':st})
            if len(ims)==3:
                p=Image.fromarray(np.stack(ims[::-1],axis=-1));mode='rgb';mapping=dict(zip('BGR',[b[0] for b in channels]))
            elif len(ims)==2:
                p=Image.new('RGB',(2*n+4,n+20),'#151820');d=ImageDraw.Draw(p)
                for i,((b,_,_),im) in enumerate(zip(channels,ims)):
                    p.paste(Image.fromarray(im),(i*(n+4),20));d.text((i*(n+4)+4,4),b,fill='white')
                mode='two_band';mapping={'left':channels[0][0],'right':channels[1][0]}
            else:p=Image.fromarray(ims[0]);mode='gray';mapping={'gray':channels[0][0]}
            buf=io.BytesIO();p.save(buf,format='PNG',optimize=True)
            write_atomic(args.out/(id+'.png'),buf.getvalue())
            json_out(args.out/(id+'.json'),dict(id=id,mode=mode,channels=mapping,scene='context_field',source=source,credit=C[source],display_only=True,
                center_role='Catalogue position; field context only',center_source=row.get('coordinate_source') or row.get('castles_url') or 'https://github.com/WhosRick/show-me-the-lens/blob/main/data/systems.json',
                center_icrs_deg=[float(c.ra.deg),float(c.dec.deg)],fov_arcsec=fov,pixels_per_band=n,orientation='north up, east left',projection='ICRS TAN',common_valid_fraction=float(common.mean()),bands=bands,
                epoch_source='Ground-based survey context; multiple lens images may not be resolved. No transient detection implied.'))
            return dict(id=id,state='rendered',mode=mode,source=source,coverage=float(common.mean()))
        except Exception as e:errs[source]=str(e)
    return dict(id=id,state='blocked',reason=errs)
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--catalogue',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--exclude-report',type=Path,action='append',default=[]);a.add_argument('--target',action='append',default=[]);a.add_argument('--jobs',type=int,default=6);a.add_argument('--pixels',type=int,default=136)
    p=a.parse_args();p.out.mkdir(parents=True,exist_ok=True)
    warnings.filterwarnings('ignore',module='astropy.wcs')
    ex=set()
    for f in p.exclude_report:
        ex|={r['id'] for r in json.loads(f.read_text())['targets'] if r['state']=='rendered'}
    rows=[r for r in json.loads(p.catalogue.read_text()) if kind(r)=='missing' and r['id'] not in ex and (not p.target or r['id'] in p.target)]
    def g(r):
        try:return render(r,p)
        except Exception as e:return dict(id=r['id'],state='blocked',reason=str(e))
    result=[]
    with ThreadPoolExecutor(max_workers=min(8,p.jobs)) as pool:
        futs=[pool.submit(g,r) for r in rows]
        from concurrent.futures import as_completed
        for f in as_completed(futs):
            q=f.result();result.append(q);print(q,flush=True);json_out(p.out/'run-report.json',dict(targets=result))
    print(collections.Counter((r['state'],r.get('source')) for r in result))
if __name__=='__main__':main()
