// SPDX-License-Identifier: MPL-2.0
// 英語版のうち、この講座だけのもの：用語索引と、配布する部品・作品（docs/clients）。会話と実習作品は共通テンプレートが作る。
//   node scripts/locales.mjs   pura-guides build の後に docs/<言語>/ を仕上げる
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {unzipSync,zipSync,strFromU8,strToU8} from 'fflate';
import YAML from 'yaml';
import {Catalog,current,localizeProject,localizeSprite,localizeSvg,readLocales} from '@kubohiroya/turbowarp-plus-guides-template/src/i18n.mjs';
const json=async file=>JSON.parse(await fs.readFile(file,'utf8'));
const read=async file=>YAML.parse(await fs.readFile(file,'utf8'),{uniqueKeys:true});
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const folder=locale=>'story/locales/'+locale;
/** 操作結果の図（figures:guide）に使う訳。 */
export async function resultWords(locale,id){
 assert.ok((await readLocales('.')).includes(locale),'No translation: '+locale);
 const at=folder(locale);
 const {strings,lines}=await read(`${at}/${id}.yml`),figures=Object.values(lines).flatMap(l=>l.figure?[l.figure.alt,l.figure.caption]:[]);
 return new Catalog(`${locale}/${id}`,(await read(at+'/common.yml')).strings,strings,figures,(await read(at+'/practice/figures.yml')).results);
}
/** 会話の一行ごとに用語索引からの行き先を付け、用語索引を作る。scripts/glossary.py と同じ内容。 */
async function glossary(locale,docs,course){
 const words=(await read(folder(locale)+'/practice/glossary.yml')).terms,terms=await json('story/glossary.json');
 assert.deepEqual(Object.keys(words),terms.map(([id])=>id),locale+': glossary terms');
 const index=docs+'/talk-lessons/index.html',anchors=new Map(),names=[];
 let page=await fs.readFile(index,'utf8');
 for(const [i,{id}] of course.lessons.entries()){
  const unit=await json(`${docs}/talk-lessons/${id}.json`),start=page.indexOf(`<article id="chapter-${String(i+1).padStart(2,'0')}">`),end=page.indexOf('</article>',start);
  const card=page.slice(start,end),at=card.indexOf('<details><summary>Read the conversation</summary>');
  assert.ok(start>=0&&at>=0,id);
  const before=card.slice(0,at);let after=card.slice(at);
  for(const step of unit.sections.flatMap(section=>section.steps)){
   const row=`<li><strong>${step.actor==='pura'?'Pura':'Moko'}</strong> ${esc(step.text)}</li>`,anchor=id+'--'+step.id;
   assert.ok(after.includes(row)&&!anchors.has(anchor),anchor);
   after=after.replace(row,()=>row.replace('<li>',`<li id="${anchor}">`));
   anchors.set(anchor,`Unit ${i+1}, "${esc(unit.title)}"`);
  }
  names.push(unit.term);
  page=page.slice(0,start)+before+after+page.slice(end);
 }
 await fs.writeFile(index,page);
 const articles=terms.map(([id,name,,definition,refs])=>`<article id="term-${id}"><h3>${esc(current(locale+' '+id,words[id].name,name))}</h3><p>${esc(current(locale+' '+id,words[id].definition,definition))}</p><ul>`+
  refs.map(ref=>{assert.ok(anchors.has(ref),ref);return `<li>${anchors.get(ref)}: <a href="talk-lessons/index.html#${ref}">read it in the conversation</a></li>`}).join('')+'</ul></article>');
 // 単元の順番で付いた古いリンク先 term-NN も残す。
 for(const [i,{id}] of course.lessons.entries()){
  const term=(await json(`docs/talk-lessons/${id}.json`)).term,k=terms.findIndex(t=>t[1]===term);
  assert.ok(k>=0,term);articles[k]=`<span id="term-${String(i+1).padStart(2,'0')}"></span>`+articles[k];
 }
 const file=docs+'/glossary.html',html=await fs.readFile(file,'utf8');
 assert.match(html,/<dl>.*?<\/dl>/s);
 await fs.writeFile(file,html.replace(/<dl>.*?<\/dl>/s,()=>`<p>${terms.length} terms.</p><p><a href="https://kubohiroya.github.io/turbowarp-plus-packages/glossary.html">Glossary of all courses (Japanese)</a></p>`+articles.join('')));
}
/** 配布する部品と、それを使う作品。scripts/practice.py の clients() が作った日本語版を訳す。 */
async function clients(locale,docs){
 const at=folder(locale)+'/practice/clients.yml',{strings,cards}=await read(at),names=new Catalog(locale+' clients',strings),drawn=[];
 await fs.mkdir(docs+'/clients',{recursive:true});
 for(const file of (await fs.readdir('docs/clients')).sort()){
  const files=unzipSync(await fs.readFile('docs/clients/'+file)),id=file.replace(/\.\w+$/,''),main=files['project.json']?'project.json':'sprite.json';
  let data=JSON.parse(strFromU8(files[main]));data=main==='project.json'?localizeProject(data,names):localizeSprite(data,names);
  // 背景の説明文。中身のハッシュがファイル名なので、名前も変わる。
  for(const costume of (data.targets??[data]).flatMap(target=>target.costumes)){
   const svg=strFromU8(files[costume.md5ext]);
   if(!/<text/.test(svg))continue;
   const text=strToU8(localizeSvg(svg,cards[id],`${locale} ${file}`)),hash=createHash('md5').update(text).digest('hex');
   delete files[costume.md5ext];files[hash+'.svg']=text;Object.assign(costume,{assetId:hash,md5ext:hash+'.svg'});drawn.push(id);
  }
  files[main]=strToU8(JSON.stringify(data));
  await fs.writeFile(docs+'/clients/'+file,zipSync(files,{mtime:new Date(1980,0,1)}));
 }
 assert.deepEqual(names.unused(strings),[],at+': unused names');assert.deepEqual(drawn.sort(),Object.keys(cards).sort(),at+': cards');
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)for(const locale of await readLocales('.')){
 assert.equal(locale,'en');
 const docs='docs/'+locale,course=await json('story/course.json');
 await glossary(locale,docs,course);await clients(locale,docs);
 const file=docs+'/talk-lessons/build-manifest.json',data=await json(file),at=folder(locale);
 const digest=async p=>createHash('sha256').update(await fs.readFile(p)).digest('hex');
 for(const p of ['story/glossary.json','scripts/locales.mjs',...['glossary','clients','figures'].map(n=>`${at}/practice/${n}.yml`),at+'/pages/component-lab.html'])data.sources[p]=await digest(p);
 for(const n of ['glossary.html','talk-lessons/index.html','component-lab.html',...(await fs.readdir(docs+'/clients')).sort().map(x=>'clients/'+x)])data.files[docs+'/'+n]=await digest(docs+'/'+n);
 await fs.writeFile(file,JSON.stringify(data,null,2)+'\n');
}
