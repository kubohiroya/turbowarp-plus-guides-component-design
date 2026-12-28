// 英語版：配布する部品と作品が日本語版と同じブロックで、日本語が残っていないか。
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {unzipSync,strFromU8} from 'fflate';
const text=file=>fs.readFile(file,'utf8'),json=async file=>JSON.parse(await text(file));
const japanese=/[ぁ-んァ-ヶ一-龥、。「」　]/;
const load=async file=>{const files=unzipSync(await fs.readFile(file));return {files,data:JSON.parse(strFromU8(files['project.json']??files['sprite.json']))}};
const targets=data=>data.targets??[data];
const strings=x=>typeof x==='string'?[x]:x&&typeof x==='object'?Object.values(x).flatMap(strings):[];
const call='calculate score %s %s %s',inputs=['count','rate','cap'];
test('en: glossary links reach the lines of the conversations',async()=>{
 const ids=new Set([...(await text('docs/en/talk-lessons/index.html')).matchAll(/ id="([^"]+)"/g)].map(m=>m[1])),page=await text('docs/en/glossary.html');
 for(const [id,,,,refs] of await json('story/glossary.json')){
  assert.ok(page.includes(`id="term-${id}"`),id);
  for(const ref of refs)assert.ok(ids.has(ref)&&page.includes('talk-lessons/index.html#'+ref),ref);
 }
 for(let i=1;i<16;i++)assert.ok(page.includes(`id="term-${String(i).padStart(2,'0')}"`));
});
test('en: the component and its clients have the same blocks and no Japanese',async()=>{
 const names=(await fs.readdir('docs/clients')).sort(),page=await text('docs/en/component-lab.html');
 assert.deepEqual((await fs.readdir('docs/en/clients')).sort(),names);
 const shape=data=>targets(data).map(t=>Object.entries(t.blocks).map(([id,b])=>[id,b.opcode,b.next,b.parent,Object.keys(b.inputs)]));
 for(const name of names){
  assert.ok(page.includes(`href="clients/${name}"`),name);
  const ja=await load('docs/clients/'+name),en=await load('docs/en/clients/'+name);
  assert.deepEqual(shape(en.data),shape(ja.data),name);
  const ids=new Set(targets(ja.data).flatMap(t=>Object.keys(t.variables)));
  assert.deepEqual(strings(en.data).filter(s=>japanese.test(s)&&!ids.has(s)),[],name);
  for(const costume of targets(en.data).flatMap(t=>t.costumes)){
   assert.ok(en.files[costume.md5ext],name+' '+costume.name);assert.ok(!japanese.test(strFromU8(en.files[costume.md5ext])),name);
  }
 }
});
test('en: both clients and unit 14 use the component that is given out',async()=>{
 const sprite=targets((await load('docs/en/clients/score-component.sprite3')).data)[0];
 assert.equal(sprite.name,'Score component');assert.deepEqual(Object.values(sprite.variables).map(v=>v[0]).sort(),['result','status']);
 const prototype=Object.values(sprite.blocks).find(b=>b.opcode==='procedures_prototype');
 assert.equal(prototype.mutation.proccode,call);assert.deepEqual(JSON.parse(prototype.mutation.argumentnames),inputs);
 for(const name of ['star-client.sb3','quiz-client.sb3']){
  const client=targets((await load('docs/en/clients/'+name)).data).find(t=>t.name==='Score component');
  for(const [id,block] of Object.entries(sprite.blocks))assert.deepEqual(client.blocks[id],block,name);
 }
 // 学習者は読み込んだ部品を、第14単元と同じ名前のブロックで呼ぶ。
 const unit=targets((await load('docs/en/talk-lessons/transfer.sb3')).data).find(t=>t.name==='Practice');
 assert.ok(Object.values(unit.blocks).some(b=>b.opcode==='procedures_call'&&b.mutation.proccode===call));
});
test('en: every use of an argument has the name in its definition',async()=>{
 for(const {id} of (await json('story/course.json')).lessons)for(const t of targets((await load(`docs/en/talk-lessons/${id}.sb3`)).data)){
  const known=new Set(Object.values(t.blocks).filter(b=>b.opcode==='procedures_prototype').flatMap(b=>JSON.parse(b.mutation.argumentnames)));
  for(const b of Object.values(t.blocks))if(b.opcode==='argument_reporter_string_number')assert.ok(known.has(b.fields.VALUE[0]),id+' '+b.fields.VALUE[0]);
 }
});
test('en: result figures come from the English editor and show the same values',async()=>{
 const guide=await json('story/guide.json'),values=svg=>[...svg.matchAll(/>(-?[\d.]+)</g)].map(m=>m[1]).sort();
 for(const [id,steps] of Object.entries(guide))for(const i of steps.keys()){
  if(!steps[i].figure)continue;
  const name=`figures/guide/${id}-${i+1}.svg`,en=await text('story/locales/en/'+name),ja=await text('story/lessons/'+name);
  assert.ok(!japanese.test(en),name+': npm run figures:guide -- '+id+' --locale=en');
  assert.deepEqual(values(en),values(ja),name);
 }
});
