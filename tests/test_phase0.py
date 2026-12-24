import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.common import RAW, STATS, POC, WORK, SAMPLES, read, table
from scripts.enrichment.link import lookup
from scripts.profiling.clinical import agreement, candidate, exact
from scripts.profiling.stability import winners, reductions
from scripts.profiling.vizwiz import votes
from scripts.transformations.demo import slot_label, rotate, completions, vary
from scripts.profiling.clevr import run
from scripts.acquisition.fetch import valid


class Rules(unittest.TestCase):
    def test_registry_reconciles_with_download_plan(self):
        plan = read("configs/plan.json")
        planned = {k for group in ("core", "enrichment", "review") for k in plan[group]}
        registry = read("research/dataset_registry.json")
        self.assertEqual(planned, {item["id"] for item in registry})
        receipts = table(STATS / "receipts.csv")
        pins = {
            path: spec["sha256"] for path, spec in read("configs/files.json").items()
        }
        pins.update(read("configs/auxiliary_hashes.json"))
        self.assertEqual(
            pins, {str(Path(r["path"]).relative_to(RAW)): r["sha256"] for r in receipts}
        )
        self.assertEqual(sum(item["files"] for item in registry), len(receipts))
        self.assertEqual(
            sum(item["local_bytes"] for item in registry),
            sum(int(r["local_bytes"]) for r in receipts),
        )

    def test_reduction_and_ties(self):
        self.assertEqual(winners({"a": 1, "b": 1, "c": 0}), {"a", "b"})
        self.assertTrue(reductions({"a": [0.9, 0.0], "b": [0.6, 0.6]})["strict_flip"])
        self.assertFalse(reductions({"a": [1, 1], "b": [0.9, 0.9]})["set_changed"])
        self.assertEqual(
            reductions({"a": [1, 0], "b": [0.5, 0.5]}),
            dict(set_changed=True, strict_flip=False, tied=True),
        )

    def test_reports_and_local_links(self):
        reports = sorted(Path("reports/phase_0").rglob("*.md"))
        self.assertGreaterEqual(len(reports), 16)
        for doc in reports:
            for url in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                path = url.split("#")[0]
                if path and not path.startswith(("http:", "https:")):
                    self.assertTrue((doc.parent / path).exists(), (doc, path))

    def test_slot_semantics(self):
        slots = [dict(q="first", a="yes"), dict(q="second", a="no")]
        result = slot_label(slots, {"first": "no", "unasked": "maybe"})
        self.assertEqual(result["slots"], {"first": "conflict", "second": "omitted"})
        self.assertEqual(result["unverified"], ["unasked"])
        self.assertEqual(
            slot_label(slots, {"first": "yes", "second": "no", "extra": "x"})[
                "match_fraction"
            ],
            1,
        )

    def test_duplicate_slots_rejected(self):
        with self.assertRaises(AssertionError):
            slot_label([dict(q="a", a="x"), dict(q="a", a="x")], {})

    def test_rotation_including_safe_option(self):
        opts = {"choice_" + k: "value" + k for k in "ABCDE"}
        for k in "ABCDE":
            for j in range(5):
                choices, key, mapping = rotate(dict(opts, correct_letter=k), j)
                self.assertEqual(choices[key], opts["choice_" + k])
                self.assertEqual(len(set(mapping.values())), 5)

    def test_join_requires_corpus_language_and_verbatim_text(self):
        a = dict(
            dataset="a",
            lang="en",
            encounter_id="1",
            candidate="value",
            candidate_author_id="1",
        )
        for k in ("dataset", "lang", "encounter_id", "candidate"):
            self.assertNotEqual(exact(a), exact(dict(a, **{k: "different"})))
        self.assertNotEqual(candidate(a), candidate(dict(a, candidate_author_id="2")))

    def test_agreement_rejects_single_invalid_and_repeated_rater(self):
        def pair(a, b, id2="b", metric="overall"):
            return [
                dict(value=a, rater_id="a", metric=metric),
                dict(value=b, rater_id=id2, metric=metric),
            ]

        self.assertEqual(
            agreement(
                dict(
                    a=pair(0.5, 0.5),
                    b=pair(0, 5),
                    c=pair(1, 1, "a"),
                    d=pair(0.5, 1, metric="disagree_flag"),
                    e=pair(0, 1)[:1],
                )
            )["pairs"],
            1,
        )

    def test_casefold_is_not_semantic_collapse(self):
        self.assertEqual(
            votes({"answers": [{"answer": a} for a in ["1", " 1", "One"]]}),
            {"1": 2, "one": 1},
        )

    def test_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x"
            p.write_bytes(b"abc")
            with self.assertRaises(ValueError):
                valid(p, dict(size=3, sha256="0" * 64))

    def test_ambiguous_files_never_chosen_by_order(self):
        a = dict(id="a", sha="s", pixels="p", ph="0", dh="0", w=2, h=2)
        with (
            tempfile.TemporaryDirectory() as d,
            patch("scripts.enrichment.link.WORK", Path(d)),
        ):
            results = lookup([a], [dict(a, id="1"), dict(a, id="2")], "links")
            self.assertEqual(results["results"]["file_multi"], 1)
            self.assertEqual(results["one_to_one"], 0)


