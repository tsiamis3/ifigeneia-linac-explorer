"""Small helpers to write the Xsuite playground notebooks from Python.

Each notebook is a list of cells built with md(), code() and solution().
Solution cells are hidden in Colab (form view) and can be opened with one click.
"""
import nbformat as nbf

XSUITE_PIN = "xsuite==0.70.0"
SITE = "https://tsiamis3.github.io/ifigeneia-linac-explorer/"
REPO = "tsiamis3/ifigeneia-linac-explorer"


def md(text):
    return nbf.v4.new_markdown_cell(text.strip("\n"))


def code(src):
    return nbf.v4.new_code_cell(src.strip("\n"))


def solution(src, title="Solution (click to show)"):
    c = nbf.v4.new_code_cell(f"# @title {title}\n" + src.strip("\n"))
    c.metadata["cellView"] = "form"
    c.metadata["tags"] = ["solution"]
    return c


def colab_url(name):
    return f"https://colab.research.google.com/github/{REPO}/blob/main/notebooks/{name}.ipynb"


def header(name, title, goals, theory):
    """Title cell with an 'Open in Colab' badge, goals and links to the theory pages."""
    links = "\n".join(f"- [{label}]({SITE}{href})" for label, href in theory)
    goals_md = "\n".join(f"- {g}" for g in goals)
    return md(f"""
# {title}

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)]({colab_url(name)})

Part of the **Accelerator Design Reference** playground ([site]({SITE}playground.html)).

**You will learn to**
{goals_md}

**Theory on the site**
{links}

Run the cells from top to bottom (Shift+Enter). Exercises are marked ✏️; their solutions are hidden in cells titled *Solution*.
""")


SETUP = f"""
# @title Setup: run this cell first (on Colab it installs Xsuite, ~1–2 min the first time)
import sys
if 'google.colab' in sys.modules:
    !pip install -q {XSUITE_PIN}
import warnings
warnings.filterwarnings('ignore', category=FutureWarning)
import numpy as np
import matplotlib.pyplot as plt
import xtrack as xt
plt.rcParams['figure.figsize'] = (9, 3.6)
print('xtrack', xt.__version__)
"""


def setup_cell():
    c = code(SETUP)
    c.metadata["cellView"] = "form"
    return c


def write(path, cells):
    nb = nbf.v4.new_notebook()
    nb.cells = cells
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.metadata["language_info"] = {"name": "python"}
    nb.metadata["colab"] = {"provenance": [], "toc_visible": True}
    nbf.write(nb, path)
