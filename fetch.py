import os, json
from datetime import datetime, timedelta, timezone
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.types import Channel

api_id = int(os.environ["API_ID"])
api_hash = os.environ["API_HASH"]
session = os.environ["SESSION"]
keywords = ["tournament", "tornament", "compounding", "compound", "টুর্নামেন্ট", "কম্পাউন্ডিং"]

path = "data/posts.json"
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception:
    data = {}

cutoff = datetime.now(timezone.utc) - timedelta(days=30)

with TelegramClient(StringSession(session), api_id, api_hash) as client:
    for d in client.iter_dialogs():
        e = d.entity
        if not isinstance(e, Channel) or e.megagroup:
            continue
        ch = data.setdefault(str(e.id), {"title": e.title, "posts": []})
        seen = {p["id"] for p in ch["posts"]}
        for m in client.iter_messages(e, limit=100):
            if m.date < cutoff:
                break
            t = m.raw_text or ""
            if m.id not in seen and any(k in t.lower() for k in keywords):
                ch["posts"].append({"id": m.id, "date": m.date.isoformat(), "text": t})
        ch["posts"] = [p for p in ch["posts"] if p["date"] >= cutoff.isoformat()]
        ch["posts"].sort(key=lambda p: p["date"], reverse=True)

os.makedirs("data", exist_ok=True)
json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
