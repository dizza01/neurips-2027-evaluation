"""Strict byte ranges. ZIP64 support via zipfile. Never fall back to full image downloads."""

import io
import json
import sys
import time
import zipfile
from pathlib import Path
import requests
from scripts.acquisition.fetch import RAW, preflight
import zlib

ARCHIVES = json.loads(Path("configs/archives.json").read_text())


class Remote(io.RawIOBase):
    def __init__(self, url, size):
        self.url, self.length = url, size
        self.s = requests.Session()
        self.pos = self.base = 0
        self.buf = b""

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.pos = [0, self.pos, self.length][whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def read(self, n=-1):
        end = min(self.pos + n, self.length) if n >= 0 else self.length
        if end <= self.pos:
            return b""
        if not self.base <= self.pos or end > self.base + len(self.buf):
            a = (
                max(0, self.length - 4096)
                if self.pos >= self.length - 4096
                else self.pos
            )
            b = min(self.length, max(end, a + 262144))
            if b - a > 180000000:
                raise ValueError("range too large")
            for i in range(4):
                try:
                    with self.s.get(
                        self.url,
                        headers={
                            "Range": f"bytes={a}-{b - 1}",
                            "Accept-Encoding": "identity",
                        },
                        timeout=(15, 70),
                        stream=True,
                    ) as r:
                        r.raise_for_status()
                        if (
                            r.status_code != 206
                            or r.headers.get("Content-Range")
                            != f"bytes {a}-{b - 1}/{self.length}"
                        ):
                            raise ValueError("server did not return requested range")
                        data = r.content
                        if len(data) != b - a:
                            raise ValueError("truncated range")
                        self.buf, self.base = data, a
                        break
                except requests.RequestException:
                    if i == 3:
                        raise
                    time.sleep(2**i)
        start, self.pos = self.pos, end
        return self.buf[start - self.base : end - self.base]


def already_saved(path, info):
    if not path.exists():
        return False
    crc = 0
    with path.open("rb") as f:
        while block := f.read(1048576):
            crc = zlib.crc32(block, crc)
    if [path.stat().st_size, crc] != info[1:]:
        raise ValueError(f"Unexpected local member {path}")
    return True


def process(key, names):
    dest = RAW / key / "index.json"
    if dest.exists():
        cached = json.loads(dest.read_text())
        if all(already_saved(dest.parent / Path(n).name, cached[n]) for n in names):
            return
    src = Remote(*ARCHIVES[key])
    with zipfile.ZipFile(src) as z:
        files = {
            f.filename: [f.compress_size, f.file_size, f.CRC] for f in z.infolist()
        }
        print(
            key,
            len(files),
            sum(v[1] for v in files.values()),
            list(files)[:3],
            flush=True,
        )
        out = RAW / key
        out.mkdir(exist_ok=True, parents=True)
        dest = out / "index.json"
        if not dest.exists():
            dest.write_text(json.dumps(files))
        elif files != json.loads(dest.read_text()):
            raise ValueError("archive changed")
        preflight(sum(files[name][1] for name in names))
        for name in names:
            p = out / Path(name).name
            if already_saved(p, files[name]):
                continue
            info = z.getinfo(name)
            if info.file_size > 1200000000:
                raise ValueError("oversized expanded member")
            print(key, name, files[name], flush=True)
            src.seek(info.header_offset)
            src.read(min(170000000, info.compress_size + 1024))
            part = p.with_suffix(".part")
            with z.open(name) as f, part.open("wb") as dst:
                while chunk := f.read(1024 * 1024):
                    dst.write(chunk)
            part.replace(p)


if __name__ == "__main__":
    import concurrent.futures as cf

    chosen = json.loads(Path("configs/members.json").read_text())
    with cf.ThreadPoolExecutor(3) as pool:
        jobs = [
            pool.submit(process, key, chosen.get(key, []))
            for key in (sys.argv[1:] or chosen)
        ]
        for j in jobs:
            j.result()
