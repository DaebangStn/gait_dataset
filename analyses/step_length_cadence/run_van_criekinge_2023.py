from __future__ import annotations

import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from gait_datasets.datasets.van_criekinge_2023 import main


if __name__ == "__main__":
    main()

