Code your own accelerator with **[Xsuite](https://xsuite.readthedocs.io)**, the CERN beam-physics package used in the course. Each scenario is a Jupyter notebook: theory recap with links to the site, runnable code, and exercises with hidden solutions.

**How to run them**

- **Open in Colab**: runs in your browser on Google's servers, nothing to install (a Google account is needed). The first cell installs Xsuite; the first run takes 1–2 minutes because Xsuite compiles its kernels.
- **Locally**: `pip install xsuite==0.70.0 matplotlib jupyter`, download the notebook and open it with Jupyter.

The notebooks are tested with Xsuite 0.70 (xtrack 0.120). The linac scenarios cover transport lines and matching; RFQ/DTL dynamics with space charge is outside Xsuite's scope.
