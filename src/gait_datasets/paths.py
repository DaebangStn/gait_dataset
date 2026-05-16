from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
DOCS_DIR = PROJECT_ROOT / "docs"
EXTERNAL_DIR = PROJECT_ROOT / "external"


def dataset_data_dir(dataset: str) -> Path:
    return DATA_DIR / dataset


def dataset_output_dir(dataset: str, analysis: str) -> Path:
    return OUTPUTS_DIR / dataset / analysis

