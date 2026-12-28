"""
Hafta 11: Otomatik Pytest Test Paketi Çalıştırıcısı.
"""

import pytest
from pathlib import Path


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    raise SystemExit(pytest.main(["-v", str(project_root / "tests" / "test_app.py")]))
