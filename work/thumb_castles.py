#!/usr/bin/env python3
"""Render HST archive stamps from the official CASTLES FITS bundle on a common WCS."""
import argparse,collections,io,json,math,re,tarfile,warnings
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from astropy.coordinates import SkyCoord
from astropy import units as u
from astropy.io import fits
from astropy.wcs import WCS
from PIL import Image,ImageDraw
from lens_thumbnails import make_grid,stretch,write_atomic,json_out
from thumb_catalogue import kind
SOURCE='https://lweb.cfa.harvard.edu/castles/castles-fits.tgz'
CREDIT='HST / NASA / ESA; CASTLES data reduction: Kochanek, Falco, Impey, Lehár, McLeod and Rix.'
WAVE={'F439W':.432,'F450W':.452,'F475W':.477,'F555W':.544,'F606W':.589,
'F675W':.671,'F702W':.691,'F775W':.77,'F791W':.787,'F814W':.801,'F850LP':.912,
'F110W':1.12,'F125W':1.25,'F160W':1.60,'F165M':1.65,'F205W':2.06}
EXACT_ALIAS={'lbqs1009-0252':'Q1009','q1355-2257':'Q1355','sdss-j1004-4112':'SDSS1004','h1413-117':'H1413'}
def archive_dir(r):
    if r['id'] in EXACT_ALIAS:return EXACT_ALIAS[r['id']]
    m=re.search(r'/Individual/([^/]+)\.html',r.get('castles_url',''))
    return m[1].upper() if m else None
def product(t,p,center):
    with fits.open(io.BytesIO(t.extractfile(p).read())) as h:
        hd=h[0].header; a=np.asarray(h[0].data,dtype=float)
        if a.ndim!=2:raise ValueError('non-2D')
        w=WCS(hd,h).celestial
        if not w.has_celestial:raise ValueError('no WCS')
        possible={str(hd.get(k,'')).upper() for k in ('FILTER','FILTER1','FILTER2','FILTNAM1','FILTNAM2')} & WAVE.keys()
        if len(possible)!=1:raise ValueError('unknown filter')
        f=next(iter(possible));x,y=w.world_to_pixel(center)
        if not (np.isfinite(x) and np.isfinite(y) and 2<x<a.shape[1]-3 and 2<y<a.shape[0]-3):
            raise ValueError('catalogue center not on stamp')
        bw=np.linalg.norm(w.pixel_scale_matrix,axis=0)*3600
        if not (.006 < min(bw) <= max(bw)<.6):raise ValueError('unexpected pixel scale')
        sky=w.pixel_to_world(x,y)
        if sky.separation(center).arcsec>.04:raise ValueError('WCS round-trip')
        if not (np.nanmax(a)>np.nanmin(a)):raise ValueError('no data')
        return a,w,f,{'product':p.name,'archive':SOURCE,'filter':f,
          'date':str(hd.get('DATE-OBS','')),'object_header':str(hd.get('OBJECT','')),
          'native_scale_arcsec':bw.tolist(),'masks':['finite pixels; no survey weight mask in this stamp']}
def sky_plane(a,w,sky):
    sx,sy=w.world_to_pixel(sky)
    valid=np.isfinite(a)
    hv=map_coordinates(valid.astype(float),[sy,sx],order=1,mode='constant',cval=0,prefilter=False)
    im=map_coordinates(np.where(valid,a,0),[sy,sx],order=1,mode='constant',cval=0,prefilter=False)
    return np.where(hv>=.999999,im,np.nan)
def rms(a):
    return max(1e-15,float(1.4826*np.median(np.abs(a-np.median(a)))))
def judge(a,fov,sep):
    n=len(a);yg,xg=np.indices(a.shape)
    r=np.hypot(xg-(n-1)/2,yg-(n-1)/2)*fov/n
    area=(r<max(.53,min(fov*.34,sep*1.1+.15))) & np.isfinite(a); surround=(r>fov*.36)&np.isfinite(a)
    if area.sum()<5 or surround.sum()<12:return None
    bg=np.nanmedian(a[surround]);b=gaussian_filter(np.where(np.isfinite(a),a,bg),max(.7,.043*n/fov))
    ob=np.where(area,b,-np.inf)
    py,px=np.unravel_index(np.argmax(ob),ob.shape)
    sn=(float(ob[py,px])-float(np.median(b[surround])))/rms(b[surround])
    if not np.isfinite(sn) or sn<7.0:return None
    return float(sn),(float(px),float(py))
