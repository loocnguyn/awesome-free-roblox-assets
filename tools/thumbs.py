"""Make a small WebP picture in site/thumbs for every asset that has one. Existing pictures are kept.

Creator Store pictures come from the Roblox thumbnails API. Other pages use images.json (url to picture, optional argument).
Run: python tools/thumbs.py [images.json]
"""
import concurrent.futures as cf, hashlib, io, json, os, re, sys, time, urllib.error, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "thumbs")
SILENT = {"Sound effects", "Music"}  # audio has no useful picture

def get(url):
    url = "https:" + url if url.startswith("//") else url
    for wait in (0, 3, 8):
        time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=12).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                return None
        except Exception:
            pass

def save(job):
    key, url = job
    data = get(url)
    try:
        img = Image.open(io.BytesIO(data))
        img.seek(0)
        img = img.convert("RGBA") if img.mode in ("P", "LA", "RGBA") else img.convert("RGB")
        img.thumbnail((320, 280), Image.LANCZOS)
        img.save(os.path.join(OUT, key + ".webp"), "WEBP", quality=66, method=5)
    except Exception as e:
        return key, str(e)[:60]

def main():
    os.makedirs(OUT, exist_ok=True)
    given = json.load(open(sys.argv[1], encoding="utf8")) if len(sys.argv) > 1 else {}
    blank = set(open(os.path.join(ROOT, "tools", "no-picture.txt")).read().split())  # only a blank or stock icon there
    ids, jobs = [], []
    category = ""
    for line in open(os.path.join(ROOT, "README.md"), encoding="utf8"):
        if line.startswith("## "):
            category = line[3:].strip()
        m = re.match(r"\| \[.+?\]\((https?:.+?)\) \| .+ \| .+ \|$", line.strip())
        if not m or category in SILENT:
            continue
        url = m[1]
        store = re.search(r"store/asset/(\d+)", url)
        key = "rbx-" + store[1] if store else hashlib.sha1(url.encode()).hexdigest()[:12]
        if key in blank or os.path.exists(os.path.join(OUT, key + ".webp")):
            continue
        if store:
            ids.append(store[1])
        elif given.get(url) and "opengraph.githubassets" not in given[url]:
            jobs.append((key, given[url]))
    for i in range(0, len(ids), 50):
        api = "https://thumbnails.roblox.com/v1/assets?size=420x420&format=Webp&returnPolicy=PlaceHolder&assetIds=" + ",".join(ids[i:i + 50])
        for d in json.loads(get(api) or b'{"data":[]}')["data"]:
            if d["state"] == "Completed":
                jobs.append((f"rbx-{d['targetId']}", d["imageUrl"]))
            else:
                print("no picture:", d["state"], d["targetId"])
    with cf.ThreadPoolExecutor(16) as ex:
        bad = [r for r in ex.map(save, jobs) if r]
    print(len(jobs) - len(bad), "made,", len(bad), "failed", bad[:12])

if __name__ == "__main__":
    main()
