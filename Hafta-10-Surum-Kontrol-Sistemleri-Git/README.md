# Hafta 10 — Sürüm Kontrol Sistemleri (Git) (`PY3, PY10`)

![Hafta 10 Git Sürüm Kontrol Yapısı](./hafta10-git-surum-gecmisi.png)

## 1. Sürüm Kontrol Stratejisi ve `.gitignore` İzolasyonu
Proje geliştirme sürecinde her haftanın çıktıları atomik ve izlenebilir sürüm adımları (*Hafta 1 → Hafta 14*) halinde GitHub deposuna aktarılmıştır:
- **`.gitignore` Kuralları:** Sanal ortam dizini (`.venv/`), derlenmiş Python bayt kodları (`__pycache__/`, `*.pyc`), test önbelleği (`.pytest_cache/`) ve yerel çalışma veritabanı (`ahm_organizasyon.db`) depo dışına alınarak temiz kaynak ağacı korunmuştur.

## 2. Bu Haftanın Kod Dosyaları
- `.gitignore`
- [`git_hijyen_kontrolu.py`](./git_hijyen_kontrolu.py): Depoda yanlışlıkla izlenen geçici/derlenmiş dosya olup olmadığını denetleyen Python betiği.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Yerel `.venv` klasörü ve `.db` çalışma dosyasının depoya dahil edilmesi durumunda yüzlerce megabaytlık gereksiz şişme oluşması. | `.gitignore` kuralları ve `git_hijyen_kontrolu.py` doğrulayıcısı ile yalnızca saf kaynak kodların, testlerin ve dokümantasyonun depolanması sağlandı. |
