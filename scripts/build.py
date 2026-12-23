"""Generate the practice-only projects and handoff examples."""
from pathlib import Path
from shutil import copyfile
import json
from practice import build,clients
root=Path(__file__).resolve().parents[1]
(root/'docs/talk-lessons').mkdir(parents=True,exist_ok=True)
(root/'docs/clients').mkdir(parents=True,exist_ok=True)
for extra in ('component-lab.html','english.html'):
    copyfile(root/'story'/extra,root/'docs'/extra)
course=json.loads((root/'story/course.json').read_text())
for lesson in course['lessons']:
    build(lesson['id']).write(root/'docs/talk-lessons'/f"{lesson['id']}.sb3")
clients(root/'docs/clients')
