"""Bounded access to uncompressed FITS in public astronomy archives."""
import io
import re
import time
from urllib.request import Request, urlopen
from urllib.parse import urlparse
import numpy as np
from astropy.io import fits
ALLOWED={'mast.stsci.edu','archive.stsci.edu','stpubdata.s3.us-east-1.amazonaws.com','ps1images.stsci.edu','lweb.cfa.harvard.edu','nasa-irsa-euclid-dr1.s3.amazonaws.com','www.legacysurvey.org'}
DT={8:'u1',16:'>i2',32:'>i4',64:'>i8',-32:'>f4',-64:'>f8'}
def check_url(url):
    p=urlparse(url)
    if p.scheme!='https' or p.hostname not in ALLOWED or p.username or p.password:
        raise ValueError('Not an approved public FITS archive URL')
    return url
class RemoteFITS:
    def __init__(self,url,limit=96*1024**2):
        self.url=check_url(url); self.limit=limit; self.total=None;self.transferred=0;self.etag=None
    def read(self,start,n):
        if self.total is not None: n=min(n,self.total-start)
        if n<=0 or self.transferred+n>self.limit: raise ValueError('Remote byte budget or EOF')
        end=start+n-1
        hdr={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity'}
        if self.etag: hdr['If-Match']=self.etag
        last=None
        for attempt in range(2):
            try:
                with urlopen(Request(self.url,headers=hdr),timeout=23) as r:
                    check_url(r.geturl())
                    m=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',r.headers.get('Content-Range',''))
                    if r.status!=206 or not m or (int(m[1]),int(m[2]))!=(start,end):
                        raise ValueError('Archive did not honor exact HTTP Range')
                    if self.total is not None and int(m[3])!=self.total:raise ValueError('Archive size changed during read')
                    self.total=int(m[3]); self.etag=r.headers.get('ETag',self.etag)
                    out=r.read(n+1)
                if len(out)!=n: raise IOError('Truncated archive response')
                self.transferred+=n;return out
            except ValueError:raise
            except OSError as er:
                last=er;time.sleep(.3)
        raise IOError(f'Archive range failed: {last}')
    def headers(self):
        off=0; found={}
        for j in range(40):
            if self.total is not None and off>=self.total:break
            a=b''
            for k in range(6):
                a+=self.read(off+len(a),28800*(2**k))
                if any(a[i:i+8]==b'END     ' for i in range(0,len(a),80)):break
            else:raise ValueError(f'FITS header without END marker at byte {off}')
            stream=io.BytesIO(a)
            try: h=fits.Header.fromfile(stream)
            except Exception as e: raise ValueError(f'Invalid uncompressed FITS header at byte {off}: {e}') from e
            nd=h.get('NAXIS',0)
            shape=tuple(h[f'NAXIS{i}'] for i in range(1,nd+1))
            n=(int(np.prod(shape)) if shape else 0)
            bit=h['BITPIX']; dat=off+stream.tell()
            if h.get('ZIMAGE'): raise ValueError('Tile-compressed FITS: use a local file')
            span=(n+h.get('PCOUNT',0))*abs(bit)//8*h.get('GCOUNT',1)
            key=h.get('EXTNAME','PRIMARY').upper()
            if key not in found:found[key]=(h,dat,shape)
            if key=='WHT' and ('SCI' in found or found['PRIMARY'][2]):break
            off=dat+((span+2879)//2880)*2880
            if self.total is not None and off==self.total:break
        return found
    def section(self,ext,bounds):
        h,off,shape=ext
        if len(shape)!=2:raise ValueError('Expected a two-dimensional image')
        x0,x1,y0,y1=bounds;nx,ny=shape
        if not (0<=x0<x1<=nx and 0<=y0<y1<=ny):raise ValueError('Bad crop bounds')
        bit=h['BITPIX']; n=abs(bit)//8
        b=self.read(off+y0*nx*n,(y1-y0)*nx*n)
        a=np.frombuffer(b,dtype=DT[bit]).reshape(y1-y0,nx)[:,x0:x1]
        z=a.astype('float64')*h.get('BSCALE',1)+h.get('BZERO',0)
        if 'BLANK' in h and bit>0:z[a==h['BLANK']]=np.nan
        return z
