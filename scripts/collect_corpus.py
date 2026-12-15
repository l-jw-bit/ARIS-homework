#!/usr/bin/env python3
"""自建纹样语料采集协议 — Wikimedia Commons 实现（Phase 0 资产锁定）。

按预注册协议 refine-logs/ASSETS.md §2 执行：
  1. 对 6 类概念词库，经 Wikimedia Commons API 检索公有领域纹样源图；
  2. 仅保留自由许可（PD / CC0 / CC-BY / CC-BY-SA），禁止 NC/ND/All-rights-reserved；
  3. 下载缩略图 → PIL 校验 → 生成 256×256 center-crop（VQGAN f=16 输入）；
  4. 产出 manifest.json / manifest.csv（含许可、来源 URL、sha256 溯源）。

用法（用 conda base 3.13.9，certifi 正常）：
  /opt/anaconda3/bin/python3 scripts/collect_corpus.py --max-per-concept 25 --dry-run
  /opt/anaconda3/bin/python3 scripts/collect_corpus.py --max-per-concept 25
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

API = "https://commons.wikimedia.org/w/api.php"
UA = "ARIS-research/1.0 (codebook-semantic-alignment; local research; no bot)"
ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "assets" / "corpus"

# 概念词库（与 ASSETS.md §2.1 锁定一致）：每类中英检索词，中文优先（降低歧义）
CONCEPTS = {
    "cloud":     ["云纹", "云雷纹", "cloud and thunder pattern"],
    "meander":   ["回纹", "回字纹", "fret pattern"],
    "winding":   ["缠枝纹", "缠枝", "scrolling vine pattern"],
    "dragon":    ["龙纹", "dragon motif porcelain"],
    "floral":    ["花卉纹", "缠枝花卉", "floral pattern porcelain"],
    "geometric": ["几何纹", "Chinese geometric ornament"],
}

# 标题级噪声过滤：跳过非纹样实拍/版画（河流/地理/字典/整本书扫描/矢量图）
NOISE_TITLE_TOKENS = (
    "river", "meander river", "tasmania", "colorado", "dictionary",
    "pocket", "bridge over", "cutoff", "the-rincon", "gisborne",
)

# 自由许可白名单（拒绝 NC/ND/All-rights-reserved/fair-use）
FREE_LICENSE_TOKENS = ("public domain", "pd", "cc0", "cc by", "cc-by")
BLOCKED_LICENSE_TOKENS = ("nc", "nd", "all rights reserved", "fair use", "copyrighted", "non-commercial", "no derivative")


def api(params, retries=4):
    params = dict(params)
    params["format"] = "json"
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            wait = 2 ** attempt
            print(f"    [api retry {attempt+1}/{retries}] {type(e).__name__} — sleep {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"API failed after {retries} retries: {url}")


def license_is_free(em):
    lic = ((em.get("License") or {}).get("value") or "").strip().lower()
    short = ((em.get("LicenseShortName") or {}).get("value") or "").strip().lower()
    text = lic + " " + short
    for tok in BLOCKED_LICENSE_TOKENS:
        if tok in text:
            return False, short
    for tok in FREE_LICENSE_TOKENS:
        if tok in text:
            return True, short
    return False, short  # 未知许可 → 保守拒绝


def search_files(query, limit):
    """返回 [{title, thumburl, url, license, short, artist, w, h, page}]。"""
    data = api({
        "action": "query", "generator": "search", "gsrsearch": query,
        "gsrnamespace": "6", "gsrlimit": str(limit),
        "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": "1024",
    })
    out = []
    for _pid, p in (data.get("query", {}).get("pages", {}) or {}).items():
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {}) or {}
        free, short = license_is_free(em)
        out.append({
            "title": p.get("title", ""),
            "thumburl": ii.get("thumburl") or ii.get("url") or "",
            "url": ii.get("url") or "",
            "free": free,
            "license": ((em.get("License") or {}).get("value") or "").strip(),
            "license_short": short,
            "artist": _strip_html(((em.get("Artist") or {}).get("value") or "")),
            "width": ii.get("width"),
            "height": ii.get("height"),
            "page": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(p.get("title", "").replace(" ", "_")),
        })
    return out


def _strip_html(s):
    return re.sub(r"<[^>]+>", "", s).strip()


def download(url, dest, retries=3):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
                f.write(r.read())
            return True
        except Exception as e:  # noqa: BLE001
            print(f"    [dl retry {attempt+1}/{retries}] {type(e).__name__}")
            time.sleep(2 ** attempt)
    return False


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_name(title):
    name = os.path.basename(title.replace("File:", ""))
    name = re.sub(r"[^0-9A-Za-z._\-\u4e00-\u9fff]+", "_", name).strip("_")
    return (name[:80] or "img")


def make_crop(raw_path, crop_path, size=256):
    if Image is None:
        return None
    im = Image.open(raw_path).convert("RGB")
    w, h = im.size
    side = min(w, h)
    left, top = (w - side) // 2, (h - side) // 2
    im = im.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)
    im.save(crop_path, "JPEG", quality=92)
    return (w, h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-per-concept", type=int, default=25)
    ap.add_argument("--max-queries", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out", default=str(CORPUS))
    args = ap.parse_args()

    root = Path(args.out)
    for c in CONCEPTS:
        (root / "raw" / c).mkdir(parents=True, exist_ok=True)
        (root / "crops" / c).mkdir(parents=True, exist_ok=True)

    manifest = []
    seen = set()

    for concept, queries in CONCEPTS.items():
        print(f"\n=== [{concept}] ===")
        got = 0
        for q in queries[: args.max_queries]:
            if got >= args.max_per_concept:
                break
            print(f"  query: {q}")
            try:
                files = search_files(q, args.max_per_concept * 2)
            except Exception as e:  # noqa: BLE001
                print(f"    search failed: {e}")
                continue
            for f in files:
                if got >= args.max_per_concept:
                    break
                if not f["free"]:
                    print(f"    skip (license {f['license_short'] or 'unknown'}): {f['title'][:50]}")
                    continue
                if f["title"].lower().endswith(".svg") or f["thumburl"].lower().endswith(".svg"):
                    continue  # 矢量图（示意图/符号），非纹样实拍
                if any(tok in f["title"].lower() for tok in NOISE_TITLE_TOKENS):
                    continue  # 地理/字典/整本书等噪声
                if f["title"] in seen or not f["thumburl"]:
                    continue
                seen.add(f["title"])
                name = safe_name(f["title"])
                raw_path = root / "raw" / concept / (name + os.path.splitext(f["thumburl"])[1][:5])
                if raw_path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".gif", ".tif", ".webp"):
                    raw_path = root / "raw" / concept / (name + ".jpg")
                crop_path = root / "crops" / concept / (name + "_256.jpg")

                if args.dry_run:
                    print(f"    [dry] would fetch {f['title'][:50]} ({f['license_short']})")
                    got += 1
                    continue

                if not download(f["thumburl"], raw_path):
                    print(f"    download failed: {f['title'][:50]}")
                    continue
                dims = make_crop(raw_path, crop_path)
                if dims is None:
                    print(f"    [no PIL] saved raw only: {f['title'][:50]}")
                entry = {
                    "concept": concept,
                    "title": f["title"],
                    "filename": name,
                    "license": f["license"],
                    "license_short": f["license_short"],
                    "artist": f["artist"],
                    "page": f["page"],
                    "thumb_url": f["thumburl"],
                    "orig_size": {"width": f["width"], "height": f["height"]},
                    "crop_size": list(dims) if dims else None,
                    "raw_sha256": sha256(raw_path),
                    "crop_path": str(crop_path.relative_to(root)) if crop_path.exists() else None,
                }
                manifest.append(entry)
                got += 1
                print(f"    ok [{got}] {f['license_short']:14s} {f['title'][:45]}")
                time.sleep(0.6)  # Wikimedia 礼貌限速

    # 写 manifest
    if manifest:
        with open(root / "manifest.json", "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        cols = ["concept", "title", "filename", "license_short", "license", "artist", "page", "thumb_url", "crop_path", "raw_sha256"]
        with open(root / "manifest.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for e in manifest:
                w.writerow({k: e.get(k, "") for k in cols})

    print(f"\n=== 汇总 ===")
    from collections import Counter
    cc = Counter(e["concept"] for e in manifest)
    for c in CONCEPTS:
        print(f"  {c:10s}: {cc.get(c, 0)}")
    print(f"  TOTAL: {len(manifest)} (dry-run={args.dry_run})")


if __name__ == "__main__":
    main()
