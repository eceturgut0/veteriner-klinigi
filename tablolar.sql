-- =====================================================================
-- Veteriner Klinigi Takip ve Yonetim Sistemi
-- tablolar.sql : Tablolarin olusturulmasi
-- Veritabani: veteriner_klinigi (PostgreSQL)
-- =====================================================================

DROP TABLE IF EXISTS fatura, asi_uygulama, asi, recete_ilac, recete, ilac, muayene_teshis, teshis, muayene, randevu,
    hayvan, irk, tur, hayvan_sahibi, sekreter, teknisyen, veteriner,
    personel CASCADE;

-- ---------------------------------------------------------------------
-- PERSONEL VE KALITIM
-- personel ust tiptir; veteriner, teknisyen ve sekreter alt tiplerdir.
-- personel_turu: V = veteriner, T = teknisyen, S = sekreter
-- ---------------------------------------------------------------------
CREATE TABLE personel (
    personel_no       SERIAL PRIMARY KEY,
    tc_no             CHAR(11)      NOT NULL UNIQUE,
    ad                VARCHAR(50)   NOT NULL,
    soyad             VARCHAR(50)   NOT NULL,
    telefon           VARCHAR(15),
    ise_giris_tarihi  DATE          NOT NULL DEFAULT CURRENT_DATE,
    maas              NUMERIC(10,2) CHECK (maas >= 0),
    personel_turu     CHAR(1)       NOT NULL CHECK (personel_turu IN ('V', 'T', 'S'))
);

