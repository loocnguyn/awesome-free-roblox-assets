"""Check the README links. A 429 is retried, never counted as alive.

Creator Store items are checked in bulk through the Roblox thumbnails API, which says when an item is blocked or gone.
Run: python -I tools/check_links.py [store|forum|other]
"""
import concurrent.futures as cf, json, os, re, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def status(url):
    code = 0
    for wait in (0, 5, 15, 30):
        time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            code = e.code
            if code != 429:
                return code
        except Exception:
            code = 0
    return code

def store_states(ids):
    """Asset id to state for every Creator Store id that has a problem."""
    bad = {}
    for i in range(0, len(ids), 100):
        api = "https://thumbnails.roblox.com/v1/assets?size=150x150&format=Webp&assetIds=" + ",".join(ids[i:i + 100])
        with urllib.request.urlopen(api, timeout=20) as r:
            seen = {str(d["targetId"]): d["state"] for d in json.load(r)["data"]}
        bad |= {n: seen.get(n, "missing") for n in ids[i:i + 100] if seen.get(n) not in ("Completed", "Pending", "InReview")}
    return bad

if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    text = open(os.path.join(ROOT, "README.md"), encoding="utf8").read()
    urls = sorted(set(re.findall(r"^\| \[.+?\]\((https?://[^)\s]+)\)", text, re.M)))
    ids = [u.rsplit("/", 1)[1] for u in urls if "/store/asset/" in u]
    forum = [u for u in urls if "devforum.roblox.com/t/" in u]
    other = [u for u in urls if "/store/asset/" not in u and u not in forum]
    if only in ("", "store"):
        for n, state in store_states(ids).items():
            print(state, "https://create.roblox.com/store/asset/" + n, flush=True)
        print("store checked", len(ids), flush=True)
    # DevForum and itch.io limit fast clients, so they get small pools
    itch = [u for u in other if "itch.io" in u]
    rest = [u for u in other if u not in itch]
    with cf.ThreadPoolExecutor(3) as a, cf.ThreadPoolExecutor(4) as b, cf.ThreadPoolExecutor(10) as c:
        jobs = {}
        if only in ("", "forum"):
            jobs |= {a.submit(status, u): u for u in forum}
        if only in ("", "other"):
            jobs |= {b.submit(status, u): u for u in itch} | {c.submit(status, u): u for u in rest}
        for j in cf.as_completed(jobs):
            if j.result() != 200:
                print(j.result(), jobs[j], flush=True)
    print("pages checked", len(jobs), flush=True)
