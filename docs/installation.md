# Installation

Set up the Python environment. The commands below use Python 3.11.

## Locate the Source

```sh
git clone https://github.com/amesch441-o1/HistoSweep.git
cd HistoSweep
```

There are two directories to recognize. The **repository root** holds the dependency list. Its **inner `HistoSweep/` directory** holds the Python modules, notebook, and `HE/` data. Run the installation commands from the root.

## Create the Environment


Use a Conda-enabled terminal. Conda supplies the `pyvips` Python binding and its 
matching native `libvips` library, and also installs Numba as a pre-compiled 
binary (avoiding the CMake build dependency that `pip` would require). 
The pip command installs the project's pinned scientific packages, TIFF codecs, 
and the notebook tools. The final `pip check` verifies there are no dependency 
conflicts across the mixed conda/pip environment.


```sh
conda create -n histosweep -c conda-forge python=3.11 pip pyvips
conda activate histosweep
conda install -c conda-forge numba 
python -m pip install -r requirements.txt imagecodecs jupyterlab ipykernel
python -m pip check
```

## Check the Modules and Sample Image

Change into the inner directory. The first check imports the modules used by the notebook and should print `Pipeline imports OK`. The second reads the bundled JPEG's header with libvips and should print `8448 18688` (width, then height).

```sh
cd HistoSweep
python -c "import computeMetrics, densityFiltering, textureAnalysis, ratioFiltering, generateMask, additionalPlots, imagecodecs; print('Pipeline imports OK')"
python -c "import pyvips; im = pyvips.Image.new_from_file('HE/demo/he-raw.jpg'); print(im.width, im.height)"
```


## Resolve Setup Problems

| Symptom | What to check |
| --- | --- |
| pip cannot open `requirements.txt` | Install from the outer directory alongside `README.md` and `Installation.md`. |
| Python cannot import `computeMetrics` or find `rescale.py` | Run from the inner directory containing `run_HistoSweep.ipynb`. In a notebook cell, `from pathlib import Path; print(Path.cwd())` shows the working directory. |
| Jupyter reports a missing package after the terminal checks pass | Compare `import sys; print(sys.executable)` in a notebook cell with `python -c "import sys; print(sys.executable)"` in the activated terminal. Select the registered kernel and restart it. |
| Importing `pyvips` reports a missing shared library or DLL | Activate `histosweep` and run `conda list libvips`. Conda's `pyvips` package should supply the native library in that environment. |
| The image check cannot find the file | From the inner directory, verify that `HE/demo/he-raw.jpg` is present. Extract the complete source tree to preserve the sample paths. |

Consult the [project's dependency list](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/requirements.txt), [upstream installation notes](https://github.com/amesch441-o1/HistoSweep/blob/907e70021754295716bbc2671b37a17309f78e97/Installation.md), and [pyvips installation guide](https://github.com/libvips/pyvips#conda) for package details.
