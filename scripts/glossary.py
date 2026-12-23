"""Build the shared-index compatible glossary from reviewed lesson anchors."""
import html, hashlib, json, re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
docs = root / 'docs'
talk = docs / 'talk-lessons'
source = root / 'story/glossary.json'
terms = json.loads(source.read_text())
course = json.loads((root / 'story/course.json').read_text())
units = {entry['id']: (i, json.loads((talk / (entry['id']+'.json')).read_text())) for i, entry in enumerate(course['lessons'], 1)}
esc = html.escape
page = (talk/'index.html').read_text()
anchors = {}
for unit, (number, manifest) in units.items():
    # The shared template prints transcript rows without IDs. Preserve its layout
    # and attach source anchors to the corresponding dialogue, in source order.
    start = page.index(f'<article id="chapter-{number:02d}">')
    end = page.index('</article>', start)
    card = page[start:end]
    transcript = card.index('<details><summary>会話を読む</summary>')
    before, after = card[:transcript], card[transcript:]

    for section in manifest['sections']:
        for step in section['steps']:
            actor = 'プラ' if step['actor']=='pura' else 'モコ'
            # Template escapes double quotes but not apostrophes.
            old = f'<li><strong>{actor}</strong>　{html.escape(step["text"], quote=False).replace(chr(34),"&quot;")}</li>'
            anchor = f'{unit}--{step["id"]}'
            assert old in after, (unit, step['id'])
            assert anchor not in anchors, anchor
            after = after.replace(old, old.replace('<li>',f'<li id="{anchor}">',1),1)
            anchors[anchor] = (number, manifest['title'])
    page = page[:start] + before + after + page[end:]
(talk/'index.html').write_text(page)

articles=[]
seen=set()
for term in terms:
    ident, name, kana, definition, refs = term
    assert re.fullmatch(r'[a-z0-9-]+',ident) and ident not in seen and refs
    seen.add(ident)
    assert len(set(refs))==len(refs)
    links=[]
    for anchor in refs:
        number,title=anchors[anchor]
        links.append(f'第{number}単元「{esc(title)}」：<a href="talk-lessons/index.html#{anchor}">会話で読む</a>')
    articles.append(f'<article id="term-{ident}"><h3>{esc(name)} <small>（{esc(kana)}）</small></h3><p>{esc(definition)}</p><ul>' + ''.join(f'<li>{link}</li>' for link in links)+'</ul></article>')
glossary=(docs/'glossary.html').read_text()
# Keep the common header, navigation and stylesheet.
glossary=re.sub(r'<dl>.*?</dl>',f'<p>{len(terms)}語を収録しています。</p><p><a href="https://kubohiroya.github.io/turbowarp-plus-packages/glossary.html">全講座の統合用語索引</a></p>' + ''.join(articles),glossary,count=1,flags=re.S)
# Preserve existing term-NN deep links as aliases to the corresponding entries.
for index, entry in enumerate(course['lessons'],1):
    term=next(t for t in terms if t[1]==units[entry['id']][1]['term'])
    glossary=glossary.replace(f'<article id="term-{term[0]}">',f'<span id="term-{index:02d}"></span><article id="term-{term[0]}">',1)
(docs/'glossary.html').write_text(glossary)
manifest=talk/'build-manifest.json'
data=json.loads(manifest.read_text())
def digest(path): return hashlib.sha256((root/path).read_bytes()).hexdigest()
for path in ['story/glossary.json','story/component-lab.html','story/english.html','scripts/practice.py','scripts/glossary.py','scripts/build.py']:
    data['sources'][path]=digest(path)
for path in ['docs/glossary.html','docs/talk-lessons/index.html','docs/component-lab.html','docs/english.html']:
    data['files'][path]=digest(path)
manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
