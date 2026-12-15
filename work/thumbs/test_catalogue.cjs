const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict'),path=require('node:path');
const root=process.argv[2]||path.resolve(__dirname,'../..');
const read=(p)=>fs.readFileSync(path.join(root,p),'utf8');
const table=new Map();
const document={querySelector(s){if(!table.has(s))table.set(s,{showModal(){this.open=true}});return table.get(s)},querySelectorAll(){return []}};
const ctx=vm.createContext({window:{},document,URL,localStorage:{getItem(){return null}}});
vm.runInContext(read('assets/js/data.js'),ctx);
const app=read('assets/js/app.js').split('document.querySelector("#count-all").textContent')[0];
const snapshot=JSON.parse(read('data/systems.json'));
assert.deepEqual(JSON.parse(JSON.stringify(ctx.window.LENS_SYSTEMS)),snapshot);
vm.runInContext(read('assets/js/most-audit.js'),ctx);
vm.runInContext(app,ctx);
const cat=JSON.parse(JSON.stringify(ctx.window.LENS_SYSTEMS));
const stable=rows=>rows.map(r=>[r.id,r.thumbnail,r.thumbnail_meta,r.most_qso_priority,r.most_qso_candidate]);
assert.deepEqual(stable(cat),stable(snapshot));
const ids=new Set(cat.map(r=>r.id));assert.equal(ids.size,cat.length);
const rows={};
for(const a of cat){
 assert(!a.catalogue_duplicate_of||ids.has(a.catalogue_duplicate_of));
 if(a.thumbnail_meta){
   assert(fs.existsSync(path.join(root,a.thumbnail)));assert(fs.existsSync(path.join(root,a.thumbnail_meta.provenance_file)));
   const q=JSON.parse(read(a.thumbnail_meta.provenance_file));assert.equal(q.id,a.id);
 }
 const s=JSON.stringify(a.id);
 for(const lang of ['en','zh']){
  const all=vm.runInContext(`lang="${lang}";activeFilter="All";matchesFilter(systems.find(x=>x.id===${s}));`,ctx);assert(all);
  vm.runInContext(`openDetails(${s});`,ctx);
  const html=table.get('#dialogBody').innerHTML;
  const mast=html.match(/href="([^"]+)" target="_blank" rel="noreferrer">MAST Portal/);
  if(mast)assert.equal(new URL(mast[1]).searchParams.get('searchQuery'),a.mast_query||`${a.ra} ${a.dec}`);
  const im=vm.runInContext(`activeFilter="has-thumbnail"; matchesFilter(systems.find(x=>x.id===${s}))`,ctx);
  assert.equal(im,html.includes('detail-thumb'));assert(!html.includes('q0957-561.svg'));assert(!html.includes('undefined'));
  if(a.thumbnail_meta)assert(html.includes(lang==='zh'?'裁剪与档案来源':'Crop and archive provenance'));
  if(!im)assert(html.includes(lang==='zh'?'暂无核验观测图':'No verified observation image'));
 }
}
console.log('PASS: JSON/browser parity, unique IDs, assets, bilingual detail/filter/MAST rendering for',cat.length,'records');

const historical=cat.filter(r=>r.most_qso_priority);
assert.equal(historical.length,8);
assert.equal(cat.filter(r=>r.integrated_catalog_magnitude).length,76);
assert.equal(historical.filter(r=>r.most_partial_screen.maximum_separation_status==="passes").length,7);
for(const r of cat.filter(r=>r.integrated_catalog_magnitude&&!r.faintest_component)) assert.equal(r.faintest_image_mag,undefined);
for(const locale of ["en","zh"]){
 const ids=vm.runInContext(`lang="${locale}";activeFilter="most-history";JSON.stringify(systems.filter(matchesFilter).map(x=>x.id));`,ctx);
 assert.deepEqual(JSON.parse(ids),historical.map(x=>x.id));
 vm.runInContext('openDetails("b1422-231")',ctx);
 const html=table.get('#dialogBody').innerHTML;
 assert(html.includes("1.288″ / 0.499″"));
 assert(html.includes("19.68 ± 0.04 F791W"));
 assert(html.includes(locale==="zh"?"未达到 1.64":"falls below 1.64"));
 vm.runInContext('openDetails("sdss1406-6126")',ctx);
 assert(table.get('#dialogBody').innerHTML.includes(locale==="zh"?"双像透镜类星体":"Doubly imaged quasar"));
}
