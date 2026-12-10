-- =====================================================================
-- Veteriner Klinigi Takip ve Yonetim Sistemi
-- veriler.sql : Tablolara ornek verilerin eklenmesi
-- =====================================================================

TRUNCATE personel, veteriner, teknisyen, sekreter, hayvan_sahibi, tur, irk,
    hayvan, randevu, muayene, teshis, muayene_teshis, ilac, recete,
    recete_ilac, asi, asi_uygulama, fatura RESTART IDENTITY CASCADE;

-- ---------------------------------------------------------------------
-- PERSONEL (ust tip) ve alt tipler
-- 1-3 veteriner, 4-5 teknisyen, 6-7 sekreter
-- ---------------------------------------------------------------------
INSERT INTO personel (tc_no, ad, soyad, telefon, ise_giris_tarihi, maas, personel_turu) VALUES
('10000000146', 'Ayşe',    'Kaya',    '05321112233', '2019-03-01', 65000, 'V'),
('10000000278', 'Mehmet',  'Demir',   '05332223344', '2020-09-15', 62000, 'V'),
('10000000310', 'Elif',    'Şahin',   '05343334455', '2022-02-10', 58000, 'V'),
('10000000452', 'Burak',   'Yıldız',  '05354445566', '2021-06-01', 38000, 'T'),
('10000000584', 'Zehra',   'Arslan',  '05365556677', '2023-01-16', 36000, 'T'),
('10000000616', 'Can',     'Öztürk',  '05376667788', '2022-05-02', 32000, 'S'),
('10000000748', 'Selin',   'Aydın',   '05387778899', '2024-03-11', 31000, 'S');

INSERT INTO veteriner (personel_no, uzmanlik_alani, diploma_no) VALUES
(1, 'Küçük Hayvan Cerrahisi', 'VET-2018-0412'),
(2, 'İç Hastalıkları',        'VET-2019-1187'),
(3, 'Egzotik Hayvanlar',      'VET-2021-0935');

INSERT INTO teknisyen (personel_no, diploma_no) VALUES
(4, 'VST-2020-0321'),
(5, 'VST-2022-0874');

INSERT INTO sekreter (personel_no, vardiya) VALUES
(6, 'Sabah'),
(7, 'Akşam');

-- ---------------------------------------------------------------------
-- HAYVAN SAHIBI, TUR, IRK, HAYVAN
-- ---------------------------------------------------------------------
INSERT INTO hayvan_sahibi (tc_no, ad, soyad, telefon, adres) VALUES
('20000000118', 'Ali',     'Yılmaz',  '05411234567', 'Serdivan, Sakarya'),
('20000000240', 'Fatma',   'Çelik',   '05422345678', 'Adapazarı, Sakarya'),
('20000000372', 'Emre',    'Koç',     '05433456789', 'Erenler, Sakarya'),
('20000000404', 'Zeynep',  'Kurt',    '05444567890', 'Serdivan, Sakarya'),
('20000000536', 'Hasan',   'Aslan',   '05455678901', 'Arifiye, Sakarya'),
('20000000668', 'Deniz',   'Polat',   '05466789012', 'Sapanca, Sakarya');

INSERT INTO tur (tur_adi) VALUES
('Kedi'), ('Köpek'), ('Kuş'), ('Tavşan');

-- tur_no: 1 Kedi, 2 Kopek, 3 Kus, 4 Tavsan
INSERT INTO irk (irk_adi, tur_no) VALUES
('Tekir', 1),              -- 1
('British Shorthair', 1),  -- 2
('Van Kedisi', 1),         -- 3
('Melez', 1),              -- 4
('Golden Retriever', 2),   -- 5
('Kangal', 2),             -- 6
('Terrier', 2),            -- 7
('Melez', 2),              -- 8
('Muhabbet Kuşu', 3),      -- 9
('Kanarya', 3),            -- 10
('Hollanda Lop', 4);       -- 11

