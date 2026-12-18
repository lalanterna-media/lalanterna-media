"""Crea il contenitore Reel e, solo con --publish, lo pubblica. Uso: pubblica_reel.py caption.txt video_url cover_url [--publish]"""
import json, sys, time, urllib.parse, urllib.request
IG = "17841410166724529"; V = "https://graph.facebook.com/v21.0"
def call(method, path, **kw):
    data = urllib.parse.urlencode(kw).encode() if method == "POST" else None
    url = f"{V}/{path}" + ("" if method == "POST" else "?" + urllib.parse.urlencode(kw))
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=120))
    except urllib.error.HTTPError as e:
        return {"http_error": e.code, "body": e.read().decode()[:600]}
cap, video, cover = open(sys.argv[1]).read().strip(), sys.argv[2], sys.argv[3]
r = call("POST", f"{IG}/media", media_type="REELS", video_url=video, cover_url=cover, caption=cap, share_to_feed="true")
print("contenitore:", r)
cid = r.get("id")
if not cid: sys.exit(1)
for i in range(40):
    s = call("GET", cid, fields="status_code,status")
    print(i, s)
    if s.get("status_code") in ("FINISHED", "ERROR", "EXPIRED"): break
    time.sleep(8)
if "--publish" in sys.argv and s.get("status_code") == "FINISHED":
    print("pubblicato:", call("POST", f"{IG}/media_publish", creation_id=cid))
