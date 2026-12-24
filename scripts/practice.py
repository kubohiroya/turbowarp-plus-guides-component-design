"""Native Scratch 3 fixtures. No extension, network, or hidden runtime is needed.

Custom blocks have no reporter return in native Scratch. The component returns
via the sprite-local 結果 and 状態 variables, which each caller reads immediately.
All numeric inputs in the final contract are numbers (integer 0..100).
"""
from hashlib import md5
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
from pathlib import Path

class E:
    def __init__(self, op, inputs=None, fields=None, mutation=None):
        self.op,self.inputs,self.fields,self.mutation=op,inputs or {},fields or {},mutation
class V:
    def __init__(self,name): self.name=name
def v(name):return V(name)
def e(op,**kw):return E(op,kw)
def b(op,a,c):return e('operator_'+op,NUM1=a,NUM2=c)
def add(a,c):return b('add',a,c)
def mul(a,c):return b('multiply',a,c)
def mod(a,c):return b('mod',a,c)
def cp(op,a,c):return e('operator_'+op,OPERAND1=a,OPERAND2=c)
def eq(a,c):return cp('equals',a,c)
def gt(a,c):return cp('gt',a,c)
def lt(a,c):return cp('lt',a,c)
def either(a,c):return e('operator_or',OPERAND1=a,OPERAND2=c)
def neg(a):return e('operator_not',OPERAND=a)
def setv(name,val):return E('data_setvariableto',{'VALUE':val},{'VARIABLE':[name,'v_'+name]})
def inc(name,by=1):return setv(name,add(v(name),by))
def iff(cond,*body):return e('control_if',CONDITION=cond,SUBSTACK=list(body))
def choose(cond,yes,no):return e('control_if_else',CONDITION=cond,SUBSTACK=yes,SUBSTACK2=no)
def arg(name):return E('argument_reporter_string_number',fields={'VALUE':[name,None]})
def join(a,c):return e('operator_join',STRING1=a,STRING2=c)
def call(name,*values):
    return E('procedures_call',{f'p{i}':x for i,x in enumerate(values)},mutation=mutation(name,len(values)))
def mutation(name,num,names=None):
    m=dict(tagName='mutation',children=[],proccode=name+' %s'*num,argumentids=json.dumps([f'p{i}' for i in range(num)]),warp='true')
    if names is not None:m.update(argumentnames=json.dumps(names,ensure_ascii=False),argumentdefaults=json.dumps(['']*num))
    return m
ARGS=['個数','単価','上限']
SCORE='得点を計算する'
def bounded_body(checked=False, alternate=False):
    """One responsibility; same contract, two equivalent implementations."""
    if alternate:
        calc=[setv('結果',arg('上限')),iff(lt(mul(arg('個数'),arg('単価')),arg('上限')),setv('結果',mul(arg('個数'),arg('単価'))))]
    else:
        calc=[setv('結果',mul(arg('個数'),arg('単価'))),iff(gt(v('結果'),arg('上限')),setv('結果',arg('上限')))]
    if not checked:return [*calc,setv('状態','OK')]
    invalid=lambda a:either(either(lt(arg(a),0),gt(arg(a),100)),neg(eq(mod(arg(a),1),0)))
    bad=either(invalid('個数'),either(invalid('単価'),invalid('上限')))
    return [setv('結果',0),setv('状態','NG'),iff(neg(bad),*calc,setv('状態','OK'))]

def score_def(p,name=SCORE,checked=False,alternate=False):
    p.proc(name,ARGS,bounded_body(checked,alternate))
def score(*values):return call(SCORE,*values)
def test_case(values,expected,expected_status='OK'):
    return [score(*values),choose(either(neg(eq(v('結果'),expected)),neg(eq(v('状態'),expected_status))),[inc('失敗')],[inc('成功')])]

BLANK=b'<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"/>'
def card_svg(title,lines):
    import html
    rows=''.join(f'<text x="24" y="{98+i*30}" font-size="17" fill="#24334c">{html.escape(s)}</text>' for i,s in enumerate(lines))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360"><rect width="480" height="360" fill="#eef5ff"/><rect x="12" y="10" width="456" height="340" rx="14" fill="white" stroke="#7d99bb"/><text x="24" y="48" font-family="sans-serif" font-size="24" font-weight="bold" fill="#1b4f88">{html.escape(title)}</text><g font-family="sans-serif">{rows}</g></svg>'.encode()
