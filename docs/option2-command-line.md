# Option 2: Python Command Line Script

## Overview
Run HistoSweep directly from the terminal using either the single-image
or multi-image Python script. This option is ideal if you are comfortable
with the command line, want more control over parameters than the batch
job allows, or need to run the pipeline without JupyterLab installed.

---

## Prerequisites

Complete the [Installation](installation.md) guide before continuing.
This covers cloning the repository, setting up the Conda environment,
and verifying your setup with the module and image checks.

Before running on your own images, configure your image folder and parameters as described
in [Input Modes & Parameters](inputs.md).

---

## Which Script Should I Use?

| Script | Use When |
|---|---|
| `run_HistoSweep_single.py` | You have **one** image to process |
| `run_HistoSweep_multi.py` | You have a **folder of multiple** images to process in parallel |

---

## Single Image Pipeline

### Method A: Edit the Script Directly *(Recommended for First-Time Users)*

**Step 1 — Activate the environment and move into the inner directory:**

```sh
conda activate histosweep
cd HistoSweep
```

**Step 2 — Check Directory:**

Ensure that you are in the **inner `HistoSweep/` directory**:

Expected output:

```
/your/local/path/HistoSweep/HistoSweep
```

**Step 3 — Open `run_HistoSweep_single.py` in a text editor and update
the USER CONFIGURATION section at the top of the file:**

For the **demo**, the defaults are already configured:

```python
HE_prefix = 'HE/demo/'
output_dir = 'HE/demo/HistoSweep_Output'
```

For **your own images**, replace with your paths:

```python
HE_prefix = 'path/to/your/image/folder/'
output_dir = 'path/to/your/output/'
```

> ⚠️ Keep the trailing slash in `HE_prefix`. The single-image rescaler
> appends `he-raw` directly to that string.

**Step 4 — Adjust parameters as needed:**

| Parameter | Default | Description |
|:---|:---:|:---|
| `pixel_size_raw` | `0.5` | Microns per pixel in your original image |
| `pixel_size` | `0.5` | Target pixel size after rescaling |
| `patch_size` | `16` | Size of each patch used in analysis |
| `density_thresh` | `100` | Density threshold for filtering |
| `min_size` | `10` | Minimum size to remove isolated debris |
| `need_scaling_flag` | `True` | Set to `False` if no rescaling needed |
| `need_preprocessing_flag` | `True` | Set to `False` to skip preprocessing |
| `clean_background_flag` | `True` | Set to `False` to skip background cleaning |

**Step 5 — Run the script:**

```sh
python run_HistoSweep_single.py
```

---

### Method B: Pass Arguments via Command Line

Override any parameter directly from the terminal without editing the script:

```sh
python run_HistoSweep_single.py \
    --HE_prefix 'path/to/your/image/' \
    --output_dir 'path/to/your/output/' \
    --pixel_size_raw 0.5 \
    --pixel_size 0.5 \
    --patch_size 16 \
    --density_thresh 100 \
    --min_size 10 \
    --need_scaling_flag True \
    --need_preprocessing_flag True \
    --clean_background_flag True
```

> 💡 Any argument you do not pass will fall back to the default values
> set in the USER CONFIGURATION section of the script.

---

### Expected Output

When the script runs successfully you will see:

```
******* Starting HistoSweep single image pipeline... *******
✅ HistoSweep processing complete.
```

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

---
---

## Multi Image Pipeline

Use this script to process an entire folder of images in parallel.

> ⚠️ **Important:** All images in the folder must share the same
> acquisition resolution. Split cohorts with different input resolutions
> into separate folders and run them independently.

### Preparing Your Image Folder

Place all images directly in one folder. Each slide can keep its original
filename.

> ⚠️ Use distinct filenames — `case01.tif` and `case01.jpg` will both
> write to `HistoSweep_Output_case01/` and may conflict.

> 💡 File discovery scans the top level only and skips filenames beginning
> with `._`. Keep overview images and thumbnails in a separate folder.

---

### Method A: Edit the Script Directly *(Recommended for First-Time Users)*

**Step 1 — Activate the environment and move into the inner directory:**

```sh
conda activate histosweep
cd HistoSweep
```

