"""Local outputs hold examples, release tables contain only aggregate diagnostics."""

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

RAW = Path("data/raw")
STATS = Path("outputs/statistics")
PRIVATE = Path("outputs/private")
SAMPLES = Path("outputs/sample_records")
POC = Path("outputs/proof_of_concept")
WORK = Path("data/interim")
for folder in [STATS, PRIVATE, SAMPLES, POC, WORK, Path("outputs/figures")]:
    folder.mkdir(exist_ok=True, parents=True)


def read(p):
    return json.loads(Path(p).read_bytes())


def write(p, d):
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=2, default=str) + "\n")


def table(p):
    with Path(p).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def export(p, rows):
    rows = list(rows)
    with Path(p).open("w", newline="") as f:
        if rows:
            w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


def summary(vals):
    a = list(vals)
    return (
        dict(
            n=len(a),
            min=min(a),
            median=median(a),
            max=max(a),
            mean=round(sum(a) / len(a), 3),
        )
        if a
        else {"n": 0}
    )


def hist(vals):
    return dict(sorted(Counter(vals).items(), key=lambda x: str(x[0])))


def fingerprint(v):
    return hashlib.sha256(str(v).encode()).hexdigest()


class Fields:
    """Measure each field over its parent table. Bound memory for high-cardinality nested values."""

    def __init__(self, name):
        self.name = name
        self.n = Counter()
        self.data = defaultdict(dict)

    def add(self, table, row):
        self.n[table] += 1
        fields = self.data[table]
        for k, v in row.items():
            if k not in fields:
                fields[k] = [Counter(), 0, set(), [], 0]
            stat = fields[k]
            stat[0][type(v).__name__] += 1
            if v is None or (isinstance(v, str) and not v.strip()):
                continue
            stat[1] += 1
            if v == [] or v == {}:
                stat[4] += 1
            s = (
                json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                if isinstance(v, (list, dict))
                else str(v)
            )
            stat[2].add(hash(s))
            if len(stat[3]) < 12 and s[:200] not in stat[3]:
                stat[3].append(s[:200])

    def save(self):
        examples = []
        for t, fields in self.data.items():
            for k, (types, present, unique, values, empty) in fields.items():
                examples.append(
                    dict(
                        table=t,
                        field=k,
                        rows=self.n[t],
                        types=dict(types),
                        missing=self.n[t] - present,
                        empty_containers=empty,
                        distinct=len(unique),
                        examples=values,
                    )
                )
        write(PRIVATE / (self.name + "_fields.json"), examples)
        export(
            STATS / (self.name + "_fields.csv"),
            [{k: v for k, v in row.items() if k != "examples"} for row in examples],
        )


class Sample:
    """Fixed hash order within strata, rotating across strata without repeating a source key."""

    def __init__(self):
        self.groups = defaultdict(list)

    def add(self, group, key, r):
        rank = fingerprint((str(group), key, str(r)[:120]))
        a = self.groups[str(group)]
        if len(a) < 30 or rank < a[-1][0]:
            a.append((rank, key, r))
            a.sort(key=lambda x: x[0])
            del a[30:]

    def save(self, name, n=24):
        rows = []
        seen = set()
        for j in range(30):
            for g, group in sorted(self.groups.items()):
                if j >= len(group) or len(rows) >= n:
                    continue
                _, key, record = group[j]
                if key in seen:
                    continue
                seen.add(key)
                rows.append(dict(stratum=g, key=key, source=record))
        write(SAMPLES / (name + ".json"), rows)
        md = [
            "# " + name + " · observed records",
            "Local only. Strata are derived. Nested source fields retain their original values. Images, where shown, are unmodified source files.",
        ]
        for i, r in enumerate(rows):
            md += [
                f"## {i + 1}. {r['key']} · {r['stratum']}",
                "~~~json",
                json.dumps(r["source"], ensure_ascii=False, indent=2),
                "~~~",
            ]
        (SAMPLES / (name + ".md")).write_text("\n\n".join(md) + "\n")
        return rows