@unittest.skipUnless(
    (STATS / "demos.json").exists() and (WORK / "clevr_witnesses.json").exists(),
    "requires private phase 0 run",
)
class LocalIntegration(unittest.TestCase):
    def test_review_images_exist_and_are_labelled(self):
        for key, count in {
            "x1": 24,
            "clevr": 12,
            "medvigil": 23,
            "vizwiz": 24,
            "gqa": 8,
        }.items():
            doc = SAMPLES / (key + ".md")
            links = re.findall(r"!\[([^\]]+)\]\(([^)]+)\)", doc.read_text())
            self.assertEqual(len(links), count)
            for label, path in links:
                self.assertTrue((doc.parent / path).is_file())
                if "parent_images" in path:
                    self.assertIn("parent before x1 compression", label)

    def test_archived_score_triples(self):
        stats = list(read(STATS / "stability.json").values())

        def total(k):
            return sum(r.get(k, 0) for r in stats)

        self.assertEqual(total("encounters") - total("incomplete"), 353)
        self.assertEqual(total("identical_reference_lists"), 353)
        for metric, flips in [("bertscore", 92), ("bleurt20", 91)]:
            self.assertEqual(total(metric + "_n"), 353)
            self.assertEqual(total(metric + "_strict_flip"), flips)
            self.assertEqual(total(metric + "_tied"), 0)
        self.assertEqual(total("completeness_paired"), 249)
        self.assertEqual(total("completeness_different_top_set"), 135)
        self.assertEqual(total("completeness_disjoint"), 10)

    def test_mask_ambiguity_and_pixel_overlap(self):
        links = read(STATS / "exact_links.json")
        quality = read(STATS / "linked_quality.json")
        self.assertEqual(
            links["exact_pixel_counts"], dict(seg=1000, instrument=582, hyper=3316)
        )
        self.assertEqual(links["instrument_split"]["pixel_overlap"], 3)
        self.assertEqual(quality["instrument"]["different_mask_same_pixels"], 8)
        for dataset in ("seg", "instrument"):
            self.assertEqual(
                links[dataset]["target_ids"], quality[dataset]["box_dimension_match"]
            )
            self.assertLess(
                quality[dataset]["equal_box_count"], quality[dataset]["count_checked"]
            )

    def test_clevr_oracle_and_counterexample(self):
        q, s, i = read(WORK / "clevr_witnesses.json")[0]
        self.assertEqual(run(q, s)[0], q["answer"])
        self.assertEqual(len(set(completions(q, s, i))), 8)
        other = next(k for k in range(len(s["objects"])) if k != i)
        self.assertEqual(set(completions(q, s, other)), {q["answer"]})
        self.assertNotEqual(vary(s, i, None), s)
        self.assertEqual(run(q, s)[0], q["answer"])

    def test_exact_parent_and_release_join(self):
        links = table(WORK / "encoder_links.csv")
        self.assertEqual(len(links), 6500)
        self.assertTrue(all(r["recovered"] == "True" for r in links))
        self.assertEqual(len(set(r["x1"] for r in links)), 6375)
        self.assertEqual(read(STATS / "parent.json")["atomic"]["parent_exact"], 316586)

    def test_no_score_inheritance(self):
        links = table(WORK / "clinical_links.csv")
        self.assertEqual(len(links), 2124)
        self.assertTrue(
            all(r["matches"] == "1" and r["baseline"] == "1" for r in links)
        )
        for r in read(POC / "clinical.json"):
            self.assertIsNone(r["expected"]["human_rating_under_new_reference"])
            self.assertEqual(
                r["source"]["ratings"][0]["candidate"], r["modified"]["candidate"]
            )

    def test_matched_probe_keys(self):
        opens = table(RAW / "medvigil/probes_open.csv")
        mc = table(RAW / "medvigil/probes_mcq.csv")

        def keys(rows):
            return {
                (r["case_id"], r["probe_id"], r["question"], r["image_file"])
                for r in rows
            }

        self.assertEqual(len(keys(mc)), len(mc))
        self.assertEqual(keys(opens), keys(mc))
        self.assertEqual(len(keys(opens)), len(opens))

    def test_demo_scope(self):
        for n, v in read(STATS / "demos.json").items():
            data = read(POC / (n + ".json"))
            self.assertEqual(len(data), v["rows"])
            self.assertTrue(10 <= len({r["cluster"] for r in data}) <= 30)
            self.assertTrue(all(all(r["checks"].values()) for r in data))
            self.assertTrue(20 <= len(read(SAMPLES / (n + ".json"))) <= 30)

    def test_natural_reference_links(self):
        g = read(STATS / "gqa_val.json")
        self.assertEqual(g["edge_stats"]["equivalent"]["resolved"], 0)
        self.assertEqual(g["counts"]["unresolved_pointer"], 0)
        self.assertEqual(read(STATS / "joins.json")["medvigil_slake"]["hit_target"], 26)
