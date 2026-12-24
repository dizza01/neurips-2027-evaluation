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
