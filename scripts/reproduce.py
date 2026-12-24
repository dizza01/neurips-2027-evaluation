"""Run the CPU audit from raw releases. Network access requires an explicit --acquire."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

STAGES = [
    "acquisition.registry",
    "profiling.medvigil",
    "profiling.clevr",
    "profiling.x1",
    "profiling.clinical",
    "profiling.gqa",
    "profiling.vizwiz",
    "profiling.stability",
    "enrichment.images",
    "enrichment.reencode",
    "enrichment.link",
    "enrichment.cardinality",
    "enrichment.quality",
    "enrichment.other",
    "transformations.demo",
    "profiling.validity",
    "profiling.dictionary",
    "profiling.figures",
    "profiling.inspect",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--acquire",
        action="store_true",
        help="Retrieve the reviewed public selections first",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Recompute cached image signatures from source files",
    )
    opts = parser.parse_args()
    os.chdir(Path(__file__).resolve().parents[1])
    if sys.flags.optimize:
        parser.error("Validation requires assertions. Run without -O.")
    env = dict(
        os.environ,
        CUDA_VISIBLE_DEVICES="",
        PYTHONHASHSEED="0",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        VECLIB_MAXIMUM_THREADS="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    stages = (
        ["acquisition.fetch", "acquisition.trees", "acquisition.ranges"]
        if opts.acquire
        else []
    ) + STAGES
    for name in stages:
        print("Running", name, flush=True)
        args = ["--refresh"] if opts.refresh and name == "enrichment.images" else []
        subprocess.run(
            [sys.executable, "-m", "scripts." + name, *args], check=True, env=env
        )
    subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        check=True,
        env=env,
    )


if __name__ == "__main__":
    main()
