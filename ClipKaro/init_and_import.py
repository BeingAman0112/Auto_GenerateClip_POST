import json
import re
from pathlib import Path
from clipper.common import slugify, save_json
from clipper.fetch import page_facts, video_extras, write_transcript

try:
    with open('meta.json', encoding='utf-8') as f:
        meta = json.load(f)
except Exception:
    with open('meta.json', encoding='utf-16') as f:
        meta = json.load(f)

title = meta.get('title') or 'video'
slug = f"{slugify(title, 40)}-{meta.get('id', '')}".strip('-')
pdir = Path('output') / slug
src = pdir / 'source'
tdir = pdir / 'transcript'
src.mkdir(parents=True, exist_ok=True)
tdir.mkdir(parents=True, exist_ok=True)

url = "https://youtu.be/_nSjfe3k6Ss"
duration = meta.get('duration') or 2280

project = {
    'source': url,
    'kind': 'youtube',
    'id': meta.get('id'),
    'title': title,
    'channel': meta.get('channel') or meta.get('uploader'),
    'channel_url': meta.get('channel_url'),
    'duration': duration,
    'slug': pdir.name,
    'audio': 'audio.m4a',
    'width': meta.get('width'),
    'height': meta.get('height'),
    'language': 'hinglish',
    'asr_model': 'large-v3-turbo',
    'device': 'cpu',
    **page_facts(meta)
}
project.update(video_extras(meta))
save_json(pdir / 'project.json', project)
print(f"Project initialized: {pdir}")

# Now parse user transcript
with open("user_transcript_raw.txt", "r", encoding="utf-8") as f:
    raw = f.read()

pattern = re.compile(
    r"^(\d{1,2}:\d{2}(?::\d{2})?)"
    r"(?:\d+\s*(?:hours?|minutes?|seconds?)(?:,\s*\d+\s*(?:hours?|minutes?|seconds?))*)?"
    r"\s*(.*)$",
    re.MULTILINE
)

def parse_time(ts_str):
    parts = list(map(int, ts_str.split(":")))
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    elif len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    return 0

first_match = re.search(r"(\d{1,2}:\d{2}(?::\d{2})?)", raw)
cues = []
if first_match:
    pre = raw[:first_match.start()].strip()
    pre_lines = [ln.strip() for ln in pre.splitlines() if ln.strip() and not ln.startswith("<") and "clip this" not in ln and "transcript" not in ln.lower()]
    if pre_lines:
        cues.append({"s": 0.0, "text": " ".join(pre_lines)})

for ts, txt in pattern.findall(raw):
    sec = float(parse_time(ts))
    txt = txt.strip()
    if txt:
        cues.append({"s": sec, "text": txt})

print(f"Total raw cues: {len(cues)}")

# Assign end times
for i in range(len(cues)):
    s = cues[i]["s"]
    words_count = len(cues[i]["text"].split())
    next_s = None
    for j in range(i + 1, len(cues)):
        if cues[j]["s"] > s:
            next_s = cues[j]["s"]
            break
    if next_s is not None:
        cues[i]["e"] = min(next_s, round(s + max(1.5, words_count * 0.42), 2))
    else:
        cues[i]["e"] = min(float(duration), round(s + max(2.0, words_count * 0.42), 2))

# Break cues into individual words
all_words = []
for c in cues:
    words = c["text"].split()
    if not words:
        continue
    w_dur = (c["e"] - c["s"]) / len(words)
    for k, w in enumerate(words):
        ws = round(c["s"] + k * w_dur, 2)
        we = round(c["s"] + (k + 1) * w_dur, 2)
        all_words.append({
            "s": ws,
            "e": we,
            "w": w,
            "p": 1.0
        })

print(f"Total words: {len(all_words)}")
txt_file, num_sentences = write_transcript(pdir, all_words, project)
print(f"Wrote transcript to {txt_file} with {num_sentences} sentences.")
