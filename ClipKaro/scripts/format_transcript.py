import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from clipper.common import load_json, save_json
from clipper.fetch import write_transcript

pdir = Path('output/carryminati-plays-gta-6-3-0r7M6YgQNQ4')
src = pdir / 'source'
tdir = pdir / 'transcript'

# Load downloaded subs.hi-orig.json3
target_sub = src / 'subs.hi-orig.json3'
if not target_sub.exists():
    target_sub = src / 'subs.hi.json3'

with open(target_sub, 'r', encoding='utf-8') as f:
    sub_data = json.load(f)

events = sub_data.get('events', [])
words = []

for ev in events:
    t_start = ev.get('tStartMs', 0) / 1000.0
    segs = ev.get('segs', [])
    for s in segs:
        text = s.get('utf8', '').strip()
        if not text or text == '\n':
            continue
        w_offset = s.get('tOffsetMs', 0) / 1000.0
        w_start = round(t_start + w_offset, 2)
        w_dur = 0.35
        words.append({
            'w': text,
            's': w_start,
            'e': round(w_start + w_dur, 2)
        })

project = load_json(pdir / 'project.json')
rendered, num_lines = write_transcript(pdir, words, project)
print(f"Generated compliant transcript with {len(words)} words and {num_lines} sentences.")
