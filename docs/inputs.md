# Input Modes & Parameters

Before running HistoSweep in any mode, configure your input folder and
parameters as described below. These settings apply to the interactive Jupyter Notebook,
Python command line scripts, and batch job submission.

---

## Input Modes

HistoSweep supports two input modes depending on how many images you
want to process.

### 🔹 Single-Image Mode

Place your image in a folder under `HE/` and name it according to the
processing stage you are starting from:

| Processing Stage | Filename |
|---|---|
| Raw (unscaled) | `he-raw.*` |
| Scaled | `he-scaled.*` |
| Preprocessed | `he.*` |

**Example folder structure:**
```
HistoSweep/
└── HE/
└── my-sample/
└── he-raw.jpg
```

### 🔹 Multi-Image Mode

Place multiple H&E images in a folder under `HE/`. The pipeline will:

- Automatically detect and process all files with compatible extensions
- Run each image independently
- Enable parallelization based on available nodes/cores

> 💡 No specific filename formatting is required for multi-image mode.

---

## Preparing Your Image Files

### Single-Image Mode

Create a folder such as `HE/specimen_A/` and place a working copy of your
RGB H&E image inside it. Name the file according to the processing stage
you are starting from:

| Your Starting Image | Example Filename | `need_scaling_flag` | `need_preprocessing_flag` |
|:---|:---|:---:|:---:|
| Original scan | `he-raw.tif` | `True` | `True` |
| Already at target resolution | `he-scaled.tif` | `False` | `True` |
| Fully prepared | `he.tif` | `False` | `False` |

**Supported file extensions:**
`.jpg`, `.png`, `.tif`, `.tiff`, `.ome.tif`, `.svs`, `.ndpi`

> ⚠️ For NDPI files, start with `he-raw.ndpi` and enable both preparation
> flags. Preserve the actual file extension when renaming a slide.

### Multi-Image Mode

Place all images directly in one folder. Each slide can keep its original
filename.

> ⚠️ Use distinct filenames — `case01.tif` and `case01.jpg` will both
> write to `HistoSweep_Output_case01/` and may conflict.

> 💡 File discovery scans the top level only and skips filenames beginning
> with `._`. Keep overview images and thumbnails in a separate folder.

## User-Defined Input Parameters

Set these parameters at the top of the notebook or script before running.

### Basic Setup, Preprocessing, and Resolution

```python
# Path prefix to your H&E image folder (inside HistoSweep directory)
HE_prefix = 'HE/demo/'

# Output directory
output_directory = "HistoSweep_Output"

# Flags for preprocessing
need_scaling_flag = False        # True if image resolution ≠ desired pixel_size (e.g. 0.5 µm)
need_preprocessing_flag = False  # True if image dimensions are not divisible by patch_size

# Image resolution parameters
pixel_size_raw = 0.5             # Microns per pixel in original image (provided by scanner metadata)
pixel_size = 0.5                 # Desired resolution (µm/pixel)
patch_size = 16                  # Size of one square patch (16x16 pixels → ~8 µm if pixel_size = 0.5)
``` 
### Additional Filtering Options
```python
# Artifact removal
density_thresh = 100             # Controls the amount of density filtering (e.g. artifact removal)

# Background cleaning for debris
clean_background_flag = True     # Set to False to retain all fibrous/adipose regions
min_size = 10                    # Minimum object size (for debris removal)
```




## Next Steps

Once your inputs are configured, choose how to run the pipeline:

- [Option 1 — Interactive Jupyter Notebook](option1-notebook.md)
- [Option 2 — Python Command Line Script](option2-command-line.md)
- [Option 3 — Batch Job Submission](option3-batch-job.md)


