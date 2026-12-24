"""Pin release metadata for all images, including those intentionally left upstream."""

from pathlib import Path
import requests
import json

for key, repo, rev, path in [
    (
        "x1",
        "SimulaMet/Kvasir-VQA-x1",
        "61e41148c3214bc5140ad0ab4c28520a512e2a73",
        "/images",
    ),
    (
        "medvigil",
        "jhq0709/MedVIGIL",
        "5373ecdc8e20c467f1933b314b3a3164d2cba6d5",
        "?recursive=true",
    ),
]:
    dest = Path("data/raw") / key / "tree.json"
    if dest.exists():
        continue
    url = "https://huggingface.co/api/datasets/" + repo + "/tree/" + rev + path
    items = []
    while url:
        assert url.startswith("https://huggingface.co/api/datasets/")
        r = requests.get(url, timeout=45)
        r.raise_for_status()
        items.extend(r.json())
        url = r.links.get("next", {}).get("url")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(items))
    print(key, len(items))
