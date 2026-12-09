"""Kompatibilitas: gunakan `python database/import_results.py` dari root proyek."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    print("INFO: db/import_data.py adalah shim; menjalankan database/import_results.py")
    runpy.run_path(str(root / "database" / "import_results.py"), run_name="__main__")
