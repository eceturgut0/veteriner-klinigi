-- =====================================================================
-- Veteriner Klinigi Takip ve Yonetim Sistemi
-- tetikleyiciler.sql : Tetikleyiciler (trigger)
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1) Randevu cakismasi kontrolu 
--    Ayni veterinere, ayni tarih ve saatte iptal edilmemis
--    ikinci bir randevu verilemez.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION randevu_cakisma_kontrol()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NEW.durum <> 'İptal' AND EXISTS (
        SELECT 1 FROM randevu
        WHERE veteriner_no = NEW.veteriner_no
          AND tarih = NEW.tarih
          AND saat = NEW.saat
          AND durum <> 'İptal'
          AND randevu_no <> NEW.randevu_no
    ) THEN
        RAISE EXCEPTION 'Bu veterinerin % tarihinde saat % için zaten bir randevusu var.',
            NEW.tarih, NEW.saat;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_randevu_cakisma
BEFORE INSERT OR UPDATE ON randevu
FOR EACH ROW
EXECUTE FUNCTION randevu_cakisma_kontrol();

-- ---------------------------------------------------------------------
-- 2) Ilac stok kontrolu ve stoktan dusme
--    Receteye ilac eklenince stok yeterliyse stoktan dusulur,
--    yetersizse islem engellenir.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION ilac_stok_dus()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    mevcut_stok INTEGER;
BEGIN
    SELECT stok_miktari INTO mevcut_stok
    FROM ilac WHERE ilac_no = NEW.ilac_no;

    IF mevcut_stok < NEW.adet THEN
        RAISE EXCEPTION 'Yetersiz stok! Stokta % adet var, % adet istendi.',
            mevcut_stok, NEW.adet;
    END IF;

    UPDATE ilac
    SET stok_miktari = stok_miktari - NEW.adet
    WHERE ilac_no = NEW.ilac_no;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_ilac_stok_dus
BEFORE INSERT ON recete_ilac
FOR EACH ROW
EXECUTE FUNCTION ilac_stok_dus();

-- ---------------------------------------------------------------------
-- 3) Muayene eklenince otomatik fatura olusturma 
--    Faturanin ilk tutari muayene ucretidir.
--    Muayenesi yapilan randevunun durumu da 'Tamamlandı' yapilir.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION otomatik_fatura_olustur()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO fatura (muayene_no, fatura_tarihi, toplam_tutar)
    VALUES (NEW.muayene_no, NEW.muayene_tarihi, NEW.ucret);

    UPDATE randevu
    SET durum = 'Tamamlandı'
    WHERE randevu_no = NEW.randevu_no;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_otomatik_fatura
AFTER INSERT ON muayene
FOR EACH ROW
EXECUTE FUNCTION otomatik_fatura_olustur();

-- ---------------------------------------------------------------------
-- 4) Fatura toplamini guncelleme 
--    Receteye ilac veya muayeneye asi eklenince ucreti
--    ilgili muayenenin faturasina eklenir.
--    Ayni fonksiyon iki tabloda kullanilir.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fatura_tutar_guncelle()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_muayene_no INTEGER;
    v_tutar      NUMERIC;
BEGIN
    IF TG_TABLE_NAME = 'recete_ilac' THEN
        -- ilac: adet x birim fiyat
        SELECT r.muayene_no INTO v_muayene_no
        FROM recete r WHERE r.recete_no = NEW.recete_no;

        SELECT NEW.adet * i.birim_fiyat INTO v_tutar
        FROM ilac i WHERE i.ilac_no = NEW.ilac_no;
    ELSE
        -- asi: asinin ucreti
        v_muayene_no := NEW.muayene_no;

        SELECT a.ucret INTO v_tutar
        FROM asi a WHERE a.asi_no = NEW.asi_no;
    END IF;

    UPDATE fatura
    SET toplam_tutar = toplam_tutar + v_tutar
    WHERE muayene_no = v_muayene_no;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_fatura_ilac
AFTER INSERT ON recete_ilac
FOR EACH ROW
EXECUTE FUNCTION fatura_tutar_guncelle();

CREATE TRIGGER trg_fatura_asi
AFTER INSERT ON asi_uygulama
FOR EACH ROW
EXECUTE FUNCTION fatura_tutar_guncelle();
