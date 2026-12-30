import os, sqlite3, urllib.parse
from email.parser import HeaderParser

BASE_DIR = "/config/data"
conn = sqlite3.connect(os.path.join(BASE_DIR, "msg-db.sqlite"))
cur = conn.cursor()
parser = HeaderParser()

cur.execute("""
    SELECT m.message_filename, GROUP_CONCAT(l.label, "|||")
    FROM messages m
    JOIN labels l ON m.message_num = l.message_num
    WHERE m.message_filename IS NOT NULL AND m.message_filename != ""
    GROUP BY m.message_num
""")

for filepath, labels_str in cur.fetchall():
    clean_path = filepath.lstrip("/").replace("\\", "/")
    full_path = os.path.join(BASE_DIR, clean_path)
    if not os.path.isfile(full_path):
        continue
        
    with open(full_path, "rb") as f:
        # Read first 16KB to parse Message-ID header quickly
        head = f.read(16384).decode("utf-8", errors="ignore")
    msg = parser.parsestr(head, headersonly=True)
    msgid = (msg.get("Message-ID") or "").strip()
    if msgid.startswith("<") and msgid.endswith(">"):
        msgid = msgid[1:-1].strip()
    if not msgid:
        continue

    raw_labels = labels_str.split("|||")
    tags = []
    
    if "UNREAD" in raw_labels:
        tags.append("+unread")
    else:
        tags.append("-unread")
        
    if "INBOX" in raw_labels:
        tags.append("+inbox")
    else:
        tags.append("-inbox")
        
    for lbl in raw_labels:
        if lbl in ("UNREAD", "INBOX"):
            continue
        safe_tag = lbl.lower().replace(" ", "_").replace("/", "_")
        tags.append("+" + urllib.parse.quote(safe_tag, safe="_-"))
        
    tag_line = " ".join(tags)
    print(f"{tag_line} -- id:{msgid}")
