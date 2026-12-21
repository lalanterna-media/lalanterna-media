"""Pubblica una storia IG (1080x1920 JPEG, URL pubblico). Uso: pubblica_storia.py URL_JPEG
Importabile: from pubblica_storia import storia; storia(url)"""
import json, sys, time, urllib.parse, urllib.request
IG = "17841410166724529"; V = "https://graph.facebook.com/v21.0"
def _call(method, path, **kw):
    data = urllib.parse.urlencode(kw).encode() if method == "POST" else None
    url = f"{V}/{path}" + ("" if method == "POST" else "?" + urllib.parse.urlencode(kw))
    try: return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=120))
    except urllib.error.HTTPError as e: return {"http_error": e.code, "body": e.read().decode()[:600]}
def storia(url):
    r = _call("POST", f"{IG}/media", media_type="STORIES", image_url=url)
    print("storia contenitore:", r)
    cid = r.get("id")
    if not cid: return r
    for _ in range(30):
        s = _call("GET", cid, fields="status_code").get("status_code")
        if s == "FINISHED": break
        if s in ("ERROR", "EXPIRED"): return {"errore": s}
        time.sleep(4)
    p = _call("POST", f"{IG}/media_publish", creation_id=cid)
    print("storia pubblicata:", p); return p
if __name__ == "__main__": storia(sys.argv[1])
