// SPDX-License-Identifier: MPL-2.0
// 会話で見せる「操作した後」の図を作る：npm run figures:guide [-- 単元ID ... --locale=en]
//
// story/guide.json の figure を、実際の Plus Editor で操作して描く。
//   edit: 変更（set/remove/add） parts・highlight: 写すブロックと赤い枠  do: 操作。snap がステージの一場面。
// ステージは実行後のVMの値（位置・吹き出し・変数・リスト）から描くので、結果を手で書かない。
// --locale=en では、訳した作品と英語のエディターから story/locales/en/figures/guide/ に描く。
// 先に npm i --no-save playwright が要る。PLUS_EDITOR_URL と CHROMIUM で使うものを変えられる。
import fs from 'node:fs/promises';
import {createRequire} from 'node:module';
import {unzipSync,zipSync,strToU8} from 'fflate';
import {readProject,select,edit} from './guide.mjs';
import {render} from '@kubohiroya/turbowarp-plus-guides-template/src/block-svg.mjs';
import {resultWords} from './locales.mjs';
import {localizeProject} from '@kubohiroya/turbowarp-plus-guides-template/src/i18n.mjs';
const {chromium}=await import('playwright').catch(()=>createRequire(import.meta.url)('playwright'));
const editor=process.env.PLUS_EDITOR_URL||'https://kubohiroya.github.io/turbowarp-plus-editor/editor.html';
const guide=JSON.parse(await fs.readFile('story/guide.json','utf8'));
const args=process.argv.slice(2),locale=args.find(a=>a.startsWith('--locale='))?.slice(9);
const only=new Set(args.filter(a=>!a.startsWith('--'))),out=(locale?'story/locales/'+locale:'story/lessons')+'/figures/guide';
let t=s=>s;
await fs.mkdir(out,{recursive:true});
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const wide=s=>[...String(s)].reduce((n,c)=>n+(/[^\x00-\x7f]/.test(c)?1:.6),0);
const text=(x,y,s,size,opt='')=>`<text x="${x}" y="${y}" font-family="sans-serif" font-size="${size}" fill="#24384a" ${opt}>${esc(s)}</text>`;
const white=(x,y,s,size)=>`<text x="${x}" y="${y}" font-family="sans-serif" font-size="${size}" fill="#ffffff" text-anchor="middle">${esc(s)}</text>`;
const round=n=>Math.round(n*10)/10;

