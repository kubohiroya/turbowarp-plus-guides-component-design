"""Check native block topology, selected semantics, and generated artifacts.
The subset evaluator is not a replacement for the Scratch VM."""
import json,operator,unittest,copy
from pathlib import Path
from zipfile import ZipFile
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
def load(path,key='project.json'):
    with ZipFile(path) as z:
        obj=json.loads(z.read(key))
        for t in obj['targets'] if key=='project.json' else [obj]:
            for c in t['costumes']:assert c['md5ext'] in z.namelist(),c
    return obj
def lab(ident):return ROOT/'docs/talk-lessons'/f'{ident}.sb3'
def client(name):return ROOT/'docs/clients'/name
class Runner:
    def __init__(self,path,key='project.json'):
        obj=load(path,key)
        self.t=next(t for t in obj['targets'] if not t['isStage']) if key=='project.json' else obj
        self.blocks=self.t['blocks'];self.vars={k:v[1] for k,v in self.t['variables'].items()}
        self.args=[];self.steps=0;self.defs={}
        for k,b in self.blocks.items():
            if b['next']:assert self.blocks[b['next']]['parent']==k,(path,k,b['next'])
            for inp in b['inputs'].values():
                if isinstance(inp[1],str):assert self.blocks[inp[1]]['parent']==k,(path,k,inp)
                elif isinstance(inp[1],list) and inp[1][0]==12:assert inp[1][2] in self.vars
            assert b['topLevel']==(b['parent'] is None)
            if 'VARIABLE' in b['fields']:assert b['fields']['VARIABLE'][1] in self.vars
            if b['opcode']=='procedures_definition':
                p=self.blocks[b['inputs']['custom_block'][1]]['mutation']
                assert p['proccode'] not in self.defs
                self.defs[p['proccode']]=(b['next'],json.loads(p['argumentids']),json.loads(p['argumentnames']))
        for b in self.blocks.values():
            if b['opcode']=='procedures_call':
                name=b['mutation']['proccode'];assert name in self.defs
                assert list(b['inputs'])==self.defs[name][1]
    def literal(self,i):
        if i[0]==12:return self.vars[i[2]]
        if i[0] in (4,5,6,7,8):return float(i[1]) if '.' in i[1] else int(i[1])
        return i[1]
    def input(self,b,n):
        ref=b['inputs'][n][1]
        return self.eval(ref) if isinstance(ref,str) else self.literal(ref)
    def eval(self,k):
        b=self.blocks[k];op=b['opcode'];a=lambda n:self.input(b,n)
        if op=='argument_reporter_string_number':return self.args[-1][b['fields']['VALUE'][0]]
        if op=='operator_join':return str(a('STRING1'))+str(a('STRING2'))
        name=op.removeprefix('operator_')
        if name=='not':return not a('OPERAND')
        if name=='or':return a('OPERAND1') or a('OPERAND2')
        if name in ('add','multiply','mod'):return {'add':operator.add,'multiply':operator.mul,'mod':operator.mod}[name](a('NUM1'),a('NUM2'))
        if name in ('equals','gt','lt'):return {'equals':operator.eq,'gt':operator.gt,'lt':operator.lt}[name](a('OPERAND1'),a('OPERAND2'))
        raise AssertionError(op)
    def run(self,key):
        while key:
            self.steps+=1;assert self.steps<50000,'infinite execution'
            b=self.blocks[key];op=b['opcode'];a=lambda n:self.input(b,n)
            if op=='data_setvariableto':self.vars[b['fields']['VARIABLE'][1]]=a('VALUE')
            elif op in ['control_if','control_if_else']:
                if a('CONDITION'):self.run(b['inputs']['SUBSTACK'][1])
                elif op=='control_if_else':self.run(b['inputs']['SUBSTACK2'][1])
            elif op=='procedures_call':
                h,ids,names=self.defs[b['mutation']['proccode']]
                values=[a(i) for i in ids];self.args.append(dict(zip(names,values)))
                self.run(h);self.args.pop()
            else:assert op in ('event_whenflagclicked','event_whenkeypressed'),op
            key=b['next']
    def proc(self,name,*values):
        h,ids,names=self.defs[name];self.args.append(dict(zip(names,values)));self.run(h);self.args.pop()
    def start(self):self.run(next(k for k,b in self.blocks.items() if b['opcode']=='event_whenflagclicked'))
    def press(self,key):self.run(next(k for k,b in self.blocks.items() if b['opcode']=='event_whenkeypressed' and b['fields']['KEY_OPTION'][0]==key))
    def value(self,name):return self.vars['v_'+name]
    def change(self,name,val,initial=None):
        b=next(b for b in self.blocks.values() if b['opcode']=='data_setvariableto' and b['fields']['VARIABLE'][0]==name and (initial is None or b['inputs']['VALUE'][1][1]==str(initial)))
        b['inputs']['VALUE']=[1,[4 if isinstance(val,(int,float)) else 10,str(val)]]
    def break_cap(self):
        for b in self.blocks.values():
            if b['opcode']!='data_setvariableto' or b['fields']['VARIABLE'][0]!='結果':continue
            ref=b['inputs']['VALUE'][1]
            if isinstance(ref,str) and self.blocks[ref]['opcode']=='argument_reporter_string_number' and self.blocks[ref]['fields']['VALUE'][0]=='上限':
                self.blocks[ref]['fields']['VALUE'][0]='個数' # intentionally break cap, not a valid solution
                return
        raise AssertionError('cap assignment missing')
