"""Smoke-test actual static website with headless Chromium (optional test deps)."""
import argparse,functools,http.server,json,os,re,threading
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--site',type=Path,default=Path(__file__).resolve().parents[2])
 ap.add_argument('--browser',default='chromium')
 ap.add_argument('--screenshots',type=Path)
 args=ap.parse_args(); root=args.site.resolve()
 class Handler(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
  def copyfile(self,source,out):
   try:super().copyfile(source,out)
   except (BrokenPipeError,ConnectionResetError):pass
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
 t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
 u=f'http://127.0.0.1:{server.server_port}/'
 with sync_playwright() as p:
  import shutil
  b=p.chromium.launch(executable_path=shutil.which(args.browser),headless=True,args=['--no-sandbox'])
  for width in (1380,390):
   page=b.new_page(viewport={"width":width,"height":820})
   page.route(re.compile(r'^https?://(?!127\.0\.0\.1:)'),lambda route:route.abort())
   errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
   page.goto(u,wait_until='domcontentloaded')
   assert page.locator('.chip.active').get_attribute('data-filter')=='All'
   assert page.locator('#count-all').inner_text()==str(len(json.loads((root/'data/systems.json').read_text())))
   for lang in ('en','zh'):
    page.locator(f'.lang-btn[data-lang="{lang}"]').click()
    page.locator('.chip[data-filter="All"]').click()
    page.locator('#search').fill('SN 2022riv')
    page.locator('button[data-id="at2022riv"]').click()
    dialog=page.locator('dialog[open]')
    assert dialog.locator('img.detail-thumb').count()==1
    page.wait_for_function("() => {const e=document.querySelector('dialog[open] img.detail-thumb');return e && e.complete && e.naturalWidth>0;}",timeout=12000)
    assert 'F356W' in dialog.inner_text()
    assert dialog.locator('.thumb-provenance').count()==1
    url=dialog.locator('a',has_text='MAST Portal').get_attribute('href')
    assert parse_qs(urlparse(url).query)['searchQuery']==['21:29:40.212 +00:05:24.18']
    assert ('三波段伪彩色' if lang=='zh' else 'Three-band false color') in dialog.inner_text()
    if args.screenshots:
     args.screenshots.mkdir(parents=True,exist_ok=True)
     dialog.screenshot(path=args.screenshots/f'detail-{width}-{lang}.png')
    page.locator('.dialog-close').click()
    page.locator('#search').fill('APM 08279')
    page.locator('button[data-id="apm08279-5255"]').click()
    if any(r.get('thumbnail_meta',{}).get('source')=='CASTLES' for r in json.loads((root/'data/systems.json').read_text())):
     assert page.locator('dialog[open] .detail-thumb').count()==1
     assert 'CASTLES' in page.locator('dialog[open]').inner_text()
    else:
     assert page.locator('dialog[open] .thumb-unavailable').count()==1
     assert page.locator('dialog[open] .detail-thumb').count()==0
    page.locator('.dialog-close').click()
    page.locator('.chip[data-filter="has-thumbnail"]').click()
    record=next(r for r in json.loads((root/'data/systems.json').read_text()) if r['id']=='apm08279-5255')
    assert page.locator('button[data-id="apm08279-5255"]').count()==int(bool(record.get('thumbnail_meta')))
    page.locator('#search').fill('')
    assert page.locator('.table-thumb').count()>0
    if page.locator('.chip[data-filter="euclid-dr1"]').count():
     page.locator('.chip[data-filter="euclid-dr1"]').click()
     assert page.locator('.table-thumb').count()==5
     page.locator('button[data-id="qj0158-4325"]').click()
     assert 'Euclid DR1-Foundation' in page.locator('dialog[open]').inner_text()
     page.locator('.dialog-close').click()
     page.locator('.chip[data-filter="context-image"]').click()
     assert page.locator('.context-thumb').count()>0
     assert page.locator('button[data-id="qj0158-4325"]').count()==0
   assert not errors,errors
   print(f'PASS Chromium {width}px: visible bilingual all/filter, verified RGB + original positive declination, no fake thumbnail.')
  b.close()
 server.shutdown()
if __name__=='__main__':main()
