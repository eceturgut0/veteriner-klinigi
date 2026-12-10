-- =====================================================================
-- Veteriner Klinigi Takip ve Yonetim Sistemi
-- fonksiyonlar.sql : Saklı yordamlar (fonksiyonlar)
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1) hayvan_ara : Hayvan adina veya sahibin adina/soyadina gore arama yapar.
--    Kullanim: SELECT * FROM hayvan_ara('pam');
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION hayvan_ara(aranan VARCHAR)
RETURNS TABLE (
    hayvan_no  INTEGER,
    hayvan_adi VARCHAR,
    tur_adi    VARCHAR,
    irk_adi    VARCHAR,
    sahip      TEXT,
    telefon    VARCHAR
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT h.hayvan_no, h.ad, t.tur_adi, i.irk_adi,
           s.ad || ' ' || s.soyad, s.telefon
    FROM hayvan h
    JOIN irk i           ON i.irk_no = h.irk_no
    JOIN tur t           ON t.tur_no = i.tur_no
    JOIN hayvan_sahibi s ON s.sahip_no = h.sahip_no
    WHERE lower(translate(h.ad || ' ' || s.ad || ' ' || s.soyad,
                          'ÇĞİIÖŞÜ', 'çğiıöşü'))
          LIKE '%' || lower(translate(aranan, 'ÇĞİIÖŞÜ', 'çğiıöşü')) || '%'
    ORDER BY h.hayvan_no;
END;
$$;

-- ---------------------------------------------------------------------
-- 2) hayvan_gecmisi : Bir hayvanin gecmis muayenelerini listeler.
--    Kullanim: SELECT * FROM hayvan_gecmisi(1);
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION hayvan_gecmisi(p_hayvan_no INTEGER)
RETURNS TABLE (
    muayene_tarihi DATE,
    veteriner      TEXT,
    sikayet        VARCHAR,
    teshisler      TEXT,
    fatura_tutari  NUMERIC
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT m.muayene_tarihi,
           p.ad || ' ' || p.soyad,
           m.sikayet,
           (SELECT string_agg(ts.teshis_adi, ', ')
              FROM muayene_teshis mt
              JOIN teshis ts ON ts.teshis_no = mt.teshis_no
             WHERE mt.muayene_no = m.muayene_no),
           f.toplam_tutar
    FROM muayene m
    JOIN randevu r  ON r.randevu_no = m.randevu_no
    JOIN personel p ON p.personel_no = r.veteriner_no
    LEFT JOIN fatura f ON f.muayene_no = m.muayene_no
    WHERE r.hayvan_no = p_hayvan_no
    ORDER BY m.muayene_tarihi DESC;
END;
$$;

-- ---------------------------------------------------------------------
-- 3) veteriner_randevulari : Bir veterinerin randevularini listeler.
--    Kullanim: SELECT * FROM veteriner_randevulari(1);
--              SELECT * FROM veteriner_randevulari(1, '2026-11-10');
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION veteriner_randevulari(p_veteriner_no INTEGER,
                                                 p_tarih DATE DEFAULT NULL)
RETURNS TABLE (
    randevu_no INTEGER,
    tarih      DATE,
    saat       TIME,
    hayvan_adi VARCHAR,
    sahip      TEXT,
    durum      VARCHAR
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT r.randevu_no, r.tarih, r.saat, h.ad,
           s.ad || ' ' || s.soyad, r.durum
    FROM randevu r
    JOIN hayvan h        ON h.hayvan_no = r.hayvan_no
    JOIN hayvan_sahibi s ON s.sahip_no = h.sahip_no
    WHERE r.veteriner_no = p_veteriner_no
      AND (p_tarih IS NULL OR r.tarih = p_tarih)
    ORDER BY r.tarih, r.saat;
END;
$$;

-- ---------------------------------------------------------------------
-- 4) aylik_ciro : Verilen yil ve aydaki odenmis faturalarin toplamini dondurur.
--    Kullanim: SELECT aylik_ciro(2026, 11);
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION aylik_ciro(p_yil INTEGER, p_ay INTEGER)
RETURNS NUMERIC
LANGUAGE plpgsql
AS $$
DECLARE
    toplam NUMERIC;
BEGIN
    SELECT COALESCE(SUM(toplam_tutar), 0) INTO toplam
    FROM fatura
    WHERE odeme_durumu = 'Ödendi'
      AND EXTRACT(YEAR  FROM fatura_tarihi) = p_yil
      AND EXTRACT(MONTH FROM fatura_tarihi) = p_ay;
    RETURN toplam;
END;
$$;
