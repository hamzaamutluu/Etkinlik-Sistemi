"""
Hafta 13: Robert C. Martin Clean Code Kod Kalitesi ve Modülerlik Ölçüm Betiği.
"""

import ast
from pathlib import Path


def analyze_python_clean_code(project_root: Path) -> dict:
    targets = [
        project_root / "app.py",
        project_root / "backend" / "database.py",
        project_root / "backend" / "services.py",
        project_root / "tests" / "test_app.py",
    ]
    total_funcs = 0
    total_lines = 0
    for path in targets:
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src)
        funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
        total_funcs += len(funcs)
        total_lines += len(src.splitlines())

    return {
        "analyzed_modules": len(targets),
        "total_functions": total_funcs,
        "total_lines": total_lines,
        "avg_lines_per_function": round(total_lines / max(1, total_funcs), 1),
    }


if __name__ == "__main__":
    print(analyze_python_clean_code(Path(__file__).resolve().parent.parent))
