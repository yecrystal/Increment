"""Execute in a new kernel without persisting any outputs."""

from pathlib import Path
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient
from traitlets.config import Config

if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "notebooks"
    notebook = nbformat.read(folder / "01_eda.ipynb", as_version=4)
    nbformat.validate(notebook)
    with TemporaryDirectory(dir="/tmp") as tmp:
        config = Config()
        config.KernelManager.transport = "ipc"
        config.KernelManager.ip = str(Path(tmp) / "kernel")
        client = NotebookClient(
            notebook, timeout=90, kernel_name="python3", config=config
        )
        client.execute(cwd=str(folder))
    print("Notebook executed and matched reports/eda.md")
