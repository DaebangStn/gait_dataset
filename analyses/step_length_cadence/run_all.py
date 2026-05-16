from __future__ import annotations

import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from gait_datasets.datasets import schreiber_2019, tim_2022, van_criekinge_2023


def main() -> None:
    schreiber_2019.main()
    tim_2022.main()
    van_criekinge_2023.main()


if __name__ == "__main__":
    main()

