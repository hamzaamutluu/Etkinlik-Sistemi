"""
Hafta 7: Flask Uygulama Fabrikası Rotalarını ve REST API Uç Noktalarını Listeleyen Denetim Betiği.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import create_app


def list_registered_routes() -> list:
    flask_app = create_app()
    routes = []
    for rule in sorted(flask_app.url_map.iter_rules(), key=lambda r: r.rule):
        if rule.endpoint != "static":
            methods = ",".join(sorted(m for m in rule.methods if m not in {"HEAD", "OPTIONS"}))
            routes.append(f"{methods:15s} {rule.rule}")
    return routes


if __name__ == "__main__":
    for line in list_registered_routes():
        print(line)
