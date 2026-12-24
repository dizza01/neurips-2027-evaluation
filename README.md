# Phase 0 · exploratory dataset audit

Start with the [executive summary](reports/phase_0/executive_summary.md), [direction comparison](reports/phase_0/research_direction_comparison.md) and [research decisions](research/open_questions.md). This local CPU study profiles public release files and tests bounded transformations. No inference, training, hosted scoring or benchmark build is involved.

## Navigation

- [Dataset inventory](reports/phase_0/dataset_inventory.md) and [machine-readable registry](research/dataset_registry.json) give versions, sources, rights and acquisition scope. [File receipts](outputs/statistics/receipts.csv) contain SHA-256 values. The repository licence does not grant rights to upstream data.
- [Dataset comparison](reports/phase_0/dataset_comparison.md) links the six core audits. [Field dictionary](outputs/statistics/dictionary.csv) summarises observed schema, provenance, limitations and distributions. [Coverage](outputs/statistics/coverage.csv) and [exact links](outputs/statistics/exact_links.json) support the [enrichment report](reports/phase_0/cross_dataset_enrichment.md).
- [Transformations](reports/phase_0/transformation_feasibility.md), [ground truth](reports/phase_0/ground_truth_assessment.md) and [safety-informed design](reports/phase_0/safety_informed_design.md) explain what can be labelled independently.
- [Opportunities](reports/phase_0/experimental_opportunities.md) and [candidate resources](reports/phase_0/candidate_dataset_designs.md) remain alternatives. [Progress](research/progress_log.md) and [decisions](research/decision_log.md) document the audit.

## Verified snapshot

The 24 December 2026 audit covers 25 resources, including 17 with local data. It produced 285 field profiles, 149 stratified sample records and 656 demonstration variants. The raw directory contains 7.21 GB of the 8.65 GB used by data and work tables. The workspace is about 8.82 GB including the environment. See the [progress log](research/progress_log.md) for exact bytes, limitations and verification results.

## Reproduce locally

