# gait-datasets

Curated gait dataset analyses and supporting source material.

## Layout

- `src/gait_datasets/`: Python package code owned by this project.
- `analyses/`: runnable analysis workflows.
- `data/`: dataset-specific raw and intermediate data.
- `outputs/`: generated analysis outputs.
- `docs/papers/`: source papers renamed with dataset-specific filenames.
- `docs/<dataset>/`: supporting documentation for each dataset.
- `external/`: upstream or vendor source code kept separate from the Python package.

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

## Papers

The original duplicate `paper.pdf` files were renamed as:

- `docs/papers/schreiber-2019-gait-paper.pdf`
- `docs/papers/tim-2022-biomechanics-paper.pdf`
- `docs/papers/van-criekinge-et-al-2023-paper.pdf`
