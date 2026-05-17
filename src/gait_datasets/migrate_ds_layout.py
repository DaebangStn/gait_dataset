from __future__ import annotations

import argparse
import csv
import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE_DATA = Path("/mnt/blue8T/gait-dataset-source")
SOURCE_DATA = Path(os.environ.get("GAIT_DATASET_SOURCE_ROOT", DEFAULT_SOURCE_DATA))
if not SOURCE_DATA.exists():
    SOURCE_DATA = PROJECT_ROOT / "data"
SOURCE_DOCS = PROJECT_ROOT / "docs"
DEFAULT_TARGET = Path("/mnt/blue8T/gait-dataset")


@dataclass(frozen=True)
class ResourceRow:
    dataset: str
    group: str
    subject: str
    condition: str
    trial: str
    trial_kind: str
    uri: str
    path: Path
    source_path: Path
    source_filename: str


def place_resource(dst: Path, src: Path, mode: str) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    src = src.resolve()
    if mode == "copy":
        if dst.is_symlink():
            dst.unlink()
        if dst.exists() and dst.is_dir():
            raise FileExistsError(f"Refusing to replace existing directory: {dst}")
        if dst.exists():
            dst_stat = dst.stat()
            src_stat = src.stat()
            if dst_stat.st_size == src_stat.st_size and dst_stat.st_mtime_ns == src_stat.st_mtime_ns:
                return
        shutil.copy2(src, dst)
        return

    if mode == "symlink":
        if dst.is_symlink():
            if dst.resolve() == src:
                return
            dst.unlink()
        if dst.exists():
            raise FileExistsError(f"Refusing to replace existing non-symlink: {dst}")
        dst.symlink_to(src)
        return

    raise ValueError(f"Unknown migration mode: {mode}")


def write_manifest(path: Path, rows: list[ResourceRow]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "dataset",
        "group",
        "subject",
        "condition",
        "trial",
        "trial_kind",
        "uri",
        "path",
        "source_path",
        "source_filename",
    ]
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "dataset": row.dataset,
                    "group": row.group,
                    "subject": row.subject,
                    "condition": row.condition,
                    "trial": row.trial,
                    "trial_kind": row.trial_kind,
                    "uri": row.uri,
                    "path": str(row.path),
                    "source_path": str(row.source_path),
                    "source_filename": row.source_filename,
                }
            )


def link_doc(src: Path, dst: Path, mode: str) -> None:
    if src.exists():
        place_resource(dst, src, mode)


def clean_generated_links(root: Path) -> None:
    if not root.exists():
        return

    for path in sorted(root.rglob("*"), reverse=True):
        if path.is_symlink():
            path.unlink()
        elif path.is_dir():
            try:
                path.rmdir()
            except OSError:
                pass


