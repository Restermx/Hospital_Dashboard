from __future__ import annotations

import unittest
from pathlib import Path

from scripts.export_static_data import (
    department_key,
    export_snapshots,
    snapshot_relative_path,
)


class ExportStaticDataTest(unittest.TestCase):
    def test_department_key_is_stable_ascii(self) -> None:
        self.assertEqual(department_key("内科", 1), "dept-001")
        self.assertEqual(department_key("急诊科", 12), "dept-012")

    def test_department_snapshot_path_uses_ascii_key(self) -> None:
        self.assertEqual(
            snapshot_relative_path("dept-performance", "2025-03", "dept-001"),
            "modules/dept-performance/2025-03/dept-001.json",
        )

    def test_regular_snapshot_path_uses_module_and_month(self) -> None:
        self.assertEqual(
            snapshot_relative_path("finance", "2025-03"),
            "modules/finance/2025-03.json",
        )

    def test_export_rejects_missing_database(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with self.assertRaisesRegex(FileNotFoundError, "SQLite warehouse"):
            export_snapshots(
                db_path=repo_root / ".missing-test-warehouse.db",
                raw_data_dir=repo_root,
                output_dir=repo_root / ".tmp-tests",
            )


if __name__ == "__main__":
    unittest.main()
