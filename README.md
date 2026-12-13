# HistoSweep tutorial

Open **[HistoSweep-preview.html](HistoSweep-preview.html)** in a browser to read the guide and inspect the notebook results. The preview includes its figures and works offline. The **Demo walkthrough** follows the sample from H&E pixels through intermediate measurements to the final tissue mask.

| What you want to do | Where to start |
| --- | --- |
| Browse the prebuilt five-page site with search | [Site home](site/index.html) |
| Read or rerun the executed example, edit the guide, or rebuild the preview | [Operating instructions](OPERATIONS.md) |
| Set up GitHub Pages or check a release | The separate `HistoSweep-publishing.pdf` guide supplied with the two ZIPs |
| Run the original HistoSweep analysis on your own images | Extract the companion `HistoSweep-main.zip` and open its `README.md` and `Installation.md` |

## Repository contents

The five Markdown pages live in `docs/`. The walkthrough images and downloadable notebook live in `docs/assets/`. The MkDocs configuration is in `mkdocs.yml`, the layout in `theme/main.html`, and the search-index builder in `docs_hooks.py`. The generated multi-page website lives in `site/` in the ZIP.

The guide follows analysis revision `907e700`. The logo, notebook source and tissue images come from HistoSweep. The overview's grid shows 16 × 16 pixel patches on a 1,152 × 832 pixel detail beginning at x = 3,264 and y = 2,608 in the source slide. [Upstream revision](https://github.com/amesch441-o1/HistoSweep/tree/907e70021754295716bbc2671b37a17309f78e97) · [Copyright and permission notice](docs/assets/HistoSweep-LICENSE.txt)