def costume(svg,name):
    key=md5(svg).hexdigest()
    # Stage backdrop 480×360; blank costume 2×2.
    return dict(assetId=key,name=name,bitmapResolution=1,md5ext=key+'.svg',dataFormat='svg',
                rotationCenterX=240 if svg!=BLANK else 1,rotationCenterY=180 if svg!=BLANK else 1)
def archive(path,files):
    path.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(path,'w') as z:
        for name,data in files.items():z.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
def objbytes(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()
def target_common(c):
    return dict(variables={},lists={},broadcasts={},blocks={},comments={},currentCostume=0,sounds=[],volume=100,costumes=[c])
class Project:
    def __init__(self,ident,visible=(),name='実習',title=None,lines=()):
        self.ident,self.visible,self.name=ident,visible,name
        self.blocks={};self.variables={};self.title=title;self.lines=lines
    def emit(self,x,parent=None):
        k='b'+str(len(self.blocks)+1)
        out=self.blocks[k]=dict(opcode=x.op,next=None,parent=parent,inputs={},fields=x.fields,shadow=False,topLevel=parent is None)
        if x.mutation:out['mutation']=x.mutation
        if 'VARIABLE' in x.fields:
            nm,vid=x.fields['VARIABLE'];self.variables.setdefault(vid,[nm,0])
        for nm,val in x.inputs.items():
            if isinstance(val,list):
                h=self.chain(val,k);out['inputs'][nm]=[2,h]
            elif isinstance(val,E):
                child=self.emit(val,k)
                boolean=nm=='CONDITION' or x.op in ('operator_or','operator_and','operator_not')
                out['inputs'][nm]=[2,child] if boolean else [3,child,[10,'']]
            elif isinstance(val,V):
                vid='v_'+val.name;self.variables.setdefault(vid,[val.name,0]);out['inputs'][nm]=[3,[12,val.name,vid],[10,'']]
            else:out['inputs'][nm]=[1,[4 if isinstance(val,(int,float)) else 10,str(val)]]
        return k
    def chain(self,seq,parent=None):
        first=None;prev=parent
        for x in seq:
            k=self.emit(x,prev)
            if first is None:first=k
            else:self.blocks[prev]['next']=k
            prev=k
        return first
    def hat(self,body,op='event_whenflagclicked',fields=None,x=36,y=36):
        k=self.chain([E(op,fields=fields),*body]);self.blocks[k].update(x=x,y=y)
        return self
    def proc(self,name,names,body):
        # Definitions are created before callers; stable component block ids
        # permit a bytewise comparison of the procedure closure across projects.
        d=self.emit(e('procedures_definition'));self.blocks[d].update(x=860,y=-424+460*sum(b['opcode']=='procedures_definition' for b in self.blocks.values()))
        proto=self.emit(E('procedures_prototype',mutation=mutation(name,len(names),names)),d)
        self.blocks[proto]['shadow']=True
        for i,nm in enumerate(names):
            r=self.emit(arg(nm),proto);self.blocks[r]['shadow']=True
            self.blocks[proto]['inputs'][f'p{i}']=[1,r]
        self.blocks[d]['inputs']['custom_block']=[1,proto];self.blocks[d]['next']=self.chain(body,d)
    def sprite(self):
        return dict(target_common(costume(BLANK,'部品')),isStage=False,name=self.name,variables=self.variables,blocks=self.blocks,
            layerOrder=1,visible=False,x=0,y=0,size=100,direction=90,draggable=False,rotationStyle="don't rotate")
    def write(self,path):
        bg=card_svg(self.title,self.lines) if self.title else BLANK
        stage=dict(target_common(costume(bg,'背景')),isStage=True,name='Stage',layerOrder=0,tempo=60,videoTransparency=50,videoState='on',textToSpeechLanguage=None)
        monitors=[]
        for i,name in enumerate(self.visible):
            ident='v_'+name
            assert ident in self.variables,name
            # On standalone client backdrops, keep the instruction area above.
            y=(185 if self.title else 8)+(i//2)*39;x=12+(i%2)*230
            monitors.append(dict(id=ident,mode='default',opcode='data_variable',params={'VARIABLE':name},spriteName=self.name,
                value=0,width=0,height=0,x=x,y=y,visible=True,sliderMin=0,sliderMax=100,isDiscrete=True))
        obj=dict(targets=[stage,self.sprite()],monitors=monitors,extensions=[],meta=dict(semver='3.0.0',vm='0.2.0',agent='Pura and Moko component design'))
        archive(path,{'project.json':objbytes(obj),costume(BLANK,'部品')['md5ext']:BLANK,costume(bg,'背景')['md5ext']:bg})
    def export(self,path):
        archive(path,{'sprite.json':objbytes(self.sprite()),costume(BLANK,'部品')['md5ext']:BLANK})

def build(ident):
    if ident=='simplicity':
        p=Project(ident,('個数','簡単','複雑'))
        return p.hat([setv('個数',3),setv('簡単',mul(v('個数'),2)),
            choose(gt(v('個数'),5),[setv('複雑',mul(v('個数'),2))],
                [choose(eq(v('個数'),0),[setv('複雑',0)],[setv('複雑',mul(v('個数'),2))])])])
    if ident=='responsibility':
        p=Project(ident,('個数','得点','表示'))
        p.proc('計算する',['個数'],[setv('得点',mul(arg('個数'),2))])
        p.proc('表示する',['接頭語','点'],[setv('表示',join(arg('接頭語'),arg('点')))])
        return p.hat([setv('個数',3),call('計算する',v('個数')),call('表示する','得点: ',v('得点'))])
    if ident=='contract':
        p=Project(ident,('個数','単価','上限','結果','状態'));score_def(p)
        return p.hat([setv('個数',4),setv('単価',3),setv('上限',10),score(v('個数'),v('単価'),v('上限'))])
    if ident=='local-state':
        p=Project(ident,('A結果','B結果','結果','状態'));score_def(p)
        return p.hat([score(3,2,10),setv('A結果',v('結果')),score(2,4,10),setv('B結果',v('結果'))])
    if ident=='small-test':
        p=Project(ident,('成功','失敗','結果','状態'));score_def(p)
        return p.hat([setv('成功',0),setv('失敗',0),*test_case((3,2,10),6),*test_case((0,2,10),0),*test_case((6,2,10),10)])
    if ident=='parameter':
        p=Project(ident,('星固定','問固定','星部品','問部品'))
        score_def(p);p.proc('固定得点',['個数'],[setv('固定結果',mul(arg('個数'),2))])
        return p.hat([call('固定得点',3),setv('星固定',v('固定結果')),call('固定得点',2),setv('問固定',v('固定結果')),
            score(3,2,10),setv('星部品',v('結果')),score(2,3,10),setv('問部品',v('結果'))])
    if ident=='different-jobs':
        p=Project(ident,('星別','問別','星共通','問共通','問倍率'))
        p.proc('星ボーナス',['個数'],[setv('星別',mul(arg('個数'),2))])
        p.proc('クイズボーナス',['個数','倍率'],[setv('問別',mul(arg('個数'),arg('倍率')))])
        p.proc('共通ボーナス',['個数','倍率'],[setv('共通結果',mul(arg('個数'),arg('倍率')))])
        return p.hat([setv('問倍率',2),call('星ボーナス',3),call('クイズボーナス',3,v('問倍率')),
            call('共通ボーナス',3,v('問倍率')),setv('星共通',v('共通結果')),
            call('共通ボーナス',3,v('問倍率')),setv('問共通',v('共通結果'))])
    if ident=='needed-only':
        p=Project(ident,('方式','必要な結果','多機能結果'));score_def(p)
        p.proc('多機能得点',['個数','単価','上限','方式'],[
            score(arg('個数'),arg('単価'),arg('上限')),setv('多機能結果',v('結果')),
            iff(eq(arg('方式'),1),inc('多機能結果',5))])
        return p.hat([setv('方式',0),score(4,3,10),setv('必要な結果',v('結果')),call('多機能得点',4,3,10,v('方式'))])
    if ident=='dependency':
        p=Project(ident,('隠れ単価','暗黙前','暗黙後','明示前','明示後'))
        score_def(p);p.proc('暗黙得点',['個数'],[setv('暗黙結果',mul(arg('個数'),v('隠れ単価')))])
        return p.hat([setv('隠れ単価',2),call('暗黙得点',3),setv('暗黙前',v('暗黙結果')),score(3,2,10),setv('明示前',v('結果')),
            setv('隠れ単価',5),call('暗黙得点',3),setv('暗黙後',v('暗黙結果')),score(3,2,10),setv('明示後',v('結果'))])
    if ident=='replaceable':
        p=Project(ident,('個数','A結果','B結果','一致'));score_def(p);score_def(p,'代替部品',alternate=True)
        return p.hat([setv('個数',4),score(v('個数'),3,10),setv('A結果',v('結果')),call('代替部品',v('個数'),3,10),
            setv('B結果',v('結果')),choose(eq(v('A結果'),v('B結果')),[setv('一致','OK')],[setv('一致','NG')])])
    if ident=='invalid-input':
        p=Project(ident,('個数','単価','上限','結果','状態'));score_def(p,checked=True)
        return p.hat([setv('個数',-1),setv('単価',3),setv('上限',10),score(v('個数'),v('単価'),v('上限'))])
    if ident=='two-clients':
        p=Project(ident,('星結果','問結果','成功','失敗'));score_def(p,checked=True)
        return p.hat([setv('成功',0),setv('失敗',0),score(4,3,10),setv('星結果',v('結果')),score(2,3,10),setv('問結果',v('結果')),
            *test_case((4,3,10),10),*test_case((2,3,10),6),*test_case((0,3,10),0),*test_case((-1,3,10),0,'NG')])
    if ident=='instructions':
        p=Project(ident,('個数','単価','上限','応答','結果'));score_def(p,checked=True)
        return p.hat([setv('個数',5),setv('単価',2),setv('上限',8),score(v('個数'),v('単価'),v('上限')),
            choose(eq(v('状態'),'OK'),[setv('応答',join('得点: ',v('結果')))],[setv('応答','入力を確認')])])
    if ident=='transfer':
        p=Project(ident,('個数','結果','状態'));score_def(p,checked=True)
        return p.hat([setv('個数',2),score(v('個数'),3,10)])
    if ident=='capstone':
        p=Project(ident,('星個数','問正解','星結果','問結果','成功','失敗'));score_def(p,checked=True)
        return p.hat([setv('星個数',4),setv('問正解',2),score(v('星個数'),3,10),setv('星結果',v('結果')),
            score(v('問正解'),3,10),setv('問結果',v('結果')),setv('成功',0),setv('失敗',0),
            *test_case((4,3,10),10),*test_case((2,3,10),6),*test_case((0,0,0),0),*test_case((2.5,3,10),0,'NG')])
    raise ValueError(ident)

def clients(folder):
    # The distribution artifact contains the definition, local variables and
    # blank costume only. No event hats or global dependencies.
    clean=Project('component',name='得点部品');score_def(clean,checked=True);clean.export(folder/'score-component.sprite3')
    star=Project('star',('星個数','結果','状態'),name='得点部品',title='星あつめ',lines=('緑の旗：0個からスタート','Space：星を1個集める（最大10個）','1個3点／10点まで。得点部品を呼び出す。'))
    score_def(star,checked=True)
    star.hat([setv('星個数',0),score(v('星個数'),3,10)])
    star.hat([iff(lt(v('星個数'),10),inc('星個数'),score(v('星個数'),3,10))],op='event_whenkeypressed',fields={'KEY_OPTION':['space',None]},y=225)
    star.write(folder/'star-client.sb3')
    quiz=Project('quiz',('正解数','問題','結果','状態'),name='得点部品',title='二問クイズ',lines=('緑の旗：最初から／A・Bキーで回答','問題1：2+1 は A=3、B=4','問題2：2×2 は A=3、B=4'))
    score_def(quiz,checked=True)
    quiz.hat([setv('正解数',0),setv('問題',1),score(v('正解数'),3,10)])
    def answer(key):
        return [iff(lt(v('問題'),3),iff(eq(v('問題'),1 if key=='a' else 2),inc('正解数')),inc('問題'),score(v('正解数'),3,10))]
    for i,key in enumerate(['a','b']):quiz.hat(answer(key),'event_whenkeypressed',{'KEY_OPTION':[key,None]},y=230+i*230)
    quiz.write(folder/'quiz-client.sb3')
    # A third client-shaped starting world has no component at all. Learners
    # import the distributed sprite3 and add a caller to it.
    start=Project('blank-client',name='自分の作品',title='得点部品を組み込もう',lines=('得点部品のスプライトをアップロード。','得点部品のコードで緑の旗の呼び出しを作る。','結果と状態の変数モニターを表示する。'))
    start.hat([setv('説明','得点部品を読み込もう')]);start.write(folder/'blank-client.sb3')
