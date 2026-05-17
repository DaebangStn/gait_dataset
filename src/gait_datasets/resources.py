from __future__ import annotations

import glob
import os
from pathlib import Path

from gait_datasets.paths import DATA_DIR, PROJECT_ROOT


DEFAULT_DS_ROOT = Path(os.environ.get("GAIT_DATASET_ROOT", "/mnt/blue8T/gait-dataset"))

ALIASES = {
    "schr": "schr",
    "schreiber": "schr",
    "schreiber-2019-gait": "schr",
    "vc": "vc",
    "van-criekinge": "vc",
    "van-criekinge-et-al-2023": "vc",
    "tim": "tim",
    "tim-2022-biomechanics": "tim",
}


class DatasetURIError(ValueError):
    pass


def root() -> Path:
    if DEFAULT_DS_ROOT.exists():
        return DEFAULT_DS_ROOT
    staged = PROJECT_ROOT / ".tmp" / "gait-dataset"
    if staged.exists():
        return staged
    return DATA_DIR


def parse(uri: str) -> tuple[str, str]:
    if not uri.startswith("@ds:"):
        raise DatasetURIError(f"Not a dataset URI: {uri}")

    rest = uri[len("@ds:") :]
    alias, sep, path = rest.partition("/")
    if not alias:
        raise DatasetURIError(f"Missing dataset alias: {uri}")

    canonical = ALIASES.get(alias)
    if canonical is None:
        raise DatasetURIError(f"Unknown dataset alias: {alias}")

    return canonical, path if sep else ""


def resolve(uri: str) -> Path:
    alias, path = parse(uri)
    return root() / alias / path


def exists(uri: str) -> bool:
    return resolve(uri).exists()


def list_files(pattern: str) -> list[Path]:
    alias, path_pattern = parse(pattern)
    full_pattern = root() / alias / path_pattern
    return sorted(Path(path) for path in glob.glob(str(full_pattern), recursive=True))