class Links(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.hrefs=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if 'href' in a:self.hrefs.append(a['href'])

class Tests(unittest.TestCase):
    def test_practice_variable_panel(self):
        course=json.loads((ROOT/'story/course.json').read_text())
        for lesson in course['lessons']:
            ident=lesson['id']
            with self.subTest(ident=ident):
                with ZipFile(ROOT/f'docs/talk-lessons/{ident}.sb3') as z:
                    sample=json.loads(z.read('project.json'))
                expected=[{'sprite':m['spriteName'],'id':m['id']} for m in sample['monitors']
                          if m['visible'] and m['opcode'] in ('data_variable','data_listcontents')]
                self.assertTrue(expected)
                with ZipFile(ROOT/f'docs/work/{ident}-4.0.sb3') as z:
                    project=json.loads(z.read('project.json'))
                    workspace=json.loads(z.read('tw-plus/workspace.json'))
                self.assertEqual(workspace['slices']['variablePanel']['variables'],expected)
                owners={None if t['isStage'] else t['name']:t for t in project['targets']}
                for item in expected:
                    owner=owners[item['sprite']]
                    self.assertIn(item['id'],owner['variables'] | owner['lists'])
                self.assertFalse(any(m['visible'] for m in project['monitors']
                                     if m['opcode'] in ('data_variable','data_listcontents')))
                self.assertIn('上の「変数」',json.dumps(project,ensure_ascii=False))

    def test_guided_operations(self):
        """操作を頼む台詞は実在のブロックを指し、直後の台詞が結果の図を見せる。"""
        guide=json.loads((ROOT/'story/guide.json').read_text())
        course=json.loads((ROOT/'story/course.json').read_text())
        self.assertEqual({l['id'] for l in course['lessons']}-set(guide),set())
        for ident,steps in guide.items():
            d=json.loads((ROOT/f'story/lessons/{ident}.k4.yml').read_text())
            says=[(k,v) for a in d['scenes']['practice'] for k,v in a.items() if k.endswith('.say')]
            blocks=Runner(lab(ident)).blocks
            for i,step in enumerate(steps,1):
                with self.subTest(ident=ident,step=i):
                    at=next(n for n,(_,v) in enumerate(says) if v['anchor']==f'{ident}-guide-{i}-ask')
                    (who,ask),(other,result)=says[at:at+2]
                    self.assertEqual((who,other,result['anchor']),('Pura.say','Moko.say',f'{ident}-guide-{i}-result'))
                    self.assertEqual((ask['text'],result['text']),(step['ask'],step['see']))
                    self.assertEqual(blocks[ask['point']['block']]['opcode'],step['point']['block'])
                    if 'input' in ask['point']:self.assertIn(ask['point']['input'],blocks[ask['point']['block']]['inputs'])
                    svg=(ROOT/'story/lessons'/d['assets'][result['figure']['asset']]['file']).read_text()
                    self.assertIn(f"<title>{step['figure']['title']}</title>",svg,'npm run figures:guide')
                    for e in step['figure']['edit']:
                        if 'remove' not in e:self.assertIn(f">{e.get('to',e.get('item'))}<",svg)
    def test_all_practices(self):
        cases={
        'simplicity':{'簡単':6,'複雑':6},'responsibility':{'得点':6,'表示':'得点: 6'},
        'contract':{'結果':10,'状態':'OK'},'local-state':{'A結果':6,'B結果':8,'結果':8},
        'small-test':{'成功':3,'失敗':0},'parameter':{'星固定':6,'問固定':4,'星部品':6,'問部品':6},
        'different-jobs':{'星別':6,'問別':6,'星共通':6,'問共通':6},
        'needed-only':{'必要な結果':10,'多機能結果':10},
        'dependency':{'暗黙前':6,'暗黙後':15,'明示前':6,'明示後':6},
        'replaceable':{'A結果':10,'B結果':10,'一致':'OK'},
        'invalid-input':{'結果':0,'状態':'NG'},'two-clients':{'星結果':10,'問結果':6,'成功':4,'失敗':0},
        'instructions':{'応答':'得点: 8'},'transfer':{'結果':6,'状態':'OK'},'capstone':{'星結果':10,'問結果':6,'成功':4,'失敗':0}}
        for ident,check in cases.items():
            with self.subTest(ident=ident):
                r=Runner(lab(ident));r.start()
                for k,val in check.items():self.assertEqual(r.value(k),val,k)
    def test_changed_inputs(self):
        cases=[('simplicity','個数',6,None,{'簡単':12,'複雑':12}),('contract','上限',15,None,{'結果':12}),
            ('different-jobs','問倍率',3,None,{'星別':6,'問別':9,'星共通':9,'問共通':9}),
            ('needed-only','方式',1,None,{'必要な結果':10,'多機能結果':15}),
            ('dependency','隠れ単価',7,5,{'暗黙前':6,'暗黙後':21,'明示前':6,'明示後':6}),
            ('replaceable','個数',2,None,{'A結果':6,'B結果':6,'一致':'OK'}),('instructions','個数',-1,None,{'応答':'入力を確認'})]
        for ident,key,value,initial,checks in cases:
            with self.subTest(ident=ident):
                r=Runner(lab(ident));r.change(key,value,initial);r.start()
                for k,expected in checks.items():self.assertEqual(r.value(k),expected)
        for count,expected,status in [(0,0,'OK'),(100,10,'OK'),(101,0,'NG'),(2.5,0,'NG'),(3,9,'OK')]:
            r=Runner(lab('invalid-input'));r.change('個数',count);r.start();self.assertEqual((r.value('結果'),r.value('状態')),(expected,status))
    def test_component_contract_and_clients(self):
        r=Runner(client('score-component.sprite3'),'sprite.json')
        self.assertEqual(set(r.vars),{'v_結果','v_状態'})
        self.assertEqual([b['opcode'] for b in r.blocks.values() if b['topLevel']],['procedures_definition'])
        for values,result,status in [((4,3,10),10,'OK'),((2,3,10),6,'OK'),((0,0,0),0,'OK'),((5,2,10),10,'OK'),((100,100,100),100,'OK'),
                                      ((-1,3,10),0,'NG'),((2,3.5,10),0,'NG'),((2,3,101),0,'NG'),((3,3,-1),0,'NG'),((2,3,10),6,'OK')]:
            r.proc('得点を計算する %s %s %s',*values)
            self.assertEqual((r.value('結果'),r.value('状態')),(result,status),values)
        for name in ['star-client.sb3','quiz-client.sb3']:
            c=Runner(client(name))
            # Compare actual same procedure blocks, not duplicated descriptions.
            self.assertEqual({k:c.blocks[k] for k in r.blocks},r.blocks)
            self.assertEqual(c.t['broadcasts'],{})
            c.start();self.assertEqual((c.value('結果'),c.value('状態')),(0,'OK'))
            if name.startswith('star'):
                for _ in range(4):c.press('space')
                self.assertEqual((c.value('星個数'),c.value('結果')),(4,10))
            else:
                for k in 'ab':c.press(k)
                self.assertEqual((c.value('正解数'),c.value('問題'),c.value('結果')),(2,3,6))
                c.press('a');self.assertEqual(c.value('正解数'),2)
                c.start();c.press('b');c.press('a');self.assertEqual(c.value('結果'),0)
    def test_regression_detects_broken_cap(self):
        r=Runner(lab('two-clients'));r.start();self.assertEqual((r.value('成功'),r.value('失敗')),(4,0))
        broken=Runner(lab('two-clients'));broken.break_cap();broken.start()
        self.assertEqual((broken.value('成功'),broken.value('失敗')),(3,1))
        r.start();self.assertEqual((r.value('成功'),r.value('失敗')),(4,0))
    def test_course_and_glossary(self):
        course=json.loads((ROOT/'story/course.json').read_text());acts=json.loads((ROOT/'story/activities.json').read_text())['items']
        self.assertEqual(len(course['lessons']),15);self.assertEqual(len(acts),30)
        talk=Links();talk.feed((ROOT/'docs/talk-lessons/index.html').read_text())
        gloss=Links();gloss.feed((ROOT/'docs/glossary.html').read_text())
        self.assertEqual(len(talk.ids),len(set(talk.ids)))
        terms=json.loads((ROOT/'story/glossary.json').read_text());self.assertEqual(len(terms),15)
        for term in terms:
            self.assertIn('term-'+term[0],gloss.ids)
            for anchor in term[4]:self.assertIn(anchor,talk.ids);self.assertIn('talk-lessons/index.html#'+anchor,gloss.hrefs)
        for l in course['lessons']:
            ident=l['id'];self.assertEqual(len([a for a in acts if a['lesson']==ident]),2)
            integrated=load(ROOT/'docs/work'/f'{ident}-4.0.sb3')
            practice=next(t for t in integrated['targets'] if t['name']=='実習')
            self.assertIn('puraSend',practice['blocks'])
            self.assertTrue(any(b['opcode']=='event_whenbroadcastreceived' for b in practice['blocks'].values()))
            self.assertFalse(any(b['opcode']=='event_whenflagclicked' for b in practice['blocks'].values()))
            self.assertEqual(len(integrated['targets'])>=4,True)
        self.assertTrue((ROOT/'docs/english.html').is_file())
        handoff=Links();handoff.feed((ROOT/'docs/component-lab.html').read_text())
        for name in ['score-component.sprite3','star-client.sb3','quiz-client.sb3','blank-client.sb3']:
            self.assertIn('clients/'+name,handoff.hrefs)
if __name__=='__main__':unittest.main(verbosity=2)
