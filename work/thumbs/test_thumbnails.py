import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import warnings
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astropy import units as u
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lens_thumbnails as L

class ThumbnailsTest(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.p=Path(self.temp.name)
        self.c=SkyCoord(359.9999,-26.5,unit='deg')
        self.images=[self.c.spherical_offsets_by(a*u.arcsec,b*u.arcsec) for a,b in [(.72,.54),(-.75,-.59)]]
    def fits(self,band,rot=0,mask=False,stamp=60300.0):
        a=np.deg2rad(rot); s=.047/3600
        w=WCS(naxis=2);w.wcs.ctype=['RA---TAN','DEC--TAN'];w.wcs.crpix=[91.7,108.2]
        w.wcs.cd=np.array([[-s*np.cos(a),s*np.sin(a)],[s*np.sin(a),s*np.cos(a)]])
        w.wcs.crval=[self.c.ra.deg,self.c.dec.deg]
        yy,xx=np.indices((210,195));canvas=np.ones(yy.shape)*.07
        for amp,z in zip([8.,5.],self.images):
            px,py=w.world_to_pixel(z);canvas+=amp*np.exp(-((xx-px)**2+(yy-py)**2)/8)
        wt=np.ones_like(canvas)
        if mask:wt[:,90:111]=0
        ph=fits.PrimaryHDU();ph.header['FILTER']=band;ph.header['MJD-OBS']=stamp
        sci=fits.ImageHDU(canvas,w.to_header(),name='SCI');sci.header['BUNIT']='MJy/sr'
        path=self.p/(band+'.fits')
        fits.HDUList([ph,sci,fits.ImageHDU(wt,name='WHT')]).writeto(path,overwrite=True)
        return path
    def call(self,files,center=None,scene='lens'):
        bands=[]
        for um,p in files:
            bands.append(dict(filter=p.stem,um=um,sources=[dict(local=p.name,reference='https://archive.stsci.edu/fake.fits')]))
        t={'id':'test','center':center or [self.c.ra.deg,self.c.dec.deg],
           'center_role':'test center','center_source':'Synthetic regression only','fov_arcsec':4.8,'bands':bands,
           'scene':scene,'epoch_source':'synthetic',
           'anchors':[{'name':str(i),'position':[z.ra.deg,z.dec.deg]} for i,z in enumerate(self.images)]}
        (self.p/'m.json').write_text(json.dumps({'targets':[t]}))
        (self.p/'db.json').write_text(json.dumps([{'id':'test','category':'Lensed QSO' if scene=='lens' else 'Lensed SN'}]))
        rc=L.main(['--manifest',str(self.p/'m.json'),'--catalogue',str(self.p/'db.json'),'--pixels','192','--out',str(self.p/'out')])
        return rc,self.p/'out'
    def test_rotated_rgb_icrs_wrap_and_scale(self):
        p=self.fits('F475W',-37);q=self.fits('F814W',21);r=self.fits('F160W',68)
        rc,out=self.call([(.477,p),(.805,q),(1.537,r)]);self.assertEqual(rc,0)
        z=json.loads((out/'test.json').read_text());self.assertEqual(z['mode'],'rgb');self.assertGreater(z['common_valid_fraction'],.999)
        self.assertTrue(all(x['max_relative_arcsec']<.013 for x in z['compact_anchor_checks']))
        with Image.open(out/'test.png') as png:self.assertEqual(png.size,(192,192))
        w,_=L.make_grid(self.c,4.8,192)
        self.assertLess(float(w.world_to_pixel(self.images[0])[0]),95.5)
        self.assertGreater(float(w.world_to_pixel(self.images[0])[1]),95.5)
    def test_real_two_planes_no_synthetic_channel(self):
        p=self.fits('F475W'); q=self.fits('F814W',17)
        rc,d=self.call([(.48,p),(.80,q)])
        self.assertEqual(rc,0);z=json.loads((d/'test.json').read_text());self.assertEqual(z['mode'],'two_band')
        self.assertEqual(set(z['channels']),{'left','right'})
    def test_bad_coverage_rejected(self):
        p=self.fits('F475W',mask=True)
        rc,d=self.call([(.48,p)])
        self.assertEqual(rc,1);self.assertFalse((d/'test.png').exists())
    def test_wrong_sky_rejected(self):
        p=self.fits('F475W')
        rc,d=self.call([(.48,p)],center=[5.1,-26.5])
        self.assertEqual(rc,1);self.assertFalse((d/'test.png').exists())
    def test_sn_mixed_epochs_rejected(self):
        p=self.fits('F475W',stamp=60300);q=self.fits('F814W',stamp=60310)
        rc,d=self.call([(.48,p),(.80,q)],scene='transient_field')
        self.assertEqual(rc,1);self.assertFalse((d/'test.png').exists())
if __name__=='__main__':unittest.main()