def migrate_schreiber(target: Path, mode: str) -> list[ResourceRow]:
    dataset = "schr"
    source_root = (
        SOURCE_DATA
        / "schreiber-2019-gait"
        / "c3d"
        / "A multimodal dataset of human gait at different walking speeds"
    )
    pattern = re.compile(r"(?P<subject>\d{7})_(?P<label>(?:C[1-5]_\d+)|ST)\.c3d$")

    rows: list[ResourceRow] = []
    for source_path in sorted(source_root.rglob("*.c3d")):
        match = pattern.match(source_path.name)
        if match is None:
            continue

        subject = match.group("subject")
        label = match.group("label")
        dst = target / dataset / "c3d" / subject / f"{label}.c3d"
        place_resource(dst, source_path, mode)

        if label == "ST":
            condition = "ST"
            trial = ""
            trial_kind = "static"
        else:
            condition, trial = label.split("_", 1)
            trial_kind = "dynamic"

        rows.append(
            ResourceRow(
                dataset=dataset,
                group="",
                subject=subject,
                condition=condition,
                trial=trial,
                trial_kind=trial_kind,
                uri=f"@ds:{dataset}/c3d/{subject}/{label}.c3d",
                path=dst,
                source_path=source_path.resolve(),
                source_filename=source_path.name,
            )
        )

    link_doc(SOURCE_DOCS / "papers" / "schreiber-2019-gait-paper.pdf", target / dataset / "paper.pdf", mode)
    metadata_sources = [
        (
            SOURCE_DOCS / "schreiber-2019-gait" / "participants.csv",
            target / dataset / "metadata" / "participants.csv",
            "@ds:schr/metadata/participants.csv",
            "metadata",
        ),
        (
            SOURCE_DOCS / "schreiber-2019-gait" / "anthropometric-and-demographic-information.pdf",
            target / dataset / "docs" / "anthropometric-and-demographic-information.pdf",
            "@ds:schr/docs/anthropometric-and-demographic-information.pdf",
            "documentation",
        ),
    ]
    for source_path, dst, uri, trial_kind in metadata_sources:
        if not source_path.exists():
            continue
        place_resource(dst, source_path, mode)
        rows.append(
            ResourceRow(
                dataset=dataset,
                group="",
                subject="",
                condition="",
                trial="",
                trial_kind=trial_kind,
                uri=uri,
                path=dst,
                source_path=source_path.resolve(),
                source_filename=source_path.name,
            )
        )
    return rows


def vc_subject(raw: str) -> str:
    match = re.search(r"(\d+)$", raw)
    if match is None:
        return raw
    prefix = re.sub(r"\d+$", "", raw)
    return f"{prefix}{int(match.group(1)):03d}"


def vc_sort_key(path: Path) -> tuple[int, str]:
    stem = path.stem
    match = re.search(r"\((\d+)\)$", stem)
    if match:
        return int(match.group(1)), stem
    number_match = re.search(r"(\d+)$", stem)
    if number_match:
        return int(number_match.group(1)), stem
    return 10_000, stem


def vc_is_calibration(path: Path) -> bool:
    stem = path.stem.lower()
    return "cal" in stem or stem.endswith("(0)")


def migrate_van_criekinge(target: Path, mode: str) -> list[ResourceRow]:
    dataset = "vc"
    groups = {
        "healthy": SOURCE_DATA
        / "van-criekinge-et-al-2023"
        / "c3d_healthy"
        / "138_HealthyPiG_10.05",
        "stroke": SOURCE_DATA
        / "van-criekinge-et-al-2023"
        / "c3d_stroke"
        / "50_StrokePiG",
    }

    rows: list[ResourceRow] = []
    for group, source_root in groups.items():
        subject_files: dict[str, list[Path]] = {}
        for source_path in source_root.rglob("*.c3d"):
            subject_files.setdefault(vc_subject(source_path.parent.name), []).append(source_path)

        for subject in sorted(subject_files):
            files = sorted(subject_files[subject], key=vc_sort_key)
            calibration_files = [path for path in files if vc_is_calibration(path)]
            dynamic_files = [path for path in files if not vc_is_calibration(path)]

            for calibration_index, source_path in enumerate(calibration_files, start=1):
                filename = "calibration.c3d" if len(calibration_files) == 1 else f"calibration{calibration_index:02d}.c3d"
                dst = target / dataset / group / subject / filename
                place_resource(dst, source_path, mode)

                rows.append(
                    ResourceRow(
                        dataset=dataset,
                        group=group,
                        subject=subject,
                        condition="",
                        trial="",
                        trial_kind="calibration",
                        uri=f"@ds:{dataset}/{group}/{subject}/{filename}",
                        path=dst,
                        source_path=source_path.resolve(),
                        source_filename=source_path.name,
                    )
                )

            for trial_index, source_path in enumerate(dynamic_files, start=1):
                filename = f"trial{trial_index:02d}.c3d"
                trial = f"{trial_index:02d}"
                trial_kind = "dynamic"
                dst = target / dataset / group / subject / filename
                place_resource(dst, source_path, mode)

                rows.append(
                    ResourceRow(
                        dataset=dataset,
                        group=group,
                        subject=subject,
                        condition="",
                        trial=trial,
                        trial_kind=trial_kind,
                        uri=f"@ds:{dataset}/{group}/{subject}/{filename}",
                        path=dst,
                        source_path=source_path.resolve(),
                        source_filename=source_path.name,
                    )
                )

    link_doc(SOURCE_DOCS / "papers" / "van-criekinge-et-al-2023-paper.pdf", target / dataset / "paper.pdf", mode)
    return rows