/** ステージ。変数は上の行、リストはその下に全項目を並べる（実際の表示では長いリストはスクロールする）。 */
function stageSvg({sprites,monitors,label}){
 let s='',x=10,y=10;
 const variables=monitors.filter(m=>!Array.isArray(m.value)),lists=monitors.filter(m=>Array.isArray(m.value));
 for(const m of variables){
  const w=wide(m.name)*14+wide(m.value)*14+42;
  if(x+w>474){x=10;y+=32}
  const v=wide(m.value)*14+18;
  s+=`<rect x="${x}" y="${y}" width="${round(w)}" height="26" rx="5" fill="#e6f0ff" stroke="#b8c7da"/>`+text(x+8,y+18,m.name,14,'font-weight="bold"')+`<rect x="${round(x+w-v-6)}" y="${y+4}" width="${round(v)}" height="18" rx="5" fill="#ff8c1a"/>`+white(round(x+w-v/2-6),y+18,m.value,14);
  x+=round(w)+8;
 }
 if(variables.length)y+=36;
 x=10;let row=0;
 const w=lists.length>3?110:140;
 for(const m of lists){
  const items=m.value.slice(0,10),h=52+23*Math.max(items.length,1);
  if(x+w>478){x=10;y+=row+8;row=0}
  s+=`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="5" fill="#e6f0ff" stroke="#b8c7da"/>`+text(x+w/2,y+18,m.name,14,'font-weight="bold" text-anchor="middle"');
  if(!items.length)s+=text(x+w/2,y+42,'（空）',13,'text-anchor="middle"');
  items.forEach((v,i)=>{s+=text(x+8,y+42+23*i,i+1,13)+`<rect x="${x+28}" y="${y+26+23*i}" width="${w-36}" height="21" rx="4" fill="#fc662c"/>`+white(x+28+(w-36)/2,y+42+23*i,v,14)});
  s+=text(x+w/2,y+h-8,m.value.length>10?'長さ '+m.value.length+'（続きあり）':'長さ '+m.value.length,13,'text-anchor="middle"');
  x+=w+10;row=Math.max(row,h);
 }
 if(row)y+=row+10;
 let height=y+4;
 if(sprites.length){
  height=360;let body='';
  for(const t of sprites){
   const k=t.size/100;
   body+=`<g transform="translate(${round(240+t.x)},${round(180-t.y)}) scale(${k}) rotate(${t.style==='all around'?round(t.direction-90):0}) translate(${-t.center[0]},${-t.center[1]})">${t.svg}</g>`;
  }
  for(const t of sprites)if(t.say){
   const lines=[];for(let r=String(t.say);r;r=r.slice(14))lines.push(r.slice(0,14));
   const bw=Math.max(...lines.map(wide))*16+26,h=lines.length*21+17,px=240+t.x,py=180-t.y-t.center[1]*t.size/100+4;
   const bx=Math.min(Math.max(px+4,6),474-bw),by=Math.max(py-h-12,4);
   body+=`<path d="M${round(px+12)} ${round(by+h-2)} L${round(px+8)} ${round(by+h+12)} L${round(px+26)} ${round(by+h-2)}" fill="#ffffff" stroke="#9fb0bf" stroke-width="2"/><rect x="${round(bx)}" y="${round(by)}" width="${round(bw)}" height="${h}" rx="12" fill="#ffffff" stroke="#9fb0bf" stroke-width="2"/><path d="M${round(px+13)} ${round(by+h-1)} H${round(px+25)}" stroke="#ffffff" stroke-width="4"/>`+lines.map((l,i)=>text(round(bx+13),round(by+24+21*i),l,16)).join('');
  }
  s=body+s;
 }
 return {height:height+62,svg:`<g>${text(2,16,label,17,'font-weight="bold"')}<rect x="0" y="26" width="484" height="${height+34}" rx="8" fill="#e5f0ff" stroke="#9fb0bf" stroke-width="2"/><path d="M12 34 V50 M12 35 C18 31 22 39 29 35 V45 C22 49 18 41 12 45" fill="#4cbf56" stroke="#45993d" stroke-width="2"/><path d="M42 34 h8 l5 5 v7 l-5 5 h-8 l-5 -5 v-7 z" fill="#ec5959"/><svg x="2" y="58" width="480" height="${height}" viewBox="0 0 480 ${height}"><rect width="480" height="${height}" fill="#ffffff"/>${s}</svg></g>`};
}
const browser=await chromium.launch(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{});
try{
 const page=await browser.newPage({viewport:{width:1700,height:1100},locale:locale??'ja'});
 let bytes;
 await page.route('https://guide-figure.invalid/**',route=>route.fulfill({body:Buffer.from(bytes),headers:{'access-control-allow-origin':'*'}}));
 for(const [unit,steps] of Object.entries(guide)){
  if(only.size&&!only.has(unit))continue;
  if(locale){const words=await resultWords(locale,unit);t=s=>words.text(s);t.words=words}
  const {project:path}=JSON.parse(await fs.readFile('story/lessons/'+unit+'.presentation.json','utf8'));
  for(const [i,{figure}] of steps.entries()){
   if(!figure)continue;
   const name=unit+' '+(i+1);let project=await readProject('docs/'+path);
   // 選ぶのは変更前の作品で行い、IDで追う。足したブロックは「add の下」として数える。
   const pick=want=>{const {sprite,id}=select(project,want);return {sprite:sprite.name,id}};
   const parts=(figure.parts??[]).map(p=>({...pick(p),count:p.count,script:p.script}));
   const marks=(figure.highlight??[]).map(pick);
   const before=new Set(project.targets.flatMap(t=>Object.keys(t.blocks)));
   edit(project,figure.edit);
   for(const t of project.targets)for(const k of Object.keys(t.blocks))if(!before.has(k))marks.push({sprite:t.name,id:k});
   // 選び終えてから訳す。ブロックのIDは変わらない。
   if(locale){project=localizeProject(project,t.words);for(const p of [...parts,...marks])p.sprite=t(p.sprite)}
   const files=unzipSync(await fs.readFile('docs/'+path));files['project.json']=strToU8(JSON.stringify(project));bytes=zipSync(files);
   const url=new URL(editor);url.searchParams.set('lang',locale??'ja');url.searchParams.set('project_url','https://guide-figure.invalid/project.sb3');
   await page.goto(url.href,{waitUntil:'domcontentloaded'});
   const sprite=project.targets.find(t=>!t.isStage).name;
   await page.waitForFunction(n=>window.vm?.editingTarget&&vm.runtime.targets.some(t=>t.getName()===n)&&document.querySelector('.injectionDiv > svg.blocklySvg .blocklyBlockCanvas > .blocklyDraggable'),sprite,{timeout:180000});
   await page.waitForTimeout(1500);
   const blocks=[];let drawn=0;
   for(const part of parts){
    await page.evaluate(n=>{const t=vm.runtime.targets.find(t=>t.isOriginal&&t.getName()===n);if(vm.editingTarget!==t)vm.setEditingTarget(t.id)},part.sprite);
    await page.waitForTimeout(1000);
    const inside=await page.evaluate(({part,marks})=>{
     const all=vm.editingTarget.blocks._blocks;let last=part.id;
     for(let i=1;i<(part.count??1)&&all[last].next;i++)last=all[last].next;
     const cut=part.script?null:all[last].next;
     return marks.filter(m=>{for(let b=m.id;b;b=all[b]?.parent){if(b===cut)return false;if(b===part.id)return true}return false});
    },{part,marks:marks.filter(m=>m.sprite===part.sprite)});
    drawn+=inside.length;
    blocks.push({...await page.evaluate(render,{parts:[part.script?{script:part.id}:{block:part.id,count:part.count}],highlight:inside.map(m=>m.id)}),sprite:part.sprite});
   }
   if(parts.length&&drawn<marks.length)throw Error(`${name}: ${drawn} of ${marks.length} highlights`);
   const shots=[];
   for(const [op,a,b] of figure.do??[['flag'],['wait',1500],['snap','実行した結果']]){
    if(op==='flag')await page.evaluate(()=>vm.greenFlag());
    else if(op==='wait')await page.waitForTimeout(a);
    else if(op==='click')await page.evaluate(n=>{vm.runtime.startHats('event_whenthisspriteclicked',null,vm.runtime.targets.find(t=>t.getName()===n))},a);
    else if(op==='key')await page.evaluate(k=>{vm.runtime.startHats('event_whenkeypressed',{KEY_OPTION:k})},a);
    else if(op==='snap'){
     if(!b&&await page.evaluate(()=>vm.runtime.threads.some(t=>!t.updateMonitor&&t.topBlock&&t.stack.length)))throw Error(name+': still running');
     shots.push(await page.evaluate(({label,monitors})=>{
      const [stage,...rest]=vm.runtime.targets;
      return {label,sprites:rest.filter(t=>t.visible).map(t=>{const c=t.getCostumes()[t.currentCostume];return {name:t.getName(),x:t.x,y:t.y,size:t.size,direction:t.direction,style:t.rotationStyle,center:[c.rotationCenterX/(c.bitmapResolution||1),c.rotationCenterY/(c.bitmapResolution||1)],svg:c.asset.decodeText(),say:t.getCustomState('Scratch.looks')?.text}}),
       monitors:monitors.map(m=>{const owner=rest.find(t=>t.getName()===m.sprite)??stage;const v=owner.variables[m.id]??stage.variables[m.id];return {name:v.name,value:v.value}})};
     },{label:t(a),monitors:project.monitors.filter(m=>m.visible&&['data_variable','data_listcontents'].includes(m.opcode)).map(m=>({id:m.id,sprite:m.spriteName}))}));
    }else throw Error('Unknown '+op);
    if(op!=='snap'&&op!=='wait')await page.waitForTimeout(120);
   }
   await page.evaluate(()=>vm.stopAll());
   // 上にブロック、下にステージ。会話の欄は幅が狭いので縦に並べる。
   let y=10,w=300,body='';
   for(const b of blocks){
    if(new Set(blocks.map(b=>b.sprite)).size>1){body+=text(12,y+16,b.sprite+'のコード',17,'font-weight="bold"');y+=22}
    const k=Math.min(1,760/b.width);
    body+=`<g transform="translate(4,${round(y)}) scale(${round(k*100)/100})">${b.svg.replace(/^<svg[^>]*>/,'').replace(/<\/svg>$/,'').replace(/<rect width="\d+" height="\d+" fill="#f9f9f9"\/>/,'')}</g>`;
    y+=b.height*k+4;w=Math.max(w,b.width*k+8);
   }
   for(const s of shots){const r=stageSvg(s);body+=`<g transform="translate(12,${round(y+4)})">${r.svg}</g>`;y+=r.height+12;w=Math.max(w,512)}
   w=Math.ceil(w);y=Math.ceil(y);
   const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${y}" viewBox="0 0 ${w} ${y}" role="img" aria-label="${esc(t(figure.alt))}"><title>${esc(t(figure.title))}</title><rect width="${w}" height="${y}" fill="#f9f9f9"/>${body}</svg>\n`;
   if(/url\(|<style|<script|data:|<image/.test(svg))throw Error(name+': unsupported SVG content');
   await fs.writeFile(`${out}/${unit}-${i+1}.svg`,svg);
   console.log(name,w+'x'+y,JSON.stringify(shots.map(s=>[...s.monitors.map(m=>m.name+'='+m.value),...s.sprites.map(t=>[t.name,Math.round(t.x),Math.round(t.y),t.say].join(' '))])));
  }
 }
}finally{await browser.close()}
