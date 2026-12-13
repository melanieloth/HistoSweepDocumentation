# HistoSweep

HistoSweep is an optimized, unsupervised, and computationally efficient tool designed 
to perform a full quality sweep filtering procedure for H&E histology images. It 
identifies high-quality superpixels for downstream spatial transcriptomics and image 
analysis, with major improvements in speed, memory efficiency, and platform flexibility.

---

## Supported Image Formats

HistoSweep is compatible with the following image formats:

| Format | Extension |
|---|---|
| TIFF | `.tif` / `.tiff` |
| OME-TIFF | `.ome.tif` |
| SVS | `.svs` |
| NDPI | `.ndpi` |
| PNG | `.png` |
| JPEG | `.jpg` |

---

## Installation

Before running HistoSweep, set up the conda environment with all required dependencies.

[→ Installation Guide](installation.md)

---

---

## How to Use HistoSweep

Before running, configure your image folder and parameters:
[→ Input Modes & Parameters](inputs.md)

You can run HistoSweep in one of three ways. Choose the option that best fits your 
workflow:

| Option | Best For | Guide |
|---|---|---|
| **Interactive Jupyter Notebook** | First-time users & exploration | [Get Started →](option1-notebook.md) |
| **Python Command Line Script** | Flexible single or multi-image runs | [Get Started →](option2-command-line.md) |
| **Batch Job Submission** | HPC / cluster environments | [Get Started →](option3-batch-job.md) |

---

### 1. Interactive Jupyter Notebook
*(Recommended for First-Time Users)*

Run `Run_HistoSweep.ipynb` for an interactive, step-by-step demo of the pipeline.

[→ Open the Jupyter Notebook Guide](option1-notebook.md)

---

### 2. Python Command Line Script

Run `run_HistoSweep_single.py` or `run_HistoSweep_multi.py` depending on the mode.

[→ Open the Command Line Guide](option2-command-line.md)

---

### 3. Batch Job Submission

Run `bsub < run_HistoSweep_job.sh` and select `mode='single'` or `mode='multi'`.

[→ Open the Batch Job Guide](option3-batch-job.md)

---


   
## Explore the guide

<div class="guide-grid">
<a class="guide-link" href="installation.html"><span class="guide-icon"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="m6.5 9 3 3-3 3M12.5 15h4"/></svg></span><span><strong>Installation</strong><small>Set up Python and verify the slide reader.</small></span><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg></a>
<a class="guide-link" href="reference.html"><span class="guide-icon"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6h5m4 0h7M4 12h9m4 0h3M4 18h2m4 0h10"/><circle cx="11" cy="6" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="8" cy="18" r="2"/></svg></span><span><strong>Pipeline reference</strong><small>Look up filters, parameter units, and files.</small></span><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg></a>
</div>