def migrate_tim(target: Path, mode: str) -> list[ResourceRow]:
    dataset = "tim"
    v3d_root = (
        SOURCE_DATA
        / "tim-2022-biomechanics"
        / "figshare"
        / "Level 3 - MATLAB files"
        / "V3D exported data"
    )
    v3d_pattern = re.compile(r"p(?P<subject>\d+)export_T(?P<trial>\d+)\.mat$", re.IGNORECASE)
    sources = [
        (
            SOURCE_DATA / "tim-2022-biomechanics" / "analysis" / "Wsoft_27-Jan-2023.mat",
            target / dataset / "analysis" / "Wsoft_27-Jan-2023.mat",
            "@ds:tim/analysis/Wsoft_27-Jan-2023.mat",
        ),
        (
            SOURCE_DATA / "tim-2022-biomechanics" / "selection" / "5strides_heelstrikes.mat",
            target / dataset / "selection" / "5strides_heelstrikes.mat",
            "@ds:tim/selection/5strides_heelstrikes.mat",
        ),
    ]

    rows: list[ResourceRow] = []
    for source_path in sorted(v3d_root.rglob("*.mat")):
        match = v3d_pattern.match(source_path.name)
        if match is None:
            continue

        subject = f"P{int(match.group('subject')):03d}"
        trial = f"T{int(match.group('trial')):02d}"
        dst = target / dataset / "v3d" / subject / f"{trial}.mat"
        place_resource(dst, source_path, mode)
        rows.append(
            ResourceRow(
                dataset=dataset,
                group="",
                subject=subject,
                condition="",
                trial=trial,
                trial_kind="v3d_export",
                uri=f"@ds:{dataset}/v3d/{subject}/{trial}.mat",
                path=dst,
                source_path=source_path.resolve(),
                source_filename=source_path.name,
            )
        )

    for source_path, dst, uri in sources:
        if not source_path.exists():
            continue
        place_resource(dst, source_path, mode)
        rows.append(
            ResourceRow(
                dataset=dataset,
                group="",
                subject="",
                condition="",
                trial="",
                trial_kind="summary",
                uri=uri,
                path=dst,
                source_path=source_path.resolve(),
                source_filename=source_path.name,
            )
        )

    link_doc(SOURCE_DOCS / "papers" / "tim-2022-biomechanics-paper.pdf", target / dataset / "paper.pdf", mode)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Build clean @ds dataset layout.")
    parser.add_argument("--target", type=Path, default=DEFAULT_TARGET)
    parser.add_argument("--mode", choices=["symlink", "copy"], default="symlink")
    args = parser.parse_args()

    target = args.target
    target.mkdir(parents=True, exist_ok=True)

    migrations = {
        "schr": migrate_schreiber,
        "vc": migrate_van_criekinge,
        "tim": migrate_tim,
    }

    total = 0
    for name, migrate in migrations.items():
        clean_generated_links(target / name)
        rows = migrate(target, args.mode)
        write_manifest(target / name / "manifest.csv", rows)
        total += len(rows)
        print(f"{name}: {len(rows)} resources")

    print(f"target: {target}")
    print(f"mode: {args.mode}")
    print(f"total: {total} resources")


if __name__ == "__main__":
    main()
