# Option 1: Interactive Jupyter Notebook
*(Recommended for First-Time Users)*

## Overview
The Jupyter Notebook provides a step-by-step interactive walkthrough of the
full HistoSweep pipeline — ideal if you are running it for the first time.
It guides you through each stage of the quality filtering process with
inline explanations and visual outputs.

---

## Prerequisites

Complete the [Installation](installation.md) guide before continuing.
This covers cloning the repository, setting up the Conda environment,
and verifying your setup with the module and image checks.

Before running on your own images, configure your image folder and parameters as described
in [Input Modes & Parameters](inputs.md).

---



## How to Launch

**Step 1 — Activate the environment and move into the inner directory:**

```sh
conda activate histosweep
cd HistoSweep
```

**Step 2 — Check Directory:**

Ensure that you are in the **inner `HistoSweep/` directory**

Expected output:

```lua
/your/local/path/HistoSweep/HistoSweep
```

**Step 3 — Register the kernel and launch JupyterLab:**

```sh
python -m ipykernel install --sys-prefix --name histosweep --display-name "Python (HistoSweep)"
jupyter lab run_HistoSweep.ipynb
```


**Step 4 — Select the correct kernel:**

When the notebook opens, select **Python (HistoSweep)** from the kernel picker in the top-right corner of JupyterLab.

**Step 5 —**  Run all cells from top to bottom.


---

## Notebook Preview

[View on GitHub](https://github.com/amesch441-o1/HistoSweep/blob/main/HistoSweep/run_HistoSweep.ipynb)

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
