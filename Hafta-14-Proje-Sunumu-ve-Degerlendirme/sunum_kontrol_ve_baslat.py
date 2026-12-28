"""
Hafta 14: Final Sunumu Öncesi Sistem Sağlık Kontrolü Betiği.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import create_app


def verify_presentation_readiness() -> dict:
    flask_app = create_app()
    with flask_app.test_client() as client:
        home_ok = client.get("/").status_code == 200
        cats = len(client.get("/api/categories").get_json())
        pkgs = len(client.get("/api/packages").get_json())
    return {"home_200": home_ok, "categories": cats, "packages": pkgs, "ready_for_demo": home_ok and cats == 9 and pkgs == 28}


if __name__ == "__main__":
    print(verify_presentation_readiness())
