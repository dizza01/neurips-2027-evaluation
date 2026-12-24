"""Build the human inventory and auditable local receipt from the same metadata."""

import csv
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile
from scripts.common import RAW, STATS, read, write, export
from scripts.acquisition.fetch import checksum


def mb(n):
    return f"{n / 1000000:,.2f}"


def build():
    files = read("configs/files.json")
    auxiliary = read("configs/auxiliary_hashes.json")
    expected = set(files) | set(auxiliary)
    plans = read("configs/members.json")
    archives = read("configs/archives.json")
    for k, names in plans.items():
        listing = read(RAW / k / "index.json")
        for member in names:
            compressed, size, crc = listing[member]
            files[k + "/" + Path(member).name] = dict(
                url=archives[k][0], member=member, size=size, compressed=compressed
            )
    registry = []
    records = []
    groups = defaultdict(list)
    for p in sorted(RAW.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(RAW))
        if ".part" in p.suffixes:
            raise ValueError(f"Unfinished download {p}")
        if rel not in expected:
            raise ValueError(f"File outside the reviewed snapshot: {rel}")
        k = rel.split("/")[0]
        meta = files.get(rel, {})
        source = meta.get("url")
        if p.name == "index.json":
            source = archives[k][0]
        elif p.name == "tree.json":
            source = "Hugging Face pinned tree API via scripts/acquisition/trees.py"
        assert source, rel
        size = p.stat().st_size
        h = checksum(p)
        if h != meta.get("sha256", auxiliary.get(rel)):
            raise ValueError("local file differs from configured hash: " + rel)
        if meta.get("size") and size != meta["size"]:
            raise ValueError(rel)
        expanded = None
        if p.suffix == ".zip":
            with ZipFile(p) as z:
                expanded = sum(x.file_size for x in z.infolist())
        rec = dict(
            path=str(p),
            local_bytes=size,
            sha256=h,
            utc_date=datetime.fromtimestamp(p.stat().st_mtime, timezone.utc)
            .date()
            .isoformat(),
            source=source,
            member=meta.get("member", ""),
            compressed_member=meta.get("compressed", ""),
            zip_uncompressed_bytes=expanded,
            kind="index" if not meta else ("member" if "member" in meta else "file"),
        )
        records.append(rec)
        groups["gqa" if k == "gqa_images" else k].append(rec)
    missing = expected - {str(Path(r["path"]).relative_to(RAW)) for r in records}
    assert not missing, missing
    export(STATS / "receipts.csv", records)
    text = [
        "# Dataset inventory",
        "Research snapshot reviewed 24 December 2026. [Machine registry](../../research/dataset_registry.json) · [per-file receipt](../../outputs/statistics/receipts.csv) · [pinned sources](../../configs/files.json) · [remote ZIP selections](../../configs/members.json).",
        "The release notes below summarise published descriptions and terms. Local sizes and statuses come from the receipt. MB are decimal, rounded only for display. Payload counts completed file bytes or the compressed size of selected ZIP members. Network retries, directory requests and headers are excluded. Local bytes include indexes. Expansion describes the first ZIP layer if unpacked. Parquet, TAR and in-memory objects are streamed and excluded from extracted-file totals. Blank sizes mean unmeasured. No rights to redistribute source material are assumed.",
        "| Release | Status | Payload MB | Local MB | Scope |",
        "|---|---|---:|---:|---|",
    ]
    details = []
    with open("configs/catalogue.psv") as f:
        for r in csv.DictReader(f, delimiter="|"):
            k = r["id"]
            a = groups[k]
            status = "partial" if a else "documentation only"
            if k in ["mediqa", "seg", "instrument", "kvasir_vqa", "slake"]:
                status = "full primary data"
            days = sorted({x["utc_date"] for x in a})
            total = sum(x["local_bytes"] for x in a)
            payload = sum(
                x["compressed_member"] or x["local_bytes"]
                for x in a
                if x["kind"] != "index"
            )
            z = sum(x["zip_uncompressed_bytes"] or 0 for x in a)
            extracted = sum(x["local_bytes"] for x in a if x["kind"] == "member")
            dirs = sorted({str(Path("data/raw") / Path(x["path"]).parts[2]) for x in a})
            r.update(
                status=status,
                acquisition_dates_utc=days,
                reviewed="2026-12-24",
                local_paths=dirs,
                files=len(a),
                local_bytes=total,
                download_payload_bytes=payload if a else None,
                stored_extracted_member_bytes=extracted,
                zip_first_layer_if_expanded=z or None,
                receipt="outputs/statistics/receipts.csv" if a else None,
                remote_zip_bytes={
                    j: v[1]
                    for j, v in archives.items()
                    if j == k or (k == "gqa" and j == "gqa_images")
                },
            )
            registry.append(r)
            text.append(
                f"| [{r['official_name']}](#{k}) | {status} | {mb(payload) if a else '—'} | {mb(total) if a else '—'} | {r['scope']} |"
            )
            dl = (
                f"[Download or terms]({r['download']})"
                if r["download"].startswith("https")
                else "Release location unverified"
            )
            details += [
                f'<a id="{k}"></a>\n\n## ' + r["official_name"],
                f"[{r['publication']}]({r['paper']}) · {r['venue_year']} · [Repository or project]({r['repository']}) · {dl}",
                f"**Role** · {r['role']}. **Partitions** · {r['splits']}. **Revision** · {r['version']}.",
                f"**Access** · {r['access']}. **Terms** · {r['licence_and_redistribution']} {r['upstream']}".replace(
                    ".. ", ". "
                ),
            ]
            if a:
                details.append(
                    f"**Receipt** · {len(a)} {'file' if len(a) == 1 else 'files'} in "
                    + ", ".join("`" + x + "`" for x in dirs)
                    + ", "
                    + ", ".join(days)
                    + f". Stored extracted members {mb(extracted)} MB. ZIP first-layer size {mb(z) + ' MB' if z else 'not applicable'}."
                )
    assert {r["id"] for r in registry} >= set(groups)
    write("research/dataset_registry.json", registry)
    Path("reports/phase_0/dataset_inventory.md").write_text(
        "\n\n".join(text[:3] + ["\n".join(text[3:])] + details) + "\n"
    )
    print(
        len(registry),
        len(records),
        sum(r["local_bytes"] for r in registry),
        sum(r["download_payload_bytes"] or 0 for r in registry),
    )


if __name__ == "__main__":
    build()
