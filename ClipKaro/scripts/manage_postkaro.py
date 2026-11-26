import sys
from pathlib import Path

# Add PostKaro to sys.path
sys.path.insert(0, 'd:/my-projects/PostKaro')
from postkaro import db

print("=== Connected Accounts ===")
for acc in db.accounts():
    print(acc)

print("\n=== Batch 3 YouTube Posts ===")
rows = db.rows("""
    SELECT p.id, c.no, p.platform, p.enabled, p.state, p.when_utc, p.remote_id, p.title
    FROM posts p
    JOIN clips c ON p.clip_id = c.id
    WHERE c.batch_id = 3 AND p.platform = 'youtube'
    ORDER BY c.no
""")
for r in rows:
    print(r)

print("\n=== Batch 4 (Current) Clips & Posts ===")
batch4_posts = db.rows("""
    SELECT p.id, c.no, p.platform, p.enabled, p.state, p.when_utc, p.remote_id, p.title
    FROM posts p
    JOIN clips c ON p.clip_id = c.id
    WHERE c.batch_id = 4
    ORDER BY c.no, p.platform
""")
for r in batch4_posts:
    print(r)
