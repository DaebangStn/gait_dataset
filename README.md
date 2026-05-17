# gait-datasets

Curated gait dataset analyses and supporting source material.

## Layout

- `src/gait_datasets/`: Python package code owned by this project.
- `analyses/`: runnable analysis workflows.
- `outputs/`: generated analysis outputs.
- `docs/papers/`: source papers renamed with dataset-specific filenames.
- `docs/<dataset>/`: supporting documentation for each dataset.
- `external/`: upstream or vendor source code kept separate from the Python package.

Raw upstream source data is kept outside the repository at
`/mnt/blue8T/gait-dataset-source`. The curated ResourceManager dataset tree is
`/mnt/blue8T/gait-dataset`.

## Step Length and Cadence

Run the workflows from the repository root:

```bash
uv run plot-schreiber-2019
uv run plot-tim-2022
uv run plot-van-criekinge-2023
uv run plot-step-length-cadence
```

Outputs are written to:

```text
outputs/<dataset>/step_length_cadence/
```

## Dataset Resource URIs

The project exposes a ResourceManager-style dataset namespace:

```text
@ds:schr/c3d/2014001/C4_01.c3d
@ds:schr/metadata/participants.csv
@ds:vc/healthy/SUBJ001/trial01.c3d
@ds:vc/stroke/TVC006/trial01.c3d
@ds:tim/v3d/P001/T01.mat
@ds:tim/analysis/Wsoft_27-Jan-2023.mat
```

Build the clean symlink layout and manifests with:

```bash
uv run migrate-ds-layout --target .tmp/gait-dataset
```

Build the canonical copied dataset tree with:

```bash
uv run migrate-ds-layout --target /mnt/blue8T/gait-dataset --mode copy
```

The staged `.tmp/gait-dataset` layout uses symlinks for lightweight local checks.
The `/mnt/blue8T/gait-dataset` layout contains real copied files and is the
preferred ResourceManager root.
The migrator reads raw source data from `/mnt/blue8T/gait-dataset-source` by
default, or from `GAIT_DATASET_SOURCE_ROOT` when that environment variable is set.

Current staged resource counts:

- `schr`: 1193 C3D resources
- `vc`: 789 C3D resources
- `tim`: 330 V3D-export MAT resources plus 2 analysis/selection MAT resources

## Papers

The original duplicate `paper.pdf` files were renamed as:

- `docs/papers/schreiber-2019-gait-paper.pdf`
- `docs/papers/tim-2022-biomechanics-paper.pdf`
- `docs/papers/van-criekinge-et-al-2023-paper.pdf`
