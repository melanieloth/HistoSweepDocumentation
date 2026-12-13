# Operate the HistoSweep tutorial

## Open the guide

Extract **HistoSweep-tutorial-main.zip**. Open `HistoSweep-tutorial-main/HistoSweep-preview.html` in a browser for the self-contained guide. Its figures travel with the HTML file. To use the full five-page site, including documentation search, open `HistoSweep-tutorial-main/site/index.html` with the rest of the extracted folder beside it.

Choose **Demo walkthrough** to inspect the intermediate results and final mask from the executed notebook. The browser can display these saved outputs offline. A Python environment is only needed to rerun the analysis or rebuild the website.

## Rerun the worked example

Extract **HistoSweep-main.zip** under the same parent directory. The tutorial ZIP holds the illustrated notebook. The analysis ZIP supplies HistoSweep's Python modules and the original input slide.

| Path from the common extraction directory | Contents |
| --- | --- |
| `HistoSweep-tutorial-main/docs/assets/HistoSweep-worked-example.ipynb` | Executed worked example with saved inline figures |
| `HistoSweep-main/HistoSweep/` | Analysis scripts and original full-slide notebook |
| `HistoSweep-main/HistoSweep/HE/demo/he-raw.jpg` | Original H&E image |

The worked example expresses the filtering stages in NumPy and Pillow. It reads the full slide and saves the intermediate figures and final mask in the notebook. For the upstream pipeline that uses libvips, Numba and scikit-learn, see the companion analysis repository's `README.md` and `Installation.md`. Its original notebook is `HistoSweep-main/HistoSweep/run_HistoSweep.ipynb`.

To preserve the original outputs for comparison, duplicate the notebook as `my-run.ipynb` in the same `docs/assets/` directory. In an activated Python 3.12 environment, run the following from the **tutorial root**.

```sh
python -m pip install numpy==2.3.5 Pillow==13.0.0 jupyterlab ipykernel
python -m ipykernel install --sys-prefix --name histosweep-worked --display-name "Python (HistoSweep worked example)"
python -m jupyterlab docs/assets/my-run.ipynb
```

Choose **Python (HistoSweep worked example)**, then **Run → Run All Cells**. The example looks for `HE/demo/he-raw.jpg` in the extracted sibling analysis repository. For a different extraction layout, set `raw_override` in the first code cell to the full path of the JPEG.

Save the notebook when the final cell finishes. Inspect the intermediate panels and the final tissue mask, where white indicates a retained patch. Read the files in `HistoSweep-tutorial-main/worked-output/` under the tutorial root. The upstream example's `HistoSweep_Output.zip` is a Git LFS reference in the source archive. This worked example reads the JPEG directly.

## Edit and rebuild the site

Run all commands in this section from `HistoSweep-tutorial-main/`, where `mkdocs.yml` lives. The release workflow uses Python 3.12. In an activated Python virtual environment, install the documentation dependencies.

```sh
python -m pip install -r docs/requirements.txt
```

When publishing a fresh run, save the executed notebook as `docs/assets/HistoSweep-worked-example.ipynb`. Copy `run-input.png`, `run-intermediates.png` and `run-mask.png` from `worked-output/` into `docs/assets/`. Copy `mask-small.png` there as `run-mask-small.png` and `mask.png` as `run-mask-full.png`. Update the reported counts in `docs/index.md` and `docs/tutorial.md` from the new run. The site check compares the displayed figures with the notebook’s inline PNGs byte for byte.

Edit the Markdown in `docs/`, the figures and downloadable notebook in `docs/assets/`, or the page layout in `theme/main.html`. Build and check the hosted version, then refresh the single-file export.

```sh
python -m mkdocs build --strict
python scripts/check_site.py site
python scripts/build_preview.py site HistoSweep-preview.html
```

The ZIP includes the generated `site/` and single-file HTML. Run the commands above again after changing the sources. To preview through a local server, run the following command from the same directory. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in a browser. Stop the server with Ctrl+C.

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory site
```

On Windows, PowerShell 7 can use its built-in Markdown renderer when MkDocs is unavailable. Run `pwsh -File ./build-local.ps1`, followed by the checker and single-file export commands above. To prepare a fully offline MkDocs build on another machine, use Python 3.12 on a connected machine with the same OS and CPU architecture to collect wheels.

```sh
python -m pip download --only-binary=:all: --dest wheelhouse -r docs/requirements.txt
```

Copy `wheelhouse/` to the extracted tutorial root and install with `python -m pip install --no-index --find-links wheelhouse -r docs/requirements.txt`.

## Check the result and troubleshoot

| Symptom | What to check |
| --- | --- |
| A preview has missing styling, links or images | Extract the full tutorial ZIP. Open the single-file preview to view a portable copy, or keep `site/index.html` alongside the other HTML pages and the entire `site/assets/` tree. |
| The built page still shows an old result | Rebuild from `docs/`, regenerate the portable preview, and refresh the file or local server tab you intended to inspect. |
| The kernel cannot find the demo image | Confirm both ZIPs are fully extracted into sibling folders or set the raw JPEG path in the notebook. |
| A download opens as plain JSON | Save the file with its `.ipynb` extension and open it in JupyterLab. |
| Web links or search entries point to missing content | Run `python scripts/check_site.py site`. Fix the corresponding Markdown or asset paths under `docs/`, rebuild, and run the check again. |

Before distributing a changed guide, open **Demo walkthrough** in the rebuilt website, inspect its mask and intermediate figures, and download the notebook. Confirm they show the same run. Check search with `mask-small.png` and open a result. Open the single-file preview separately and verify that its figures display.

For GitHub Pages setup, automatic publication and release checks, follow the separate `HistoSweep-publishing.pdf` supplied alongside the repository ZIPs.
