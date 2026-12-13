# Option 3: Batch Job Submission

## Overview
Run HistoSweep on an HPC or cluster environment. This example will be using LSF (`bsub`).
This option is ideal for large datasets or long-running jobs where you
need to submit work to a job scheduler.

---

## Prerequisites

Complete the [Installation](installation.md) guide before continuing.
This covers cloning the repository, setting up the Conda environment,
and verifying your setup with the module and image checks.

Before running on your own images, configure your image folder and parameters as described
in [Input Modes & Parameters](inputs.md).

---

## How to Run

**Step 1 — Move into the inner directory:**

```sh
cd HistoSweep
```

**Step 2 — Check Directory:**

Ensure that you are in the **inner `HistoSweep/` directory**:

Expected output:

```
/your/local/path/HistoSweep/HistoSweep
```

**Step 3 — Create the log directories:**

The job script writes logs to `logs_output/` and `logs_errors/`.
Create these before submitting:

```sh
mkdir -p logs_output logs_errors
```

**Step 4 — Open `run_HistoSweep_job.sh` and update the Conda environment name:**

The script activates the Conda environment automatically. Update the
`CONDA_ENV` variable to match the name of your environment:

```sh
#  Conda environment setup
source ~/miniconda3/etc/profile.d/conda.sh
CONDA_ENV="HistoSweep_python_env"    # ← Replace with your environment name
```

> 💡 To check your environment name, run `conda env list` in your terminal.
> The environment you created during installation is `histosweep` unless you renamed it.

**Step 5 — Update the User Configuration section:**

> 💡 **Running the demo?** The default values are already configured —
> no changes needed. Skip to Step 6.

For **your own images**, update the following at the top of the script:

```sh
MODE="single"                        # Options: "single" or "multi"
NUM_WORKERS=1                        # Used only for multi mode
HE_PREFIX="path/to/your/images/"     # Path to image or folder of images
OUTPUT_DIR="${HE_PREFIX%/}/HistoSweep_Output"
NEED_SCALING=True                    # Must be True for multi mode
NEED_PREPROCESS=True                 # Must be True for multi mode
```

See [Input Modes & Parameters](inputs.md) for a full description of each parameter.

**Step 6 — Set the mode:**

| `MODE` | When to Use |
|---|---|
| `"single"` | Processing one image |
| `"multi"` | Processing a folder of images |

> ⚠️ For multi mode, `NEED_SCALING` and `NEED_PREPROCESS` must both be set to `True`.

**Step 7 — Adjust the LSF resource settings (optional):**

At the top of `run_HistoSweep_job.sh`, modify the `#BSUB` directives
to match your cluster's requirements:

```sh
#BSUB -J histosweep_job               # Job name
#BSUB -q standard                     # Queue name
#BSUB -n 1                            # CPU cores (increase for multi mode)
#BSUB -R "rusage[mem=32000]"          # Memory in MB
#BSUB -W 100:00                       # Walltime (hh:mm)
```

> 💡 For multi mode with multiple workers, increase `-n` to match `NUM_WORKERS`.

**Step 8 — Submit the job:**

```sh
bsub < run_HistoSweep_job.sh
```

**Step 9 — Monitor the job:**

```sh
bjobs                        # Check job status
bpeek <job_id>               # Stream live output
```

**Step 10 — Check the logs once the job completes:**

```sh
cat logs_output/hs_output_<job_id>.log
cat logs_errors/hs_error_<job_id>.log
```

A successful run ends with:

```
✅ Job completed at: <timestamp>
```

---
## Expected Output

Results will be saved to the folder specified in `output_dir`. To verify
your results, check:

- `mask-small.png` — patch grid overview
- `mask.png` — full resolution tissue mask
- `HistoSweep_parameters.txt` — record of all settings used

> 💡 White marks retained tissue. Black marks excluded patches. Check the
> boundary of a tissue section, a nuclei-rich region, and any pale tissue
> you intend to analyze.

> 💡 To inspect the effect of debris removal, rerun with
> `--clean_background_flag False` and a fresh output directory. A fresh
> directory also prevents a cached `he.*` or `he-scaled.*` from taking
> precedence over a new input.

## Notes

- The job script automatically activates the Conda environment — you do
  not need to activate it manually before submitting.
- `OUTPUT_DIR` is automatically set to a `HistoSweep_Output/` folder
  inside your `HE_PREFIX` directory unless you override it manually.
- The script will exit immediately with an error if an invalid `MODE` is set.