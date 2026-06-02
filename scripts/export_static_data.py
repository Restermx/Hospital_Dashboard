from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable


if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import static_service
from scripts.static_database import set_database_path


REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = REPO_ROOT.parent

ModuleExporter = Callable[[str | None], dict[str, Any]]

MODULE_EXPORTERS: dict[str, ModuleExporter] = {
    "hospital-overview": static_service.get_hospital_overview,
    "patient-flow": static_service.get_patient_flow,
    "quality-alert": static_service.get_quality_alert,
    "inventory": static_service.get_inventory,
    "finance": static_service.get_finance,
    "governance-overview": static_service.get_governance_overview,
}


def department_key(_department: str, index: int) -> str:
    return f"dept-{index:03d}"


def snapshot_relative_path(
    module_name: str,
    month: str,
    department_file_key: str | None = None,
) -> str:
    if module_name == "dept-performance":
        file_name = department_file_key or "all"
        return f"modules/{module_name}/{month}/{file_name}.json"
    return f"modules/{module_name}/{month}.json"


def write_json(output_dir: Path, relative_path: str, payload: Any) -> str:
    target = output_dir / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return relative_path.replace("\\", "/")


def export_snapshots(
    db_path: str | Path,
    raw_data_dir: str | Path,
    output_dir: str | Path,
) -> list[str]:
    db_path = Path(db_path).expanduser().resolve()
    raw_data_dir = Path(raw_data_dir).expanduser().resolve()
    output_dir = Path(output_dir).expanduser().resolve()

    if not db_path.is_file():
        raise FileNotFoundError(f"SQLite warehouse not found: {db_path}")
    if not raw_data_dir.is_dir():
        raise FileNotFoundError(
            f"Governance report directory not found: {raw_data_dir}"
        )

    set_database_path(db_path)
    static_service.set_raw_data_dir(raw_data_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    generated_files: list[str] = []
    filters = static_service.get_filters()
    department_keys = {
        department: department_key(department, index)
        for index, department in enumerate(filters["departments"], start=1)
    }
    filters["departmentKeys"] = department_keys

    generated_files.append(write_json(output_dir, "filters.json", filters))
    generated_files.append(
        write_json(output_dir, "refresh-info.json", static_service.get_refresh_info())
    )

    for month in filters["months"]:
        generated_files.append(
            write_json(
                output_dir,
                f"summary/{month}.json",
                static_service.get_dashboard_summary(month),
            )
        )

        for module_name, exporter in MODULE_EXPORTERS.items():
            generated_files.append(
                write_json(
                    output_dir,
                    snapshot_relative_path(module_name, month),
                    exporter(month),
                )
            )

        generated_files.append(
            write_json(
                output_dir,
                snapshot_relative_path("dept-performance", month),
                static_service.get_dept_performance(month),
            )
        )
        for department, file_key in department_keys.items():
            generated_files.append(
                write_json(
                    output_dir,
                    snapshot_relative_path("dept-performance", month, file_key),
                    static_service.get_dept_performance(month, department),
                )
            )

    manifest = {
        "generatedAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "source": "Local simulated SQLite warehouse",
        "months": filters["months"],
        "departments": filters["departments"],
        "files": sorted(generated_files),
    }
    generated_files.append(write_json(output_dir, "manifest.json", manifest))
    return generated_files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Export static JSON snapshots for the public hospital dashboard demo."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=SOURCE_ROOT / "fy_hospital_dw.db",
        help="Path to the local SQLite warehouse.",
    )
    parser.add_argument(
        "--raw-data-dir",
        type=Path,
        default=SOURCE_ROOT / "FY_Hospital_Raw_Data",
        help="Path to local governance report files.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "public" / "data",
        help="Directory for generated JSON snapshots.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        generated_files = export_snapshots(
            db_path=args.db,
            raw_data_dir=args.raw_data_dir,
            output_dir=args.output,
        )
    except (FileNotFoundError, RuntimeError) as error:
        print(error, file=sys.stderr)
        return 1

    print(f"Generated {len(generated_files)} static JSON snapshots in {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
