# Veteriner Kliniği Takip ve Yönetim Sistemi

BSM 211 Veritabanı Yönetim Sistemleri dersi projesidir.

**Kullanılan teknolojiler:** PostgreSQL, Python (tkinter, psycopg)

## Kurulum

1. PostgreSQL'de `veteriner_klinigi` adında bir veritabanı oluşturun.
2. SQL dosyalarını sırasıyla çalıştırın: `tablolar.sql`, `veriler.sql`, `fonksiyonlar.sql`, `tetikleyiciler.sql`
3. Gerekli kütüphaneyi kurun: `pip install "psycopg[binary]"`
4. Güvenlik açısından şifre koda yazılmamıştır. `uygulama.py` içindeki `SIFRENI_YAZ` yerine kendi PostgreSQL şifrenizi yazın.
5. Uygulamayı çalıştırın: `python3 uygulama.py`