def emit(r,t,members,args):
    pos=r.get('mast_query','');c=SkyCoord(pos,unit=(u.hourangle,u.deg))
    try: sep=float(r.get('separation_arcsec') or 1.5)
    except ValueError:sep=1.5
    candidates=[];issues=[]
    for m in members:
        try:candidates.append(product(t,m,c))
        except Exception as e:issues.append(m.name+': '+str(e))
    if not candidates:return dict(id=r['id'],state='blocked',reason='; '.join(issues[:4]) or 'No valid archive stamps')
    n=args.pixels
    for fov in sorted(set(round(f,2) for f in [max(4,2*sep+1.8),max(3.25,1.65*sep+1.45),max(2.7,1.42*sep+.88)]),reverse=True):
        _,sky=make_grid(c,fov,n);available={}
        for a,w,b,p in candidates:
            im=sky_plane(a,w,sky); cover=np.isfinite(im).mean()
            if cover<.985 or not np.isfinite(im[n//2-1:n//2+1,n//2-1:n//2+1]).all():continue
            score=judge(im,fov,sep)
            if score and min(score[1][0], score[1][1], n-1-score[1][0], n-1-score[1][1])>=.16*n and (b not in available or score[0]>available[b][2][0]):
                available[b]=(im,dict(p,coverage_fraction=float(cover)),score)
        if not available:continue
        bands=sorted(available,key=WAVE.get)
        import itertools
        combos=[]
        for num in (3,2,1):
            for sub in itertools.combinations(bands,num):
                a=[available[b] for b in sub]
                peak=[i[2][1] for i in a]
                maximum=max(np.linalg.norm(np.asarray(u)-v) for u in peak for v in peak)*fov/n
                common=np.isfinite(np.stack([i[0] for i in a])).all(axis=0)
                # A shared compact peak is required before combining differently calibrated archive stamps.
                if common.mean()>=.985 and (num==1 or maximum<=.19):
                    combos.append((len(sub),WAVE[sub[-1]]-WAVE[sub[0]],min(i[2][0] for i in a),sub,a,common,maximum))
            if combos:break
        if not combos:continue
        num,_,_,sub,a,common,align=max(combos,key=lambda s:s[:3])
        channels=[];bands_info=[]
        for b,(im,d,score) in zip(sub,a):
            z,st=stretch(im,common);z[~common]=0
            channels.append((z[::-1]*255+.5).astype('uint8'))
            bands_info.append({'filter':b,'um':WAVE[b],'products':[d],'stretch':st,
                'compact_peak_prominence_proxy':score[0]})
        if num==1:
            page=Image.fromarray(channels[0]);mode='gray'; ch={'gray':sub[0]}
        elif num==2:
            page=Image.new('RGB',(2*n+5,n+20),'#171b20');dr=ImageDraw.Draw(page)
            for i,(b,im) in enumerate(zip(sub,channels)):
                page.paste(Image.fromarray(im),(i*(n+5),20)); dr.text((i*(n+5)+4,4),b,fill='white')
            mode='two_band'; ch={'left':sub[0],'right':sub[1]}
        else:
            page=Image.fromarray(np.stack(channels[::-1],axis=-1));mode='rgb';ch=dict(zip('BGR',sub))
        out=args.out; id=r['id']; buf=io.BytesIO(); page.save(buf,format='PNG',optimize=True)
        write_atomic(out/(id+'.png'),buf.getvalue())
        json_out(out/(id+'.json'),dict(id=id,mode=mode,channels=ch,scene='archive_field',source='CASTLES',
           center_icrs_deg=[float(c.ra.deg),float(c.dec.deg)],center_role='CASTLES catalogue reference image',
           center_source=r.get('castles_url') or 'https://lweb.cfa.harvard.edu/castles/',
           orientation='north up, east left',projection='ICRS TAN',display_only=True,
           credit=CREDIT,epoch_source='Archival visits may differ in time; display only.',
           fov_arcsec=fov,pixels_per_band=n,common_valid_fraction=float(common.mean()),bands=bands_info,
           compact_peak_max_relative_arcsec=float(align) if num>1 else None,
           registration_scope='Original FITS WCS, a local compact-peak agreement check for color, no new astrometric fit or PSF matching.'))
        return dict(id=id,state='rendered',mode=mode,fov_arcsec=fov,coverage=float(common.mean()),peak_agreement_arcsec=float(align) if num>1 else None)
    return dict(id=r['id'],state='blocked',reason='No common centered crop with a convincing compact source; '+ '; '.join(issues[:2]))
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--catalogue',type=Path,required=True);a.add_argument('--tar',type=Path,required=True)
    a.add_argument('--out',type=Path,required=True);a.add_argument('--pixels',type=int,default=160)
    a.add_argument('--target',action='append',default=[])
    p=a.parse_args();p.out.mkdir(parents=True,exist_ok=True)
    warnings.filterwarnings('ignore',module='astropy.wcs')
    from astropy import log
    log.setLevel('WARNING')
    x=json.loads(p.catalogue.read_text())
    with tarfile.open(p.tar,'r:*') as t:
        d=collections.defaultdict(dict)
        for m in t.getmembers():
            seg=m.name.split('/')
            if m.isfile() and len(seg)==5 and seg[0]=='Castles' and seg[2]=='FIT' and seg[-1].endswith('.fits') and 2880<m.size<5*1024**2:
                d[seg[1].upper()][m.name]=m
        result=[]
        for r in x:
            if p.target and r['id'] not in p.target or kind(r)!='missing' or r['category']!='Lensed QSO':continue
            members=list(d[archive_dir(r)].values())
            try:q=emit(r,t,members,p) if members else dict(id=r['id'],state='uncovered',reason='No FITS member for this verified CASTLES object')
            except Exception as e:q=dict(id=r['id'],state='blocked',reason=str(e))
            result.append(q)
    json_out(p.out/'run-report.json',dict(targets=result))
    print(collections.Counter(r['state'] for r in result));print(collections.Counter(r['mode'] for r in result if r['state']=='rendered'))
if __name__=='__main__':main()