INSERT INTO hayvan (ad, dogum_tarihi, cinsiyet, sahip_no, irk_no) VALUES
('Pamuk',   '2021-04-12', 'Dişi',  1, 1),   -- 1
('Karabaş', '2019-08-03', 'Erkek', 1, 6),   -- 2
('Duman',   '2022-01-20', 'Erkek', 2, 2),   -- 3
('Boncuk',  '2023-06-15', 'Dişi',  2, 9),   -- 4
('Şanslı',  '2020-11-30', 'Erkek', 3, 5),   -- 5
('Minnoş',  '2024-02-14', 'Dişi',  4, 3),   -- 6
('Paşa',    '2018-05-09', 'Erkek', 4, 8),   -- 7
('Maviş',   '2023-09-01', 'Erkek', 5, 10),  -- 8
('Pofuduk', '2022-07-22', 'Dişi',  6, 11),  -- 9
('Tarçın',  '2021-12-05', 'Erkek', 6, 4);   -- 10

-- ---------------------------------------------------------------------
-- RANDEVU (veteriner_no: 1-3, sekreter_no: 6-7)
-- ---------------------------------------------------------------------
INSERT INTO randevu (tarih, saat, durum, hayvan_no, veteriner_no, sekreter_no) VALUES
('2026-11-10', '10:00', 'Tamamlandı', 1, 1, 6),   -- 1
('2026-11-10', '10:30', 'Tamamlandı', 2, 1, 6),   -- 2
('2026-11-12', '14:00', 'Tamamlandı', 3, 2, 7),   -- 3
('2026-11-15', '11:00', 'Tamamlandı', 4, 3, 6),   -- 4
('2026-11-18', '09:30', 'Tamamlandı', 5, 2, 6),   -- 5
('2026-11-20', '15:00', 'İptal',      6, 1, 7),   -- 6
('2026-11-25', '13:00', 'Tamamlandı', 7, 1, 6),   -- 7
('2026-12-01', '16:00', 'Tamamlandı', 8, 3, 7),   -- 8
('2026-12-03', '10:00', 'Tamamlandı', 9, 3, 6),   -- 9
('2026-12-05', '11:30', 'Tamamlandı', 10, 2, 6),  -- 10
('2026-12-15', '10:00', 'Bekliyor',   6, 1, 6),   -- 11
('2026-12-16', '14:30', 'Bekliyor',   1, 2, 7);   -- 12

-- ---------------------------------------------------------------------
-- MUAYENE (her tamamlanan randevu icin bir muayene)
-- ---------------------------------------------------------------------
INSERT INTO muayene (randevu_no, muayene_tarihi, sikayet, bulgular, ucret) VALUES
(1,  '2026-11-10', 'Yıllık kontrol',          'Genel durumu iyi',                 500),   -- 1
(2,  '2026-11-10', 'Kulak kaşıma',            'Kulak iltihabı tespit edildi',     600),   -- 2
(3,  '2026-11-12', 'İştahsızlık',             'Hafif mide rahatsızlığı',          600),   -- 3
(4,  '2026-11-15', 'Tüy dökülmesi',           'Vitamin eksikliği belirtileri',    450),   -- 4
(5,  '2026-11-18', 'Topallama',               'Sağ ön bacakta burkulma',          700),   -- 5
(7,  '2026-11-25', 'Aşı kontrolü',            'Genel durumu iyi',                 500),   -- 6
(8,  '2026-12-01', 'Halsizlik',               'Hafif enfeksiyon belirtileri',     450),   -- 7
(9,  '2026-12-03', 'Diş kontrolü',            'Dişlerde aşırı uzama',             550),   -- 8
(10, '2026-12-05', 'Kaşıntı',                 'Pire tespit edildi',               500);   -- 9

INSERT INTO teshis (teshis_adi, aciklama) VALUES
('Sağlıklı',             'Herhangi bir rahatsızlık bulunamadı'),  -- 1
('Otit',                 'Dış kulak iltihabı'),                   -- 2
('Gastrit',              'Mide iltihabı'),                        -- 3
('Vitamin Eksikliği',    'Beslenmeye bağlı vitamin eksikliği'),   -- 4
('Burkulma',             'Eklem bağlarında zorlanma'),            -- 5
('Bakteriyel Enfeksiyon','Bakterilerin neden olduğu enfeksiyon'), -- 6
('Diş Uzaması',          'Kemirgen ve tavşanlarda diş uzaması'),  -- 7
('Pire Alerjisi',        'Pire ısırığına bağlı alerji');          -- 8

