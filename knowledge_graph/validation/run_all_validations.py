
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
VALIDATION_DIR = ROOT / "knowledge_graph" / "validation"

SCRIPTS = [
    "validate_all_ontologies.py",
    "validate_generated_graph.py",
    "validate_knowledge_data.py",
]

print("=" * 55)
print("       DALILA COMPLETE VALIDATION")
print("=" * 55)

results = []

for script in SCRIPTS:
    script_path = VALIDATION_DIR / script

    print(f"\n\nRunning: {script}")
    print("-" * 55)

    if not script_path.exists():
        print(f"ERROR: Script not found: {script_path}")
        results.append((script, False))
        continue

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=ROOT
    )

    success = result.returncode == 0
    results.append((script, success))

    print(f"\nStatus: {'SUCCESS' if success else 'FAILED'}")

print("\n" + "=" * 55)
print("              FINAL SUMMARY")
print("=" * 55)

for script, success in results:
    status = "PASSED" if success else "FAILED"
    print(f"{script}: {status}")

if all(success for _, success in results):
    print("\nSUCCESS: All Dalila validations passed.")
else:
    print("\nERROR: Some validations failed.")
    sys.exit(1)
