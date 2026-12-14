#!/usr/bin/env python3
"""Inventory / archive discovery / explicitly reviewed export for Show Me the Lens."""
import argparse,csv,hashlib,io,json,re,shutil,sys,urllib.request,urllib.parse
from pathlib import Path
from astropy.coordinates import SkyCoord
from astropy import units as u
from PIL import Image
from lens_thumbnails import ROOT,check_url,write_atomic,json_out
IMG_EXT={'.png','.jpg','.jpeg','.webp'}
FIT=re.compile(r'(?:_drc|_drz|_i2d)\.fits$',re.I)
def kind(s):
    path=s.get('thumbnail','') or ''
    meta=s.get('thumbnail_meta') or {}
    if Path(path).suffix.lower() in IMG_EXT and meta.get('provenance_file'):return 'verified'
    if Path(path).suffix.lower() in IMG_EXT and path.startswith('assets/img/panels/'):return 'legacy-panel'
    return 'missing'
def counts(records):
    from collections import Counter
    return dict(Counter(kind(s) for s in records))
def inventory(records,out):
    d=[]
    repeated={}
    for r in records:
        s=kind(r); disc=r.get('thumbnail','')
        coordinates=r.get('mast_query','')
        try:
            SkyCoord(coordinates,unit=(u.hourangle,u.deg));q='valid_syntax'
        except (ValueError,TypeError):q='needs_coordinate'
        entries={'id':r['id'],'name':r['name'],'category':r['category'],'state':s,
                 'coordinates':coordinates,'coord_status':q,'thumbnail':disc}
        d.append(entries)
        key=re.sub(r'[^a-z0-9+\-]','',r['name'].lower())
        repeated.setdefault(key,[]).append(r['id'])
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(d[0]));w.writeheader();w.writerows(d)
    write_atomic(out,f.getvalue().encode('utf-8-sig'))
    print('Catalogue:',counts(records))
    for k,v in repeated.items():
        if len(v)>1:print('Review possible duplicate:',k,v)
def invoke(service,params,pagesize=500):
    rq={'service':service,'params':params,'format':'json','pagesize':pagesize,'page':1}
    url='https://mast.stsci.edu/api/v0/invoke?'+urllib.parse.urlencode({'request':json.dumps(rq)})
    with urllib.request.urlopen(url,timeout=30) as r:
        j=json.load(r)
    if j.get('status') not in ('COMPLETE',None) or not isinstance(j.get('data'),list):raise RuntimeError(str(j)[:250])
    return j['data']
def candidates(rows,center):
    out=[]
    for q in rows:
        if q.get('obs_collection') not in ('HST','JWST') or str(q.get('dataRights','')).upper()!='PUBLIC':continue
        if str(q.get('dataproduct_type','')).lower()!='image' or int(q.get('calib_level') or 0)<2:continue
        ff=q.get('filters',''); url=q.get('dataURL') or ''
        if not re.fullmatch(r'(?:(?:F\d{2,4}[A-Z]{1,2}|CLEAR)[;,]?)+',str(ff).upper()):continue
        if None in (q.get('s_ra'),q.get('s_dec')):continue
        d=float(center.separation(SkyCoord(q['s_ra'],q['s_dec'],unit='deg')).arcsec)
        z={k:q.get(k) for k in ('obsid','obs_id','proposal_id','target_name','filters','t_min','t_max','t_exptime','instrument_name','dataURL','s_region','s_ra','s_dec')}
        z['pointing_distance_arcsec']=d;z['direct_fits_possible']=bool(FIT.search(url));out.append(z)
    return sorted(out,key=lambda x:(not x['direct_fits_possible'],x['pointing_distance_arcsec'],-float(x['t_exptime'] or 0)))
