import sys
import time
from pathlib import Path

sys.path.insert(0, 'd:/my-projects/PostKaro')
from postkaro import db, settings, worker

BATCH_ID = 5
ACCOUNT_ID = 'UCO-WdILP5X5nl7v_TD94U0Q'

POST_DETAILS = [
    (1, "2026-12-07T05:30:00Z", 
     "CarryMinati Caught In GTA 6 Undercover Trap! 🚨😱 #shorts",
     "CarryMinati's hilarious reaction as Lucia gets arrested in GTA 6 undercover mission! #gta6 #carryminati #gaming #shorts"),
    
    (2, "2026-12-07T09:30:00Z",
     "CarryMinati Becomes Lucia To Save Jason! 🔫💥 #shorts",
     "CarryMinati switches to Lucia in GTA 6 and protects Jason during an intense gunfight! #gta6 #carryminati #gaming #shorts"),
    
    (3, "2026-12-07T13:30:00Z",
     "GTA 6 House Fire Me Nikal Gaya Snake! 🐍🔥 #shorts",
     "CarryMinati encounters a snake inside a burning house in GTA 6! Pure chaos and funny reaction! #gta6 #carryminati #gaming #shorts"),
    
    (4, "2026-12-08T05:30:00Z",
     "CarryMinati Roasts Italian Guy Setup In GTA 6! 🇮🇹🤬 #shorts",
     "CarryMinati realizes the Italian boss set up a complete trap in GTA 6! Hilarious rant! #gta6 #carryminati #gaming #shorts"),
    
    (5, "2026-12-08T09:30:00Z",
     "Shotgun Ke Recoil Se Carry Ki Chair Hil Gayi! 💥🤣 #shorts",
     "GTA 6 shotgun recoil is so realistic that CarryMinati's gaming chair moves back! #gta6 #carryminati #gaming #shorts"),
    
    (6, "2026-12-08T13:30:00Z",
     "Police + Gangsters Dono Padh Gaye Peeche! 🚔🔫 #shorts",
     "Insane highway combat with cops and gangsters chasing Jason & Lucia in GTA 6! #gta6 #carryminati #gaming #shorts"),
    
    (7, "2026-12-09T05:30:00Z",
     "Bigg Boss Walo Pe CarryMinati Ka Epic GTA 6 Roast! 📺😂 #shorts",
     "CarryMinati roasts Bigg Boss contestants thinking they can play GTA 6 right after coming out! #gta6 #carryminati #gaming #shorts"),
    
    (8, "2026-12-09T09:30:00Z",
     "GTA 6 Me Chala Diya Desi Haryanvi Gaana! 🏎️🎶 #shorts",
     "CarryMinati plays exclusive desi Haryanvi music on custom car radio in GTA 6! #gta6 #carryminati #gaming #shorts"),
    
    (9, "2026-12-09T13:30:00Z",
     "Vice City Me Ho Gaya Roadside Kalesh! 🥊💵 #shorts",
     "CarryMinati spots roadside fight in GTA 6 and realizes where the $1.2B budget went! #gta6 #carryminati #gaming #shorts")
]

def configure_and_upload():
    # 1. Disable Facebook and Instagram posts
    db.run("UPDATE posts SET enabled = 0 WHERE clip_id IN (SELECT id FROM clips WHERE batch_id = ?) AND platform != 'youtube'", (BATCH_ID,))
    
    # 2. Configure YouTube posts
    for no, when_utc, yt_title, yt_body in POST_DETAILS:
        clip = db.one("SELECT id FROM clips WHERE batch_id = ? AND no = ?", (BATCH_ID, no))
        if not clip:
            print(f"Error: clip {no} not found for batch {BATCH_ID}")
            continue
        db.run("""
            UPDATE posts 
            SET enabled = 1, state = 'scheduled', account = ?, when_utc = ?, title = ?, body = ?, error = NULL, next_try = NULL
            WHERE clip_id = ? AND platform = 'youtube'
        """, (ACCOUNT_ID, when_utc, yt_title, yt_body, clip['id']))
        print(f"Configured Clip {no} -> {when_utc} | {yt_title[:40]}...")

    # 3. Upload all 9 clips sequentially
    s = settings.load()
    posts = db.rows("""
        SELECT p.id, c.no, c.title, p.state, p.when_utc, p.remote_id
        FROM posts p
        JOIN clips c ON p.clip_id = c.id
        WHERE c.batch_id = ? AND p.platform = 'youtube' AND p.enabled = 1
        ORDER BY c.no
    """, (BATCH_ID,))

    print(f"\nTotal YouTube posts to upload: {len(posts)}")
    for post_info in posts:
        pid = post_info['id']
        no = post_info['no']
        title = post_info['title']
        print(f"\n--- Uploading Clip #{no} (Post ID {pid}): {title} ---")
        
        db.run("UPDATE posts SET next_try = NULL, error = NULL WHERE id = ?", (pid,))
        p = db.post_full(pid)
        if p['state'] == 'waiting' and p.get('remote_id'):
            print(f"Clip #{no} already waiting/scheduled: https://youtube.com/shorts/{p['remote_id']}")
            continue

        now = db.now()
        # Upload
        if p['state'] in ('scheduled', 'draft'):
            print(f"Starting upload for Clip #{no}...")
            worker.step(pid, now, s)
            p = db.post_full(pid)
            print(f"After upload step: state={p['state']}, remote_id={p.get('remote_id')}, error={p.get('error')}")
            if p.get('error'):
                print(f"Upload error on Clip #{no}: {p['error']}")
                sys.exit(1)

        # Poll
        if p['state'] == 'processing':
            print(f"Polling status for Clip #{no} (remote_id: {p.get('remote_id')})...")
            for attempt in range(12):
                worker.step(pid, db.now(), s)
                p = db.post_full(pid)
                print(f"  Poll {attempt+1}: state={p['state']}, remote_id={p.get('remote_id')}")
                if p['state'] in ('waiting', 'live'):
                    break
                time.sleep(3)

        if p['state'] in ('waiting', 'live'):
            print(f"SUCCESS: Clip #{no} is scheduled on YouTube!")
            print(f"  Remote ID: {p.get('remote_id')}")
            print(f"  Scheduled UTC: {p.get('when_utc')}")
            print(f"  URL: https://youtube.com/shorts/{p.get('remote_id')}")
        else:
            print(f"Warning: Clip #{no} state is {p['state']}, error: {p.get('error')}")

def reset_batch():
    db.run("UPDATE posts SET state = 'scheduled', error = NULL, next_try = NULL WHERE clip_id IN (SELECT id FROM clips WHERE batch_id = ?) AND platform = 'youtube'", (BATCH_ID,))
    print(f"Batch {BATCH_ID} posts reset to scheduled.")

if __name__ == '__main__':
    configure_and_upload()
