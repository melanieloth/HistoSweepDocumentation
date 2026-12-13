# Pipeline reference

HistoSweep makes one keep-or-remove decision per square patch of the processed H&E image. The final PNGs use **white (255) for retained patches** and **black (0) for excluded patches**.

## Follow a patch through filtering

| Stage | How the implementation makes its decision |
| --- | --- |
| Measure intensity and variation | For each patch, compute the standard deviation across its RGB values and the mean of each color channel. Combine the three means using channel variances measured across the slide as weights. |
| Find unusual patches | Bin the weighted intensity and standard deviation in a 2D histogram. A patch becomes a candidate if its bin's smoothed count falls below `density_thresh`. Density here measures how common that appearance is across the slide. |
| Refine candidates by texture | Screen out green, near-gray, and very bright candidates. For the remaining candidates, measure energy, homogeneity, and entropy from horizontal pairs of grayscale pixels. Fit a four-component Gaussian mixture and rescue the two clusters with the lowest average `energy + homogeneity − entropy`. |
| Apply the ratio threshold | Rescale variation and weighted intensity to [1, 2], divide variation by intensity, then rescale the ratio to [0, 1]. Fit Otsu's threshold using patches that survived the previous stage and have ratios below their 90th percentile. Flag patches whose ratio falls below the fitted threshold. |
| Clean the mask | Exclude patches flagged by either filter. With background cleaning enabled, remove connected groups of retained patches smaller than `min_size`. Neighbors sharing an edge or a corner count as connected. |

The names of the texture clusters are arbitrary. A patch rescued during texture analysis can still be excluded by the ratio cutoff or by cleanup. For an illustrated example of this distinction in kidney tissue, see [Figure 2 of the methods paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12889531/).

## Settings and units

| Setting | Single-image demo | How to use it |
| --- | --- | --- |
| `pixel_size_raw` | `0.5` µm/pixel | Supply the original scanner resolution when rescaling an image. |
| `pixel_size` | `0.5` µm/pixel | Set the target resolution of the image used to construct the grid. |
| `patch_size` | `16` pixels | Set the width of each square. Its physical width is `patch_size × pixel_size`. |
| `need_scaling_flag` | `True` | Run the rescaling stage. The bundled raw demo uses a scale factor of 1. |
| `need_preprocessing_flag` | `True` | Pad the bottom and right edges with white to a multiple of `patch_size ** 2` pixels in each dimension. At the default patch size this multiple is 256. |
| `density_thresh` | `100` | Raise the cutoff to send more patches to color and texture screening. Its units are smoothed histogram counts. |
| `clean_background_flag` | `True` | Enable removal of small connected components. Turning it off preserves islands that survived the two earlier filters. |
| `min_size` | `10` patches | Set the minimum retained component size when cleanup is enabled. A component of exactly ten patches survives the default setting. |

At the demo settings, each patch spans 8 µm on each side and covers 64 µm². A ten-patch component covers 640 µm². Doubling the patch width quadruples this area even if you leave `min_size` unchanged.

## Read the output files

| File in the run's output directory | What to inspect |
| --- | --- |
| `mask-small.png` | One grayscale pixel per patch. Use this file to index patch-level features or count retained patches. |
| `mask.png` | One grayscale pixel per processed image pixel. Each patch decision fills a `patch_size × patch_size` block. Overlay this on the scaled, padded image. |
| `HistoSweep_parameters.txt` | The resolution, patch width, input processing flags, and filtering settings recorded for this run. |
| `AdditionalPlots/textureAnalysis_plots/` | When texture analysis reaches clustering, three `glcm_*_map_colored.png` images show energy, homogeneity, and entropy for the candidate subset. |

For a processed image 3,200 pixels wide by 1,600 pixels high and a patch width of 16, the small mask is 200 columns by 100 rows. Row 2, column 3 covers image rows 32 through 47 and columns 48 through 63, using zero-based indexing. For measurements on the original scan, account for the scale change and omit the added margins.

To measure the fraction of retained patches, run the following from the inner `HistoSweep` directory after the single-image demo. The denominator includes the full processed grid, including background and padding.

```python
from pathlib import Path

import numpy as np
from PIL import Image

output = Path("HE/demo/HistoSweep_Output")
with Image.open(output / "mask-small.png") as image:
    retained = np.asarray(image) == 255

print(f"{retained.sum():,} of {retained.size:,} patches retained ({retained.mean():.1%})")
```

## When a small crop fails

The density histogram uses `int(number_of_patches * 0.00005)` bins per axis. With fewer than 20,000 patches this is zero and histogram construction fails. Use the bundled full demo image for a first run. Even above that minimum, a nearly uniform crop can leave too few distinct texture features for a four-component mixture or too few surviving ratios for Otsu's threshold. Compare output on a larger, more varied field before interpreting such a failure.

## Implementation sources

These links point to the version used for this guide, commit `907e700`.

- [Single-image runner](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/HistoSweep/HistoSweep_single.py) and [preprocessing](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/HistoSweep/preprocess.py)
- [Patch measurements](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/HistoSweep/computeMetrics.py) and [density filtering](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/HistoSweep/densityFiltering.py)
- [Color and texture analysis](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/HistoSweep/textureAnalysis.py) and [ratio filtering](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/HistoSweep/ratioFiltering.py)
- [Final mask construction](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/HistoSweep/generateMask.py) and [parameter recording](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/HistoSweep/saveParameters.py)