INSERT INTO muayene_teshis (muayene_no, teshis_no) VALUES
(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 1), (7, 6), (8, 7), (9, 8), (9, 6);

-- ---------------------------------------------------------------------
-- ILAC, RECETE, RECETE_ILAC
-- ---------------------------------------------------------------------
INSERT INTO ilac (ilac_adi, birim_fiyat, stok_miktari) VALUES
('Synulox Tablet',     250, 40),   -- 1
('Otomax Kulak Damlası',180, 25),  -- 2
('Gastro Şurup',       150, 30),   -- 3
('Multivitamin',        90, 60),   -- 4
('Rimadyl Tablet',     320, 20),   -- 5
('Pire Damlası',       200, 35),   -- 6
('Kuş Vitamini',        75, 50),   -- 7
('Antibiyotik Krem',   120, 3);    -- 8


INSERT INTO recete (muayene_no, recete_tarihi) VALUES
(2, '2026-11-10'),   -- 1
(3, '2026-11-12'),   -- 2
(4, '2026-11-15'),   -- 3
(5, '2026-11-18'),   -- 4
(7, '2026-12-01'),   -- 5
(9, '2026-12-05');   -- 6

INSERT INTO recete_ilac (recete_no, ilac_no, adet, kullanim_sekli) VALUES
(1, 2, 1, 'Günde 2 kez, 7 gün'),
(1, 1, 1, 'Günde 1 tablet, 5 gün'),
(2, 3, 1, 'Günde 2 kez, 1 ölçek'),
(3, 4, 2, 'Günde 1 kez yemekle'),
(4, 5, 1, 'Günde 1 tablet, 7 gün'),
(5, 7, 1, 'Suyuna 5 damla'),
(5, 1, 1, 'Günde yarım tablet, 5 gün'),
(6, 6, 2, 'Ayda 1 kez ense bölgesine'),
(6, 8, 1, 'Günde 2 kez sürülecek');

-- ---------------------------------------------------------------------
-- ASI ve ASI_UYGULAMA (teknisyen_no: 4-5)
-- ---------------------------------------------------------------------
INSERT INTO asi (asi_adi, ucret, tekrar_gun) VALUES
('Kuduz Aşısı',            350, 365),  -- 1
('Karma Aşı (Kedi)',       400, 365),  -- 2
('Karma Aşı (Köpek)',      450, 365),  -- 3
('İç Parazit Uygulaması',  150, 90),   -- 4
('Dış Parazit Uygulaması', 180, 60);   -- 5

INSERT INTO asi_uygulama (muayene_no, asi_no, teknisyen_no, uygulama_tarihi, sonraki_doz_tarihi) VALUES
(1, 1, 4, '2026-11-10', '2027-11-10'),
(1, 2, 4, '2026-11-10', '2027-11-10'),
(6, 1, 5, '2026-11-25', '2027-11-25'),
(6, 3, 5, '2026-11-25', '2027-11-25'),
(6, 4, 5, '2026-11-25', '2027-02-23'),
(9, 5, 4, '2026-12-05', '2027-02-03');

-- ---------------------------------------------------------------------
-- FATURA (her muayene icin bir fatura)
-- ---------------------------------------------------------------------
INSERT INTO fatura (muayene_no, fatura_tarihi, toplam_tutar, odeme_durumu) VALUES
(1, '2026-11-10', 1250, 'Ödendi'),     -- 500 + 0 + 350 + 400
(2, '2026-11-10', 1030, 'Ödendi'),     -- 600 + 180 + 250
(3, '2026-11-12',  750, 'Ödendi'),     -- 600 + 150
(4, '2026-11-15',  630, 'Ödendi'),     -- 450 + 2 x 90
(5, '2026-11-18', 1020, 'Ödendi'),     -- 700 + 320
(6, '2026-11-25', 1450, 'Ödendi'),     -- 500 + 350 + 450 + 150
(7, '2026-12-01',  775, 'Ödenmedi'),   -- 450 + 75 + 250
(8, '2026-12-03',  550, 'Ödendi'),     -- 550
(9, '2026-12-05', 1200, 'Ödenmedi');   -- 500 + 2 x 200 + 120 + 180
