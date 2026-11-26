import json
from pathlib import Path

pdir = Path('output/carryminati-plays-gta-6-3-0r7M6YgQNQ4')
tdir = pdir / 'transcript'

with open(tdir / 'words.json', 'r', encoding='utf-8') as f:
    words = json.load(f)

def snap_boundary(start_sec, end_sec):
    matching_words = [w for w in words if start_sec - 1.0 <= w['s'] <= end_sec + 1.0]
    if not matching_words:
        return start_sec, end_sec
    
    start_candidates = [w for w in words if abs(w['s'] - start_sec) <= 3.0]
    best_start = min(start_candidates, key=lambda w: abs(w['s'] - start_sec)) if start_candidates else matching_words[0]
    
    end_candidates = [w for w in words if abs(w['e'] - end_sec) <= 3.0]
    best_end = min(end_candidates, key=lambda w: abs(w['e'] - end_sec)) if end_candidates else matching_words[-1]
    
    return best_start['s'], best_end['e']

proposals = [
    {
        "id": 1,
        "raw_start": 116.0,
        "raw_end": 160.0,
        "title": "Lucia Ka Undercover Operation & Arrest!",
        "youtube_title": "CarryMinati Caught In GTA 6 Undercover Trap! 🚨😱 #shorts",
        "youtube_desc": "CarryMinati's hilarious reaction as Lucia gets arrested in GTA 6 undercover mission! #gta6 #carryminati #gaming #shorts",
        "insta": "CarryMinati caught in GTA 6 undercover trap! 🚨😱 #gta6 #carryminati #gaming",
        "fb": "CarryMinati caught in GTA 6 undercover trap! 🚨😱 #gta6 #carryminati #gaming"
    },
    {
        "id": 2,
        "raw_start": 272.0,
        "raw_end": 311.0,
        "title": "Lucia Switched & Protecting Jason Gunfight",
        "youtube_title": "CarryMinati Becomes Lucia To Save Jason! 🔫💥 #shorts",
        "youtube_desc": "CarryMinati switches to Lucia in GTA 6 and protects Jason during an intense gunfight! #gta6 #carryminati #gaming #shorts",
        "insta": "CarryMinati becomes Lucia to save Jason! 🔫💥 #gta6 #carryminati #gaming",
        "fb": "CarryMinati becomes Lucia to save Jason! 🔫💥 #gta6 #carryminati #gaming"
    },
    {
        "id": 3,
        "raw_start": 458.0,
        "raw_end": 504.0,
        "title": "House Fire & Wild Snake Brawl Reaction",
        "youtube_title": "GTA 6 House Fire Me Nikal Gaya Snake! 🐍🔥 #shorts",
        "youtube_desc": "CarryMinati encounters a snake inside a burning house in GTA 6! Pure chaos and funny reaction! #gta6 #carryminati #gaming #shorts",
        "insta": "GTA 6 burning house me nikal gaya snake! 🐍🔥 #gta6 #carryminati #gaming",
        "fb": "GTA 6 burning house me nikal gaya snake! 🐍🔥 #gta6 #carryminati #gaming"
    },
    {
        "id": 4,
        "raw_start": 624.0,
        "raw_end": 669.0,
        "title": "Italian Boss Luxury Setup Betrayal",
        "youtube_title": "CarryMinati Roasts Italian Guy Setup In GTA 6! 🇮🇹🤬 #shorts",
        "youtube_desc": "CarryMinati realizes the Italian boss set up a complete trap in GTA 6! Hilarious rant! #gta6 #carryminati #gaming #shorts",
        "insta": "CarryMinati roasts the Italian guy setup in GTA 6! 🇮🇹🤬 #gta6 #carryminati #gaming",
        "fb": "CarryMinati roasts the Italian guy setup in GTA 6! 🇮🇹🤬 #gta6 #carryminati #gaming"
    },
    {
        "id": 5,
        "raw_start": 745.0,
        "raw_end": 790.0,
        "title": "Shotgun Recoil Moves Carry's Chair Back",
        "youtube_title": "Shotgun Ke Recoil Se Carry Ki Chair Hil Gayi! 💥🤣 #shorts",
        "youtube_desc": "GTA 6 shotgun recoil is so realistic that CarryMinati's gaming chair moves back! #gta6 #carryminati #gaming #shorts",
        "insta": "Shotgun ke recoil se Carry ki chair hil gayi! 💥🤣 #gta6 #carryminati #gaming",
        "fb": "Shotgun ke recoil se Carry ki chair hil gayi! 💥🤣 #gta6 #carryminati #gaming"
    },
    {
        "id": 6,
        "raw_start": 890.0,
        "raw_end": 938.0,
        "title": "Police & Gangsters Epic Highway Shooting",
        "youtube_title": "Police + Gangsters Dono Padh Gaye Peeche! 🚔🔫 #shorts",
        "youtube_desc": "Insane highway combat with cops and gangsters chasing Jason & Lucia in GTA 6! #gta6 #carryminati #gaming #shorts",
        "insta": "Police aur gangsters dono padh gaye peeche! 🚔🔫 #gta6 #carryminati #gaming",
        "fb": "Police aur gangsters dono padh gaye peeche! 🚔🔫 #gta6 #carryminati #gaming"
    },
    {
        "id": 7,
        "raw_start": 1009.0,
        "raw_end": 1045.0,
        "title": "Big Boss Contestant GTA 6 Logic Roast",
        "youtube_title": "Bigg Boss Walo Pe CarryMinati Ka Epic GTA 6 Roast! 📺😂 #shorts",
        "youtube_desc": "CarryMinati roasts Bigg Boss contestants thinking they can play GTA 6 right after coming out! #gta6 #carryminati #gaming #shorts",
        "insta": "Bigg Boss walo pe CarryMinati ka epic GTA 6 roast! 📺😂 #gta6 #carryminati #gaming",
        "fb": "Bigg Boss walo pe CarryMinati ka epic GTA 6 roast! 📺😂 #gta6 #carryminati #gaming"
    },
    {
        "id": 8,
        "raw_start": 1066.0,
        "raw_end": 1111.0,
        "title": "Desi Haryanvi Radio In Vice City Car",
        "youtube_title": "GTA 6 Me Chala Diya Desi Haryanvi Gaana! 🏎️🎶 #shorts",
        "youtube_desc": "CarryMinati plays exclusive desi Haryanvi music on custom car radio in GTA 6! #gta6 #carryminati #gaming #shorts",
        "insta": "GTA 6 me chala diya desi Haryanvi gaana! 🏎️🎶 #gta6 #carryminati #gaming",
        "fb": "GTA 6 me chala diya desi Haryanvi gaana! 🏎️🎶 #gta6 #carryminati #gaming"
    },
    {
        "id": 9,
        "raw_start": 1428.0,
        "raw_end": 1474.0,
        "title": "Vice City Street Kalesh & 1.2 Billion Logic",
        "youtube_title": "Vice City Me Ho Gaya Roadside Kalesh! 🥊💵 #shorts",
        "youtube_desc": "CarryMinati spots roadside fight in GTA 6 and realizes where the $1.2B budget went! #gta6 #carryminati #gaming #shorts",
        "insta": "Vice City me ho gaya roadside kalesh! 🥊💵 #gta6 #carryminati #gaming",
        "fb": "Vice City me ho gaya roadside kalesh! 🥊💵 #gta6 #carryminati #gaming"
    }
]

clips_list = []
for p in proposals:
    s, e = snap_boundary(p['raw_start'], p['raw_end'])
    dur = round(e - s, 2)
    print(f"Clip {p['id']}: [{s:.2f}s - {e:.2f}s] ({dur}s) - {p['title']}")
    clips_list.append({
        "id": p['id'],
        "ranges": [[s, e]],
        "title": p['title'],
        "framing": "facecam",
        "text": {
            "youtube": {
                "title": p['youtube_title'],
                "description": p['youtube_desc']
            },
            "instagram": p['insta'],
            "facebook": p['fb']
        }
    })

clips_data = {
    "clips": clips_list
}

with open(pdir / 'clips.json', 'w', encoding='utf-8') as f:
    json.dump(clips_data, f, indent=2, ensure_ascii=False)

print("\nSaved clips.json with format {'clips': [...]}")
