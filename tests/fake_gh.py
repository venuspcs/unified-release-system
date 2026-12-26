#!/usr/bin/env python3
"""Fake gh for tests: stores releases in $FAKE_GH_DIR. Never touches the network."""
import hashlib, json, os, shutil, sys
D = os.environ["FAKE_GH_DIR"]
a = sys.argv[1:]
os.makedirs(D, exist_ok=True)
log = open(os.path.join(D, "calls.log"), "a"); log.write(" ".join(a) + "\n"); log.close()
def repo():
    return a[a.index("-R") + 1].replace("/", "__")
if a[:2] == ["api", ] or a[0] == "api":
    path = a[1]  # repos/OWNER/REPO/releases/tags/TAG
    parts = path.split("/")
    rd = os.path.join(D, parts[1] + "__" + parts[2])
    tag = parts[-1]
    td = os.path.join(rd, tag)
    if not os.path.isdir(td):
        print("HTTP 404: Not Found", file=sys.stderr); sys.exit(1)
    assets = []
    for n in sorted(os.listdir(td)):
        p = os.path.join(td, n)
        assets.append({"name": n, "digest": "sha256:" + hashlib.sha256(open(p, "rb").read()).hexdigest(), "size": os.path.getsize(p),
                       "browser_download_url": "https://github.com/%s/%s/releases/download/%s/%s" % (parts[1], parts[2], tag, n)})
    print(json.dumps({"tag_name": tag, "html_url": "https://github.com/x", "assets": assets})); sys.exit(0)
if a[:2] == ["release", "create"]:
    tag = a[2]; td = os.path.join(D, repo(), tag); os.makedirs(td, exist_ok=True); print("created"); sys.exit(0)
if a[:2] == ["release", "upload"]:
    tag = a[2]; td = os.path.join(D, repo(), tag); os.makedirs(td, exist_ok=True)
    files = [x for x in a[3:] if not x.startswith("-") and x != a[a.index("-R") + 1]]
    for f in files:
        shutil.copy(f, td)
        if os.environ.get("FAKE_GH_CORRUPT") == os.path.basename(f):
            open(os.path.join(td, os.path.basename(f)), "ab").write(b"corrupt")
    sys.exit(0)
if a[:2] == ["release", "download"]:
    tag = a[2]; td = os.path.join(D, repo(), tag)
    dest = a[a.index("-D") + 1]; os.makedirs(dest, exist_ok=True)
    names = [a[a.index("-p") + 1]] if "-p" in a else os.listdir(td)
    for n in names:
        shutil.copy(os.path.join(td, n), dest)
    sys.exit(0)
print("fake gh: unsupported " + " ".join(a), file=sys.stderr); sys.exit(2)