Work from this directory. The original run used Apple silicon, 16 GiB RAM and CPython 3.9.6 in a project environment with installed user packages. Use a fresh supported Python with OpenSSL, for example Python 3.11, to avoid the system Python LibreSSL warning. The dependency versions are pinned in [pyproject.toml](pyproject.toml). For an existing environment with the packages installed, skip setup.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install .
```

**Offline rerun with the existing raw files**

```sh
.venv/bin/python -m scripts.reproduce --refresh
.venv/bin/python -m unittest discover -s tests -v
```

The refresh recomputes image signatures. Omitting it reuses the index caches in `data/interim`. The runner is serial, validates source sizes and hashes, pins the CLEVR engine before importing it, writes inventory and diagnostics and runs tests. The narrative reports are researcher-facing interpretations of this snapshot. Read them alongside the regenerated tables if changing revisions. The original paper text extraction was a reading aid and is not a dependency.

**Fresh acquisition** requires permitted internet access, acceptance of applicable source terms and adequate disk space. Reserve about 15 GB free including working headroom. Review [the file allowlist](configs/files.json), [archive sizes](configs/archives.json) and [selected members](configs/members.json). The [supplementary hashes](configs/auxiliary_hashes.json) pin the selected members and generated indexes. A metadata change can cause a mismatch even if images are unchanged. Review any mismatch before updating the snapshot. No login, model weights or credentials are required for these selections.

```sh
.venv/bin/python -m scripts.reproduce --acquire --refresh
```

For isolated retries, run `python -m scripts.acquisition.fetch x1` or `python -m scripts.acquisition.ranges gqa` in the environment. `python -m scripts.acquisition.trees` gets the two pinned image metadata lists. The registry step requires the complete selected files. The ZIP reader rejects servers that ignore byte ranges. It never falls back to full remote image archives. Compare the envelope of a new run with the saved receipt before interpreting a changed source. Compression sizes are payload estimates, independent of retry traffic. The 15 GB raw-data guard and 5 GB free-space reserve are local conservative settings. Check free space separately if changing selections. No raw source should be edited to make a check pass.

## Local-only material

| Path | Contents |
|---|---|
| `data/raw/` | Original files, selected ZIP members, complete archives where practical and generated remote file indexes |
| `data/interim/` | Decoded metadata, parent image bytes, match candidates, confidence proxies, IDs and work tables |
| `outputs/private/` | Local dictionaries with examples, including nested fields |
| `outputs/sample_records/` | Stratified Markdown and JSON reports, text previews, visual review sheets and match IDs |
| `outputs/proof_of_concept/` | Six sets of labelled demonstrations with original records, edited views and checks |

These paths are excluded from Git. Preserve them locally under appropriate access controls. Several sources include medical images, private visual context or verbatim posts. Do not upload sample packs or reuse the repository's code licence as a data licence. The exported diagnostic tables contain aggregate results or file metadata. Unit tests using the downloaded records skip when those local fixtures are absent.

---

## Pre-existing Viking notes

The following historical setup guide is preserved for context. It references files outside this checkout. Phase 0 does not use the cluster or require those steps.

# Viking setup

The bootstrap uses Slurm account `cs-medvlm-2026` and the verified portable
backup. It restores the historical PaliGemma **software runtime** in a SIF and
checks the installed package fingerprint on a CPU node. Checkpoint and adapter
restoration, fixture/processor parity and the GPU reproducibility smoke are
separate readiness steps.

See [Pause and resume work on Viking](PAUSE_AND_RESUME.md) for logging out,
leaving training running and resuming interrupted work.

## Connect and check

Run from the repository root with Python 3.11+, OpenSSH and rsync. Substitute
your York IT Services username for `abc123`. On campus or over York VPN:

```bash
.venv/bin/python scripts/viking_setup.py login --user abc123
.venv/bin/python scripts/viking_setup.py preflight --user abc123
```

Keep the password and any MFA interaction in your own terminal. At first use,
verify the host fingerprint against [York's published fingerprints](https://vikingdocs.york.ac.uk/faq/faq.html).
The login command opens a reusable, two-hour-idle SSH control session. Append
`--gateway` to **each** command if using [York's SSH gateway](https://vikingdocs.york.ac.uk/getting_started/connecting_off_campus.html)
instead of the VPN. Use `logout` to close the control session. Slurm jobs have
their own lifecycle and can continue after the terminal disconnects.

`preflight` checks the project association, partition availability, quotas and
Apptainer. `check` also submits a five-minute, one-CPU job to Viking's `test`
partition. It confirms the project can actually run a Slurm job and load
Apptainer on a compute node.

## Set up or re-create the runtime

```bash
.venv/bin/python scripts/viking_setup.py setup --user abc123
.venv/bin/python scripts/viking_setup.py status --user abc123 --job-id JOB_ID
```

`setup` runs preflight, verifies the local backup receipt, hashes the saved
~8 GB archive, transfers it with resumable rsync, then submits a 30-minute CPU
job. Pass `--backup /path/to/portable_backup` for a different copy of the same
verified backup. The separate `stage` and `build` commands support recovering
an interrupted transfer or submitting the CPU job after a successful transfer.
If a `stage` transfer is already active, `build --wait-minutes 180` can
queue the conversion as soon as the archive and helpers arrive.
Check the previous job status before submitting again.

If the VPN drops during upload, reconnect to York VPN, run `login` again and
check `squeue -u "$USER"` and `sacct` on Viking for an existing
`gi-vqa-runtime` job. If a runtime job was never submitted, rerun `setup`
to resume the partial transfer and then queue the job. The archive checksum
is checked on Viking before conversion. A waiting `build` tolerates temporary
SSH disconnects within its original wait window; an interrupted upload still
needs `setup` to resume.

The destination is private personal scratch at `~/scratch/gi-vqa-viking/`.
The runtime directory is keyed by the archive and fingerprint-helper hashes.
The job verifies the transferred archive and both helpers, checks the archived
image selection and converts that saved image to SIF. It records the Apptainer
version, historical Docker and environment identities, and the new SIF hash.
A subsequent job verifies and reuses the SIF and reruns the package check.
Keep roughly 40 GB of working space available for the archive, unpacking and
conversion. See [Viking's Apptainer guide](https://vikingdocs.york.ac.uk/applications/apptainer.html).

The setup uploads the runtime archive and two small Python helpers. It requests
CPU resources only, imports packages with CUDA hidden, and uses offline model
library settings. No checkpoint, image, annotation or credential files are
part of this upload. The original backup and research records remain intact.

## Preserve results and continue

Scratch is subject to Viking's 90-day policy. Verify completed run exports
outside scratch. Longship can stage permitted inputs or hold a working copy,
while a separate backed-up location holds the recovery copy. The original
backup's checksum inventory and completion receipt are required to rebuild
this setup. [Viking storage and transfer guidance](https://vikingdocs.york.ac.uk/getting_started/storage_on_viking.html)

Before the first Viking GPU stage, restore the exact pt-224 snapshot and paired
seed-44 adapter from the verified backup. Recheck native processor tensors for
the frozen six original fixtures. Bind a new Slurm worker, watchdog and approval
to the Viking GPU and driver, the restored SIF, and the existing smoke fixtures
and acceptance tolerances. Use the [original smoke criteria](../cale_ai_v1/phase3a/NATIVE_GPU_READINESS.md)
for exact text/token reproduction and causal replay parity.


# Pause and resume work on Viking

Viking is a shared cluster. Logging out closes your session. Jobs submitted
through Slurm run independently of your terminal, Mac and VPN connection.
[Slurm batch jobs](https://slurm.schedmd.com/sbatch.html)

## 1. Nothing long-running

Check for queued and running jobs from your Viking shell:

```bash
squeue -u "$USER"
```

If there are no jobs or Mac-side transfers you want to keep running, type
`exit` on Viking. To close the reusable SSH connection, run this from the
repository root on your Mac, substituting your York username:

```bash
.venv/bin/python scripts/viking_setup.py logout --user abc123
```

You can then disconnect the VPN or put the Mac to sleep. For a longer break,
copy important results, logs and checkpoints to approved backed-up storage.
Viking scratch is unbacked and subject to the 90-day inactivity policy.
[Viking storage guide](https://vikingdocs.york.ac.uk/getting_started/storage_on_viking.html)

## 2. Training or another long job is running

**To let it continue**, use `sbatch` for unattended work and save the job ID
before logging out. An interactive `srun --pty` session can end when its SSH
connection drops. After reconnecting, replace `JOB_ID` below with the saved ID
to check live or recorded status. [Viking job submission guide](https://vikingdocs.york.ac.uk/using_viking/submitting_jobs.html)

```bash
squeue -j JOB_ID
sacct -j JOB_ID --format=JobID,JobName%25,State,Elapsed,ExitCode
```

**To stop training and resume later**, confirm that the trainer has finished
writing a resumable checkpoint. Save its path and the job configuration, then
cancel the specific job with `scancel JOB_ID`. Submit a new batch job
configured to resume from that checkpoint when you return. Cancellation
terminates the job, so work since the last completed checkpoint can be lost.
[Slurm cancellation](https://slurm.schedmd.com/scancel.html)

## Runtime uploads from your Mac

The Viking setup uploads the archive from your Mac before it submits the CPU
conversion to Slurm. Keep the Mac awake and connected to the York VPN until
the setup log prints `Submitted CPU job ...`. After submission you can
disconnect and the conversion can continue on Viking. If the upload is
interrupted, reconnect, check whether the conversion was already queued, then
follow the transfer recovery steps in the [Viking setup guide](README.md).