**Step 2 — Check Directory:**

Ensure that you are in the **inner `HistoSweep/` directory**:

Expected output:

```
/your/local/path/HistoSweep/HistoSweep
```

**Step 3 — Open `run_HistoSweep_multi.py` in a text editor and update
the USER CONFIGURATION section at the top of the file:**

For the **demo**, the defaults are already configured:

```python
HE_prefix = 'HE/demo_multi/'
output_dir = f"{HE_prefix}/HistoSweep_Output"
```

For **your own images**, replace with your paths:

```python
HE_prefix = 'path/to/your/image/folder/'
output_dir = 'path/to/your/output/'
```

**Step 4 — Set the number of parallel workers:**

```python
num_workers = 4    # Increase for faster processing if your machine allows
```

> 💡 Choose a worker count that fits your available memory and CPU
> allocation. Each worker processes one slide at a time.

**Step 5 — Adjust parameters as needed:**

| Parameter | Default | Description |
|:---|:---:|:---|
| `pixel_size_raw` | `0.5` | Microns per pixel in your original image |
| `pixel_size` | `0.5` | Target pixel size after rescaling |
| `patch_size` | `16` | Size of each patch used in analysis |
| `density_thresh` | `100` | Density threshold for filtering |
| `min_size` | `10` | Minimum size to remove isolated debris |
| `num_workers` | `4` | Number of parallel processes to run |
| `need_scaling_flag` | `True` | Recommended to keep `True` for multi mode |
| `need_preprocessing_flag` | `True` | Recommended to keep `True` for multi mode |
| `clean_background_flag` | `True` | Set to `False` to skip background cleaning |

> ⚠️ **Important:** For multi mode, keep `need_scaling_flag` and
> `need_preprocessing_flag` set to `True`. Setting either to `False`
> will run on raw images and may produce inconsistent results.

> ⚠️ Keep `--patch_size 16` for multi-image workflows. The multi-image
> runner passes the requested patch size to QC, while its preprocessing
> subprocess always uses the default of 16. Use the single-image runner
> if you need preprocessing to honor a different patch size.

**Step 6 — Run the script:**

```sh
python run_HistoSweep_multi.py
```

---

### Method B: Pass Arguments via Command Line

```sh
python run_HistoSweep_multi.py \
    --HE_prefix 'path/to/your/image/folder/' \
    --output_dir 'path/to/your/output/' \
    --num_workers 4 \
    --pixel_size_raw 0.5 \
    --pixel_size 0.5 \
    --patch_size 16 \
    --density_thresh 100 \
    --min_size 10 \
    --need_scaling_flag True \
    --need_preprocessing_flag True \
    --clean_background_flag True
```

---

### Expected Output

When the script runs successfully you will see:

```
******* Starting HistoSweep MULTI image pipeline... *******
Input dir: path/to/your/image/folder/
Found X compatible image(s).
Output dir: path/to/your/output/
Workers: 4
✅ HistoSweep MULTI processing complete.
```

Each slide gets its own subdirectory inside `output_dir`, with its own
masks and parameter file. For example, running the demo will produce:

```
results/demo_multi/
├── HistoSweep_Output_image_A/
├── HistoSweep_Output_image_B/
├── HistoSweep_Output_image_C/
└── HistoSweep_Output_image_D/
```

---
---

## Troubleshooting

**Missing package error:**
Make sure all packages are installed correctly:

```sh
conda install libvips
pip install pyvips
conda install -c conda-forge imagecodecs
conda install tifffile
pip install -r requirements.txt
```

**No images found error:**

```
❌ No images found. Exiting.
```

Make sure `HE_prefix` points to a folder containing supported image
formats (`.tif`, `.svs`, `.ndpi`, etc.) and that filenames do not
start with `._`.

**Wrong image path:**
Make sure `HE_prefix` points to the correct folder containing your
H&E image files and includes a trailing slash.

**Permission error on output folder:**
Make sure you have write permissions to the `output_dir` location.

**Multi mode warning:**

```
⚠️ For multi mode, need_scaling_flag and need_preprocessing_flag should be True.
```

Set both flags back to `True` in the USER CONFIGURATION section or pass
them as command line arguments.