CREATE TABLE veteriner (
    personel_no     INTEGER PRIMARY KEY REFERENCES personel(personel_no) ON DELETE CASCADE,
    uzmanlik_alani  VARCHAR(100),
    diploma_no      VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE teknisyen (
    personel_no  INTEGER PRIMARY KEY REFERENCES personel(personel_no) ON DELETE CASCADE,
    diploma_no   VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE sekreter (
    personel_no  INTEGER PRIMARY KEY REFERENCES personel(personel_no) ON DELETE CASCADE,
    vardiya      VARCHAR(10) NOT NULL CHECK (vardiya IN ('Sabah', 'Akşam'))
);

-- ---------------------------------------------------------------------
-- HAYVAN SAHIBI VE HAYVAN
-- ---------------------------------------------------------------------
CREATE TABLE hayvan_sahibi (
    sahip_no  SERIAL PRIMARY KEY,
    tc_no     CHAR(11)     NOT NULL UNIQUE,
    ad        VARCHAR(50)  NOT NULL,
    soyad     VARCHAR(50)  NOT NULL,
    telefon   VARCHAR(15)  NOT NULL,
    adres     VARCHAR(200)
);

CREATE TABLE tur (
    tur_no   SERIAL PRIMARY KEY,
    tur_adi  VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE irk (
    irk_no   SERIAL PRIMARY KEY,
    irk_adi  VARCHAR(50) NOT NULL,
    tur_no   INTEGER     NOT NULL REFERENCES tur(tur_no)
);

CREATE TABLE hayvan (
    hayvan_no     SERIAL PRIMARY KEY,
    ad            VARCHAR(50) NOT NULL,
    dogum_tarihi  DATE,
    cinsiyet      VARCHAR(5)  CHECK (cinsiyet IN ('Erkek', 'Dişi')),
    sahip_no      INTEGER     NOT NULL REFERENCES hayvan_sahibi(sahip_no),
    irk_no        INTEGER     NOT NULL REFERENCES irk(irk_no)
);

-- ---------------------------------------------------------------------
-- RANDEVU VE MUAYENE
-- ---------------------------------------------------------------------
CREATE TABLE randevu (
    randevu_no    SERIAL PRIMARY KEY,
    tarih         DATE        NOT NULL,
    saat          TIME        NOT NULL,
    durum         VARCHAR(12) NOT NULL DEFAULT 'Bekliyor'
                  CHECK (durum IN ('Bekliyor', 'Tamamlandı', 'İptal')),
    hayvan_no     INTEGER NOT NULL REFERENCES hayvan(hayvan_no),
    veteriner_no  INTEGER NOT NULL REFERENCES veteriner(personel_no),
    sekreter_no   INTEGER NOT NULL REFERENCES sekreter(personel_no)
);

CREATE TABLE muayene (
    muayene_no      SERIAL PRIMARY KEY,
    randevu_no      INTEGER NOT NULL UNIQUE REFERENCES randevu(randevu_no),
    muayene_tarihi  DATE    NOT NULL DEFAULT CURRENT_DATE,
    sikayet         VARCHAR(300),
    bulgular        VARCHAR(500),
    ucret           NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (ucret >= 0)
);

CREATE TABLE teshis (
    teshis_no   SERIAL PRIMARY KEY,
    teshis_adi  VARCHAR(100) NOT NULL UNIQUE,
    aciklama    VARCHAR(300)
);

CREATE TABLE muayene_teshis (
    muayene_no  INTEGER REFERENCES muayene(muayene_no),
    teshis_no   INTEGER REFERENCES teshis(teshis_no),
    PRIMARY KEY (muayene_no, teshis_no)
);

-- ---------------------------------------------------------------------
-- ILAC VE RECETE
-- ---------------------------------------------------------------------
CREATE TABLE ilac (
    ilac_no       SERIAL PRIMARY KEY,
    ilac_adi      VARCHAR(100)  NOT NULL UNIQUE,
    birim_fiyat   NUMERIC(10,2) NOT NULL CHECK (birim_fiyat >= 0),
    stok_miktari  INTEGER       NOT NULL DEFAULT 0 CHECK (stok_miktari >= 0)
);

CREATE TABLE recete (
    recete_no      SERIAL PRIMARY KEY,
    muayene_no     INTEGER NOT NULL UNIQUE REFERENCES muayene(muayene_no),
    recete_tarihi  DATE    NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE recete_ilac (
    recete_no       INTEGER REFERENCES recete(recete_no),
    ilac_no         INTEGER REFERENCES ilac(ilac_no),
    adet            INTEGER NOT NULL CHECK (adet > 0),
    kullanim_sekli  VARCHAR(200),
    PRIMARY KEY (recete_no, ilac_no)
);

-- ---------------------------------------------------------------------
-- ASI
-- ---------------------------------------------------------------------
CREATE TABLE asi (
    asi_no      SERIAL PRIMARY KEY,
    asi_adi     VARCHAR(100)  NOT NULL UNIQUE,
    ucret       NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (ucret >= 0),
    tekrar_gun  INTEGER CHECK (tekrar_gun > 0)
);

CREATE TABLE asi_uygulama (
    uygulama_no         SERIAL PRIMARY KEY,
    muayene_no          INTEGER NOT NULL REFERENCES muayene(muayene_no),
    asi_no              INTEGER NOT NULL REFERENCES asi(asi_no),
    teknisyen_no        INTEGER NOT NULL REFERENCES teknisyen(personel_no),
    uygulama_tarihi     DATE    NOT NULL DEFAULT CURRENT_DATE,
    sonraki_doz_tarihi  DATE
);

-- ---------------------------------------------------------------------
-- FATURA
-- Her muayene icin bir fatura: muayene_no UNIQUE (1-1 iliski)
-- ---------------------------------------------------------------------
CREATE TABLE fatura (
    fatura_no      SERIAL PRIMARY KEY,
    muayene_no     INTEGER NOT NULL UNIQUE REFERENCES muayene(muayene_no),
    fatura_tarihi  DATE    NOT NULL DEFAULT CURRENT_DATE,
    toplam_tutar   NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (toplam_tutar >= 0),
    odeme_durumu   VARCHAR(10)   NOT NULL DEFAULT 'Ödenmedi'
                   CHECK (odeme_durumu IN ('Ödendi', 'Ödenmedi'))
);
