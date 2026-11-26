import sys
import json

sys.path.insert(0, 'd:/my-projects/PostKaro')
from postkaro import db

posts = db.rows("""
    SELECT c.no, c.title AS clip_title, c.duration, c.file, p.id AS post_id, p.title, p.body, p.when_utc, p.state, p.remote_id
    FROM posts p
    JOIN clips c ON p.clip_id = c.id
    WHERE c.batch_id = 5 AND p.platform = 'youtube'
    ORDER BY c.no
""")

print(json.dumps(posts, indent=2))
