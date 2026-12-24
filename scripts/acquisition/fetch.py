"""Fetch only the reviewed allowlist. No account, model or extraction to archive-specified paths."""

import concurrent.futures as cf
import hashlib
import json
import os
import shutil
import sys
import time
import zipfile
from pathlib import Path

import requests

RAW = Path("data/raw")
PLAN = json.loads(Path("configs/plan.json").read_text())
SOURCES = Path("configs/files.json")


def checksum(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return h.hexdigest()


def valid(p, spec):
    if spec.get("size") and p.stat().st_size != spec["size"]:
        raise ValueError("size mismatch")
    if spec.get("sha256") and checksum(p) != spec["sha256"]:
        raise ValueError("checksum mismatch")
    if p.suffix == ".zip" and not zipfile.is_zipfile(p):
        raise ValueError("not a zip")


def fetch(item):
    path, spec = item
    p = RAW / path
    assert RAW.resolve() in p.resolve().parents and spec["url"].startswith("https://")
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        valid(p, spec)
        return
    part = p.with_suffix(".part" + p.suffix)
    for attempt in range(4):
        try:
            offset = part.stat().st_size if part.exists() else 0
            # Resume only pinned, incomplete payloads, always verifying the full file.
            headers = {}
            if spec.get("sha256") and 0 < offset < spec["size"]:
                headers = {"Range": f"bytes={offset}-", "Accept-Encoding": "identity"}
            with requests.get(
                spec["url"], headers=headers, stream=True, timeout=(15, 65)
            ) as r:
                r.raise_for_status()
                if "html" in r.headers.get("Content-Type", ""):
                    raise ValueError("unexpected html")
                if r.status_code == 206 and (
                    not headers
                    or not r.headers.get("Content-Range", "").startswith(
                        f"bytes {offset}-"
                    )
                ):
                    raise ValueError("resume offset mismatch")
                with part.open("ab" if r.status_code == 206 else "wb") as out:
                    for block in r.iter_content(262144):
                        if out.tell() + len(block) > spec.get("size", 10000000):
                            raise ValueError("download exceeds allowance")
                        out.write(block)
            valid(part, spec)
            os.replace(part, p)
            print("OK", path, p.stat().st_size, flush=True)
            return
        except (requests.RequestException, ValueError) as e:
            print(path, type(e).__name__, str(e)[:65], flush=True)
            if attempt == 3:
                return path
            time.sleep(2**attempt)


def preflight(needed):
    used = sum(f.stat().st_size for f in RAW.rglob("*") if f.is_file())
    if (
        used + needed > PLAN["ceiling_bytes"]
        or shutil.disk_usage(".").free < needed + 5000000000
    ):
        raise RuntimeError("check storage before continuing")


def run(files, workers=4):
    preflight(
        sum(s.get("size", 10000000) for k, s in files.items() if not (RAW / k).exists())
    )
    with cf.ThreadPoolExecutor(workers) as pool:
        failed = [x for x in pool.map(fetch, files.items()) if x]
    if failed:
        raise SystemExit("Missing: " + ", ".join(failed))


if __name__ == "__main__":
    files = json.loads(SOURCES.read_text())
    run(
        {
            k: v
            for k, v in files.items()
            if not sys.argv[1:] or k.split("/")[0] in sys.argv[1:]
        }
    )
