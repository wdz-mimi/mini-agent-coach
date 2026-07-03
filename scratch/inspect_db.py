import sqlite3
import re

db_path = "/Users/weidizheng/Library/Mobile Documents/com~apple~CloudDocs/Kaggle agent course/Simple Agent Project/conversations/e82acf0dae6eb84b871066672472200d.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("SELECT idx, step_payload FROM steps ORDER BY idx ASC;")
rows = cursor.fetchall()

print(f"Total steps: {len(rows)}")
for idx, payload in rows:
    if isinstance(payload, bytes):
        ascii_strings = re.findall(b'[\x20-\x7E\n\r\t]{5,}', payload)
        decoded_text = " ".join([s.decode('ascii', errors='ignore') for s in ascii_strings])
        decoded_text = re.sub(r'\s+', ' ', decoded_text).strip()
        
        # Look for source USER or MODEL, and print info
        is_user = "Hi! I want to build" in decoded_text or "It takes me hours" in decoded_text or "Yes, please generate" in decoded_text
        source = "USER" if is_user else "MODEL"
        print(f"Step {idx}: source={source}, text_len={len(decoded_text)}")
        print(f"  Snippet: {decoded_text[:200]}")
conn.close()