def discover(records,ids,out,radius,limit):
    sel=[s for s in records if s['id'] in ids] if ids else [s for s in records if kind(s)=='missing'][:limit]
    if ids-set(r['id'] for r in sel):raise ValueError('Unknown catalogue ID')
    result=[]
    for s in sel:
        r={'id':s['id'],'query':s.get('mast_query'),'state':'review_required','images':[]}
        try:
            c=SkyCoord(r['query'],unit=(u.hourangle,u.deg))
            obs=invoke('Mast.Caom.Cone',dict(ra=c.ra.deg,dec=c.dec.deg,radius=radius/3600),800)
            r['images']=candidates(obs,c)[:25]
            r['cone_rows_returned']=len(obs);r['possibly_paginated']=len(obs)==800
        except Exception as er:r['state']='lookup_failed';r['reason']=str(er)
        result.append(r); print(r['id'],r['state'],len(r['images']),flush=True)
        json_out(out,{'note':'Archive candidates only. Verify input FITS footprint, target identity, filters and SN epoch before rendering/publishing. No files downloaded.','targets':result})
def export(records,generated,site,ids):
    if not ids:raise ValueError('Explicit --id allowlist required, no implicit publication')
    rc={r['id']:r for r in records}
    report=json.loads((generated/'run-report.json').read_text())
    success={r['id'] for r in report['targets'] if r['state']=='rendered'}
    prepared=[]
    # Validate full planned set before touching any catalogue file.
    for i in ids:
        if i not in rc or i not in success:raise ValueError(f'Not in successfully rendered set: {i}')
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_+.-]*',i):raise ValueError('Bad ID')
        png=generated/(i+'.png'); js=generated/(i+'.json')
        m=json.loads(js.read_text())
        if m.get('id')!=i or m.get('display_only')!=True or m.get('common_valid_fraction',0)<.8:raise ValueError(f'Invalid sidecar for {i}')
        with Image.open(png) as img:
            if img.format!='PNG':raise ValueError('Expected PNG thumbnail')
            img.verify()
        for b in m['bands']:
            for p in b['products']:check_url(p['archive'])
        tag=hashlib.sha256(png.read_bytes()+js.read_bytes()).hexdigest()[:12]
        path=f'assets/img/generated/{i}-{tag}.png';jpath=f'assets/img/generated/{i}-{tag}.json'
        o={'mode':m['mode'],'scene':m['scene'],'source':m.get('source'),'fov_arcsec':m['fov_arcsec'],'bands':[b['filter'] for b in m['bands']],
           'channels':m['channels'],'credit':m.get('credit'),'provenance_file':jpath,'epoch_source':m.get('epoch_source'),
           'products':[{'label':b['filter']+' · '+p['product'],'url':p['archive']} for b in m['bands'] for p in b['products']]}
        prepared.append((i,png,js,path,jpath,o))
    for i,png,js,path,jpath,o in prepared:
        write_atomic(site/path,png.read_bytes());write_atomic(site/jpath,js.read_bytes())
        rc[i].update(thumbnail=path,thumbnail_meta=o,image_credit=o['credit'],image_credit_zh=o['credit'])
    json_out(site/'data/systems.json',records)
    write_atomic(site/'assets/js/data.js',('window.LENS_SYSTEMS = '+json.dumps(records,ensure_ascii=False,indent=2)+';\n').encode())
    print('Updated local site copy:',len(prepared),counts(records))
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--site',type=Path,default=ROOT)
    sub=ap.add_subparsers(dest='command',required=True)
    q=sub.add_parser('inventory');q.add_argument('--out',type=Path,default=Path('thumbnail-inventory.csv'))
    q=sub.add_parser('discover');q.add_argument('--id',action='append',default=[]);q.add_argument('--out',type=Path,default=Path('mast-candidates.json'));q.add_argument('--limit',type=int,default=8);q.add_argument('--radius',type=float,default=15)
    q=sub.add_parser('export');q.add_argument('--id',action='append',required=True);q.add_argument('--generated',type=Path,required=True)
    a=ap.parse_args(); rr=json.loads((a.site/'data/systems.json').read_text())
    if a.command=='inventory':inventory(rr,a.out)
    elif a.command=='discover':
        if not(1<=a.limit<=124 and 1<=a.radius<=60):ap.error('Invalid radius or limit')
        discover(rr,set(a.id),a.out,a.radius,a.limit)
    else:export(rr,a.generated,a.site,set(a.id))
if __name__=='__main__':main()
