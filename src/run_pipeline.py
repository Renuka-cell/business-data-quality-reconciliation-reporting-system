import json
from pathlib import Path
import subprocess
import sys


def main():
    project_root = Path(__file__).resolve().parents[1]
    config_path = project_root / "config" / "validation_rules.json"

    with config_path.open(encoding="utf-8") as config_file:
        settings = json.load(config_file)

    steps = [
        ("Profile CSV files", "profile_datasets.py"),
        ("Validate datasets", "validate_datasets.py"),
    ]

    if "amount_reconciliation" in settings:
        steps.append(("Reconcile payments and refunds", "reconcile_payments.py"))

    steps.append(("Export Excel report", "export_excel.py"))

    for label, script_name in steps:
        script_path = project_root / "src" / script_name
        print(f"\nRunning {label}...", flush=True)

        try:
            subprocess.run(
                [sys.executable, str(script_path)],
                cwd=project_root,
                check=True,
            )
        except subprocess.CalledProcessError as error:
            print(f"\nPipeline stopped during {label}.", file=sys.stderr)
            return error.returncode

    print(f"\nPipeline completed. Reports folder: {project_root / 'reports'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())