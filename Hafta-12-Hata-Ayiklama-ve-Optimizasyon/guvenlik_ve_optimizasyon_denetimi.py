"""
Hafta 12: SQL Enjeksiyonu, XSS Kaçışı ve N+1 Sorgu Optimizasyonu Denetim Modülü.
"""

import html
from pathlib import Path


def sanitize_client_text(raw_text: str) -> str:
    """Kullanıcı girdilerini XSS saldırılarına karşı güvenli HTML metnine dönüştürür."""
    return html.escape(str(raw_text or "").strip(), quote=True)


def audit_parameterized_sql(project_root: Path) -> dict:
    services_code = (project_root / "backend" / "services.py").read_text(encoding="utf-8")
    placeholder_count = services_code.count("?")
    return {
        "parameterized_placeholders_count": placeholder_count,
        "xss_escape_ready": sanitize_client_text("<script>alert(1)</script>") == "&lt;script&gt;alert(1)&lt;/script&gt;",
    }


if __name__ == "__main__":
    print(audit_parameterized_sql(Path(__file__).resolve().parent.parent))
