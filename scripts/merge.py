import json, urllib.request, hashlib, os, sys

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def fetch(urls, timeout=30):
    last = None
    for u in urls:
        try:
            req = urllib.request.Request(u, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.status == 200:
                    return r.read()
        except Exception as e:
            last = e
    raise last or RuntimeError("all mirrors failed")

def dedupe(seq):
    seen, out = set(), []
    for x in seq:
        k = json.dumps(x, ensure_ascii=False, sort_keys=True) if not isinstance(x, str) else x
        if k in seen:
            continue
        seen.add(k)
        out.append(x)
    return out

XING = [
    "https://raw.githubusercontent.com/xingheyewang/tvbox-config/main/output/single.json",
    "https://gh-proxy.com/https://raw.githubusercontent.com/xingheyewang/tvbox-config/main/output/single.json",
    "https://cdn.jsdelivr.net/gh/xingheyewang/tvbox-config@main/output/single.json",
]
JRM = [
    "https://raw.githubusercontent.com/JRMargin/tvbox-config/main/config-cdn.json",
    "https://gh-proxy.com/https://raw.githubusercontent.com/JRMargin/tvbox-config/main/config-cdn.json",
    "https://cdn.jsdelivr.net/gh/JRMargin/tvbox-config@main/config-cdn.json",
]
SUKI = [
    "https://raw.githubusercontent.com/suki827/tvbox-config/main/vod_merged.json",
    "https://gh-proxy.com/https://raw.githubusercontent.com/suki827/tvbox-config/main/vod_merged.json",
]

def load(urls):
    raw = fetch(urls).decode("utf-8", "replace")
    return json.loads(raw), raw

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)

base, _ = load(XING)
jrm, _ = load(JRM)
try:
    suki, _ = load(SUKI)
except Exception as e:
    print("suki skipped:", e)
    suki = {}

ads = dedupe(list(base.get("ads") or []) + list(jrm.get("ads") or []) + list(suki.get("ads") or []))
rules = dedupe(list(jrm.get("rules") or []) + list(suki.get("rules") or []) + list(base.get("rules") or []))
lives = dedupe(list(base.get("lives") or []) + list(jrm.get("lives") or []))
flags = dedupe(list(base.get("flags") or []) + list(jrm.get("flags") or []))

out = dict(base)
out["ads"] = ads
out["rules"] = rules
out["lives"] = lives
if flags:
    out["flags"] = flags

# spider jar 镜像：TV 端 TLS 栈不支持 raw.githubusercontent.com 的 HTTPS，
# 且 11405.kstore.space 的 HTTPS 也拉不动，故指向局域网 HTTP 镜像
SPIDER_PATHS = ["http://192.168.1.200:8899/spider.jar"]
if SPIDER_PATHS:
    out["spider"] = SPIDER_PATHS[0]

dest = os.path.join(root, "merged.json")
data = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
with open(dest, "w", encoding="utf-8") as f:
    f.write(data)
data_b = open(dest, "rb").read()
print("sites=%d ads=%d rules=%d lives=%d flags=%d parses=%d" % (
    len(out.get("sites") or []), len(ads), len(rules), len(lives), len(flags), len(out.get("parses") or [])))
print("bytes=%d md5=%s" % (len(data_b), hashlib.md5(data_b).hexdigest()))
print("spider=", out.get("spider"))
