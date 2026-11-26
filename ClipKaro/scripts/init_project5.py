import json
import re
import sys
from pathlib import Path

# Add repo root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from clipper.common import slugify, save_json

for enc in ('utf-16', 'utf-8', 'utf-8-sig'):
    try:
        with open('meta_new.json', encoding=enc) as f:
            meta = json.load(f)
        break
    except Exception:
        continue

title = meta.get('title', 'video')
vid_id = meta.get('id', '0r7M6YgQNQ4')
channel = meta.get('channel') or meta.get('uploader') or 'CarryisLive'
channel_url = meta.get('channel_url') or f"https://www.youtube.com/@{meta.get('uploader_id', '')}"
duration = meta.get('duration', 1584)

slug = f"{slugify(title, 40)}-{vid_id}".strip('-')
pdir = Path('output') / slug
src = pdir / 'source'
tdir = pdir / 'transcript'
src.mkdir(parents=True, exist_ok=True)
tdir.mkdir(parents=True, exist_ok=True)

print(f"Project Slug: {slug}")
print(f"Title: {title}")
print(f"Duration: {duration}s ({duration/60:.1f} mins)")
print(f"Channel: {channel}")

project = {
    'title': title,
    'channel': channel,
    'channel_url': channel_url,
    'duration': duration,
    'kind': 'gameplay',
    'language': 'hinglish',
    'source': f"https://youtu.be/{vid_id}",
    'slug': slug
}
save_json(pdir / 'project.json', project)

# Brand setup
brand = {
    'accent': '#00D2FF',
    'text': '#FFFFFF',
    'outline': '#000000',
    'note': 'GTA 6 Vice City Neon Cyan',
    'source': 'vice-city'
}
save_json(pdir / 'brand.json', brand)

# Pick hi-orig
target_sub = src / 'subs.hi-orig.json3'
if not target_sub.exists():
    target_sub = src / 'subs.hi.json3'

print(f"Using subtitle: {target_sub}")

with open(target_sub, 'r', encoding='utf-8') as f:
    sub_data = json.load(f)

events = sub_data.get('events', [])
all_words = []
sentences = []

for ev in events:
    t_start = ev.get('tStartMs', 0) / 1000.0
    segs = ev.get('segs', [])
    line_words = []
    for s in segs:
        text = s.get('utf8', '').strip()
        if not text or text == '\n':
            continue
        w_offset = s.get('tOffsetMs', 0) / 1000.0
        w_start = t_start + w_offset
        line_words.append({
            'word': text,
            'start': round(w_start, 2),
            'end': round(w_start + 0.35, 2)
        })
    if line_words:
        sentence_text = " ".join([w['word'] for w in line_words])
        s_start = line_words[0]['start']
        s_end = line_words[-1]['end']
        sentences.append({
            'text': sentence_text,
            'start': s_start,
            'end': s_end
        })
        all_words.extend(line_words)

# Write words, sentences, transcript.txt
save_json(tdir / 'words.json', all_words)
save_json(tdir / 'sentences.json', sentences)

transcript_txt = "\n".join([f"[{int(s['start']//60):02d}:{int(s['start']%60):02d}] {s['text']}" for s in sentences])
with open(tdir / 'transcript.txt', 'w', encoding='utf-8') as f:
    f.write(transcript_txt)

print(f"Parsed {len(all_words)} words, {len(sentences)} sentences.")
print(f"Saved transcript to {tdir / 'transcript.txt'}")
