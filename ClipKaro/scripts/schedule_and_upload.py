import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, 'd:/my-projects/PostKaro')
from postkaro import db, settings, worker
from postkaro.platforms import get as platform

BATCH_ID = 4
ACCOUNT_ID = 'UCO-WdILP5X5nl7v_TD94U0Q'

def upload_all():
    s = settings.load()
    posts = db.rows("""
        SELECT p.id, c.no, c.title, p.state, p.when_utc, p.remote_id
        FROM posts p
        JOIN clips c ON p.clip_id = c.id
        WHERE c.batch_id = ? AND p.platform = 'youtube' AND p.enabled = 1
        ORDER BY c.no
    """, (BATCH_ID,))

    print(f"Total YouTube posts to process: {len(posts)}")
    for post_info in posts:
        pid = post_info['id']
        no = post_info['no']
        title = post_info['title']
        print(f"\n--- Processing Clip #{no} (Post ID {pid}): {title} ---")
        
        # Reset any next_try or error from previous run
        db.run("UPDATE posts SET next_try = NULL, error = NULL WHERE id = ?", (pid,))

        # Check current state
        p = db.post_full(pid)
        if p['state'] == 'waiting' and p.get('remote_id'):
            print(f"Clip #{no} already waiting/scheduled: https://youtube.com/shorts/{p['remote_id']}")
            continue

        now = db.now()
        # Step 1: Upload (scheduled -> uploading -> processing)
        if p['state'] in ('scheduled', 'draft'):
            print(f"Starting upload for Clip #{no}...")
            worker.step(pid, now, s)
            p = db.post_full(pid)
            print(f"After step 1: state={p['state']}, remote_id={p.get('remote_id')}, error={p.get('error')}")
            if p.get('error'):
                print(f"Error on Clip #{no}: {p['error']}")
                sys.exit(1)

        # Step 2: Poll (processing -> waiting)
        if p['state'] == 'processing':
            print(f"Polling status for Clip #{no} (remote_id: {p.get('remote_id')})...")
            # Poll up to 10 times with small delay
            for attempt in range(10):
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

if __name__ == '__main__':
    upload_all()
