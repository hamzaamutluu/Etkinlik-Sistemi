"""
Hafta 10: Git Depo Hijyeni ve .gitignore Uyum Denetleyicisi.
"""

from pathlib import Path

FORBIDDEN_PATTERNS = {".venv", "__pycache__", ".pytest_cache", "ahm_organizasyon.db"}


def check_gitignore_rules(project_root: Path) -> dict:
    gi_path = project_root / ".gitignore"
    content = gi_path.read_text(encoding="utf-8") if gi_path.exists() else ""
    covered = [p for p in sorted(FORBIDDEN_PATTERNS) if p in content]
    return {"gitignore_exists": gi_path.exists(), "covered_rules": covered}


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    print(check_gitignore_rules(root))
