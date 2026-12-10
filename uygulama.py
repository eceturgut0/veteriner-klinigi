# =====================================================================
# Veteriner Klinigi Takip ve Yonetim Sistemi - Masaustu Uygulamasi
# Python + tkinter (arayuz) + psycopg (PostgreSQL baglantisi)
#
# Sekmeler:
#   1) Hayvanlar  : Arama (hayvan_ara fonksiyonu), Ekleme, Guncelleme,
#                   Silme, Gecmis (hayvan_gecmisi fonksiyonu), Yeni sahip
#   2) Randevular : Listeleme (veteriner_randevulari fonksiyonu), Ekleme,
#                   Guncelleme / Iptal, Silme (sadece bekleyen randevular;
#                   cakisma tetikleyicisi)
#   3) Muayene    : Muayene kaydi, teshis / ilac / asi ekleme
#                   (fatura ve stok tetikleyicileri)
#   4) Ciro       : Aylik ciro (aylik_ciro fonksiyonu)
# =====================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import psycopg

# --- Veritabani baglanti bilgileri ---
DB_AYAR = {
    "host": "localhost",
    "port": 5432,
    "dbname": "veteriner_klinigi",
    "user": "postgres",
    "password": "SIFRENI_YAZ",   # PostgreSQL kurulumunda belirledigin sifre. Guvenlik acisindan uygulamayi calistiran kendi sifresini kullanmali
}


def baglan():
    return psycopg.connect(**DB_AYAR)


def sorgu(sql, parametre=None):
    """SELECT sorgularini calistirir, satirlari dondurur."""
    with baglan() as bag:
        with bag.cursor() as cur:
            cur.execute(sql, parametre)
            return cur.fetchall()


def komut(sql, parametre=None):
    """INSERT / UPDATE / DELETE komutlarini calistirir ve kaydeder."""
    with baglan() as bag:
        with bag.cursor() as cur:
            cur.execute(sql, parametre)
        bag.commit()


def hata_mesaji(hata, silme_mesaji="Bu kayıt başka tablolarda kullanılıyor "
                                    "(örneğin randevusu var), bu yüzden silinemez."):
    """Veritabani hatasini kullaniciya anlasilir sekilde gosterir."""
    mesaj = str(hata).split("\n")[0]
    if "foreign key" in mesaj:
        mesaj = silme_mesaji
    elif "duplicate key" in mesaj:
        mesaj = "Bu kayıt zaten eklenmiş."
    messagebox.showerror("Hata", mesaj)


def bilgi(pencere, mesaj):
    """Once ekrani gunceller (yeni liste gorunsun), sonra bilgi mesajini gosterir."""
    pencere.update()
    messagebox.showinfo("Bilgi", mesaj)


def no_al(secim):
    """'3 - Ali Yilmaz' gibi bir secimden 3 numarasini alir."""
    return int(secim.split(" - ")[0])


# =====================================================================
# 1) HAYVANLAR SEKMESI
# =====================================================================
class HayvanSekmesi(ttk.Frame):
    def __init__(self, ust):
        super().__init__(ust, padding=10)

        # --- Arama ---
        arama = ttk.Frame(self)
        arama.pack(fill="x")
        ttk.Label(arama, text="Hayvan / sahip adı:").pack(side="left")
        self.aranan = ttk.Entry(arama, width=30)
        self.aranan.pack(side="left", padx=5)
        self.aranan.bind("<Return>", lambda e: self.ara())
        ttk.Button(arama, text="Ara", command=self.ara).pack(side="left")
        ttk.Button(arama, text="Tümünü Göster",
                   command=self.tumunu_goster).pack(side="left", padx=5)

        # --- Liste ---
        sutunlar = ("no", "ad", "tur", "irk", "sahip", "telefon")
        basliklar = ("No", "Hayvan", "Tür", "Irk", "Sahip", "Telefon")
        self.liste = ttk.Treeview(self, columns=sutunlar, show="headings", height=10)
        for s, b in zip(sutunlar, basliklar):
            self.liste.heading(s, text=b)
            self.liste.column(s, width=60 if s == "no" else 130)
        self.liste.pack(fill="both", expand=True, pady=10)
        self.liste.bind("<<TreeviewSelect>>", self.secildi)

        # --- Form ---
        form = ttk.LabelFrame(self, text="Hayvan Bilgileri", padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Ad:").grid(row=0, column=0, sticky="w")
        self.ad = ttk.Entry(form, width=25)
        self.ad.grid(row=0, column=1, padx=5, pady=3)

        ttk.Label(form, text="Doğum tarihi (YYYY-AA-GG):").grid(row=0, column=2, sticky="w")
        self.dogum = ttk.Entry(form, width=25)
        self.dogum.grid(row=0, column=3, padx=5, pady=3)

        ttk.Label(form, text="Cinsiyet:").grid(row=1, column=0, sticky="w")
        self.cinsiyet = ttk.Combobox(form, values=["Erkek", "Dişi"],
                                     state="readonly", width=23)
        self.cinsiyet.grid(row=1, column=1, padx=5, pady=3)

        ttk.Label(form, text="Sahip:").grid(row=1, column=2, sticky="w")
        self.sahip = ttk.Combobox(form, state="readonly", width=23)
        self.sahip.grid(row=1, column=3, padx=5, pady=3)
        ttk.Button(form, text="Yeni Sahip", command=self.yeni_sahip).grid(
            row=1, column=4, padx=5, pady=3)

        ttk.Label(form, text="Irk:").grid(row=2, column=0, sticky="w")
        self.irk = ttk.Combobox(form, state="readonly", width=23)
        self.irk.grid(row=2, column=1, padx=5, pady=3)

        # --- Butonlar ---
        butonlar = ttk.Frame(self)
        butonlar.pack(fill="x", pady=10)
        ttk.Button(butonlar, text="Ekle", command=self.ekle).pack(side="left")
        ttk.Button(butonlar, text="Güncelle", command=self.guncelle).pack(side="left", padx=5)
        ttk.Button(butonlar, text="Sil", command=self.sil).pack(side="left")
        ttk.Button(butonlar, text="Formu Temizle", command=self.temizle).pack(side="left", padx=5)
        ttk.Button(butonlar, text="Muayene Geçmişi", command=self.gecmis).pack(side="right")

        self.secili_no = None
        self.secenekleri_yukle()
        self.tumunu_goster()

    def secenekleri_yukle(self):
        sahipler = sorgu("SELECT sahip_no, ad || ' ' || soyad FROM hayvan_sahibi ORDER BY sahip_no")
        self.sahip["values"] = [f"{n} - {a}" for n, a in sahipler]
        irklar = sorgu("SELECT i.irk_no, t.tur_adi || ' / ' || i.irk_adi "
                       "FROM irk i JOIN tur t ON t.tur_no = i.tur_no ORDER BY i.irk_no")
        self.irk["values"] = [f"{n} - {a}" for n, a in irklar]

    def listeyi_doldur(self, satirlar):
        self.liste.delete(*self.liste.get_children())
        for satir in satirlar:
            self.liste.insert("", "end", values=satir)

    # YENI SAHIP: kucuk bir pencerede yeni hayvan sahibi kaydedilir
    def yeni_sahip(self):
        pencere = tk.Toplevel(self)
        pencere.title("Yeni Hayvan Sahibi")
        pencere.resizable(False, False)
        kutular = {}
        for i, (anahtar, etiket) in enumerate([("tc", "TC kimlik no:"), ("ad", "Ad:"),
                                               ("soyad", "Soyad:"), ("telefon", "Telefon:"),
                                               ("adres", "Adres:")]):
            ttk.Label(pencere, text=etiket).grid(row=i, column=0, sticky="w", padx=10, pady=4)
            kutular[anahtar] = ttk.Entry(pencere, width=30)
            kutular[anahtar].grid(row=i, column=1, padx=10, pady=4)

        def kaydet():
            tc = kutular["tc"].get().strip()
            ad = kutular["ad"].get().strip()
            soyad = kutular["soyad"].get().strip()
            telefon = kutular["telefon"].get().strip()
            adres = kutular["adres"].get().strip() or None
            if not (len(tc) == 11 and tc.isdigit()):
                messagebox.showwarning("Hatalı bilgi", "TC kimlik numarası 11 haneli olmalıdır.",
                                       parent=pencere)
                return
            if not (ad and soyad and telefon):
                messagebox.showwarning("Eksik bilgi", "Ad, soyad ve telefon zorunludur.",
                                       parent=pencere)
                return
            try:
                with baglan() as bag:
                    with bag.cursor() as cur:
                        cur.execute("INSERT INTO hayvan_sahibi (tc_no, ad, soyad, telefon, adres) "
                                    "VALUES (%s, %s, %s, %s, %s) RETURNING sahip_no",
                                    (tc, ad, soyad, telefon, adres))
                        yeni_no = cur.fetchone()[0]
                    bag.commit()
            except Exception as h:
                if "duplicate key" in str(h):
                    messagebox.showerror("Hata", "Bu TC kimlik numarasıyla kayıtlı bir sahip zaten var.",
                                         parent=pencere)
                else:
                    hata_mesaji(h)
                return
            self.secenekleri_yukle()
            self.sahip.set(f"{yeni_no} - {ad} {soyad}")   # yeni sahip secili gelir
            pencere.destroy()
            bilgi(self, "Yeni sahip eklendi.")

        ttk.Button(pencere, text="Kaydet", command=kaydet).grid(
            row=5, column=1, sticky="e", padx=10, pady=8)

    # ARAMA: hayvan_ara fonksiyonunu kullanir
    def ara(self):
        try:
            self.listeyi_doldur(sorgu("SELECT * FROM hayvan_ara(%s)", (self.aranan.get(),)))
        except Exception as h:
            hata_mesaji(h)

    def tumunu_goster(self):
        self.aranan.delete(0, "end")
        self.ara()

    def secildi(self, event):
        secim = self.liste.selection()
        if not secim:
            return
        self.secili_no = self.liste.item(secim[0])["values"][0]
        ad, dogum, cinsiyet, sahip_no, irk_no = sorgu(
            "SELECT ad, dogum_tarihi, cinsiyet, sahip_no, irk_no "
            "FROM hayvan WHERE hayvan_no = %s", (self.secili_no,))[0]
        self.ad.delete(0, "end"); self.ad.insert(0, ad)
        self.dogum.delete(0, "end"); self.dogum.insert(0, str(dogum or ""))
        self.cinsiyet.set(cinsiyet)
        self.sahip.set(next(s for s in self.sahip["values"] if no_al(s) == sahip_no))
        self.irk.set(next(i for i in self.irk["values"] if no_al(i) == irk_no))

    def form_degerleri(self):
        if not (self.ad.get() and self.cinsiyet.get() and self.sahip.get() and self.irk.get()):
            messagebox.showwarning("Eksik bilgi", "Ad, cinsiyet, sahip ve ırk zorunludur.")
            return None
        return (self.ad.get(), self.dogum.get() or None, self.cinsiyet.get(),
                no_al(self.sahip.get()), no_al(self.irk.get()))

    # EKLEME
    def ekle(self):
        degerler = self.form_degerleri()
        if degerler is None:
            return
        try:
            komut("INSERT INTO hayvan (ad, dogum_tarihi, cinsiyet, sahip_no, irk_no) "
                  "VALUES (%s, %s, %s, %s, %s)", degerler)
            self.temizle()
            self.tumunu_goster()
            bilgi(self, "Hayvan eklendi.")
        except Exception as h:
            hata_mesaji(h)

    # GUNCELLEME
    def guncelle(self):
        if self.secili_no is None:
            messagebox.showwarning("Uyarı", "Önce listeden bir hayvan seçin.")
            return
        degerler = self.form_degerleri()
        if degerler is None:
            return
        try:
            komut("UPDATE hayvan SET ad = %s, dogum_tarihi = %s, cinsiyet = %s, "
                  "sahip_no = %s, irk_no = %s WHERE hayvan_no = %s",
                  degerler + (self.secili_no,))
            self.tumunu_goster()
            bilgi(self, "Hayvan güncellendi.")
        except Exception as h:
            hata_mesaji(h)

    # SILME
    def sil(self):
        if self.secili_no is None:
            messagebox.showwarning("Uyarı", "Önce listeden bir hayvan seçin.")
            return
        if not messagebox.askyesno("Onay", "Seçili hayvan silinsin mi?"):
            return
        try:
            komut("DELETE FROM hayvan WHERE hayvan_no = %s", (self.secili_no,))
            self.temizle()
            self.tumunu_goster()
            bilgi(self, "Hayvan silindi.")
        except Exception as h:
            hata_mesaji(h)

    def temizle(self):
        self.secili_no = None
        self.ad.delete(0, "end")
        self.dogum.delete(0, "end")
        self.cinsiyet.set("")
        self.sahip.set("")
        self.irk.set("")
        self.liste.selection_remove(self.liste.selection())

    # GECMIS: hayvan_gecmisi fonksiyonunu kullanir
    def gecmis(self):
        if self.secili_no is None:
            messagebox.showwarning("Uyarı", "Önce listeden bir hayvan seçin.")
            return
        satirlar = sorgu("SELECT * FROM hayvan_gecmisi(%s)", (self.secili_no,))
        pencere = tk.Toplevel(self)
        pencere.title(f"{self.ad.get()} - Muayene Geçmişi")
        sutunlar = ("tarih", "veteriner", "sikayet", "teshis", "tutar")
        basliklar = ("Tarih", "Veteriner", "Şikayet", "Teşhisler", "Fatura (TL)")
        tablo = ttk.Treeview(pencere, columns=sutunlar, show="headings", height=8)
        for s, b in zip(sutunlar, basliklar):
            tablo.heading(s, text=b)
            tablo.column(s, width=140)
        for satir in satirlar:
            tablo.insert("", "end", values=satir)
        tablo.pack(fill="both", expand=True, padx=10, pady=10)
        if not satirlar:
            ttk.Label(pencere, text="Bu hayvanın muayene kaydı yok.").pack(pady=5)


# =====================================================================
# 2) RANDEVULAR SEKMESI
# =====================================================================
class RandevuSekmesi(ttk.Frame):
    # 09:00 - 16:30 arasi yarim saatlik randevu saatleri
    SAATLER = [f"{s:02d}:{d:02d}" for s in range(9, 17) for d in (0, 30)]
    DURUMLAR = ["Bekliyor", "Tamamlandı", "İptal"]

    def __init__(self, ust):
        super().__init__(ust, padding=10)

        # --- Filtre ---
        filtre = ttk.Frame(self)
        filtre.pack(fill="x")
        ttk.Label(filtre, text="Veteriner:").pack(side="left")
        self.f_vet = ttk.Combobox(filtre, state="readonly", width=20)
        self.f_vet.pack(side="left", padx=5)
        ttk.Label(filtre, text="Tarih (isteğe bağlı, YYYY-AA-GG):").pack(side="left")
        self.f_tarih = ttk.Entry(filtre, width=12)
        self.f_tarih.pack(side="left", padx=5)
        ttk.Button(filtre, text="Listele", command=self.listele).pack(side="left")
        ttk.Button(filtre, text="Tümünü Göster",
                   command=self.tumunu_goster).pack(side="left", padx=5)

        # --- Liste ---
        sutunlar = ("no", "tarih", "saat", "hayvan", "sahip", "veteriner", "durum")
        basliklar = ("No", "Tarih", "Saat", "Hayvan", "Sahip", "Veteriner", "Durum")
        self.liste = ttk.Treeview(self, columns=sutunlar, show="headings", height=10)
        for s, b in zip(sutunlar, basliklar):
            self.liste.heading(s, text=b)
            self.liste.column(s, width=50 if s == "no" else 115)
        self.liste.pack(fill="both", expand=True, pady=10)
        self.liste.bind("<<TreeviewSelect>>", self.secildi)

        # --- Form ---
        form = ttk.LabelFrame(self, text="Randevu Bilgileri", padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Hayvan:").grid(row=0, column=0, sticky="w")
        self.hayvan = ttk.Combobox(form, state="readonly", width=22)
        self.hayvan.grid(row=0, column=1, padx=5, pady=3)

        ttk.Label(form, text="Veteriner:").grid(row=0, column=2, sticky="w")
        self.vet = ttk.Combobox(form, state="readonly", width=22)
        self.vet.grid(row=0, column=3, padx=5, pady=3)

        ttk.Label(form, text="Sekreter:").grid(row=1, column=0, sticky="w")
        self.sekreter = ttk.Combobox(form, state="readonly", width=22)
        self.sekreter.grid(row=1, column=1, padx=5, pady=3)

        ttk.Label(form, text="Tarih (YYYY-AA-GG):").grid(row=1, column=2, sticky="w")
        self.tarih = ttk.Entry(form, width=24)
        self.tarih.grid(row=1, column=3, padx=5, pady=3)

        ttk.Label(form, text="Saat:").grid(row=2, column=0, sticky="w")
        self.saat = ttk.Combobox(form, values=self.SAATLER, state="readonly", width=22)
        self.saat.grid(row=2, column=1, padx=5, pady=3)

        ttk.Label(form, text="Durum:").grid(row=2, column=2, sticky="w")
        self.durum = ttk.Combobox(form, values=self.DURUMLAR, state="readonly", width=22)
        self.durum.grid(row=2, column=3, padx=5, pady=3)
        self.durum.set("Bekliyor")

        # --- Butonlar ---
        butonlar = ttk.Frame(self)
        butonlar.pack(fill="x", pady=10)
        ttk.Button(butonlar, text="Ekle", command=self.ekle).pack(side="left")
        ttk.Button(butonlar, text="Güncelle", command=self.guncelle).pack(side="left", padx=5)
        ttk.Button(butonlar, text="Sil", command=self.sil).pack(side="left")
        ttk.Button(butonlar, text="Formu Temizle", command=self.temizle).pack(side="left", padx=5)

        self.secili_no = None
        self.secenekleri_yukle()
        self.tumunu_goster()

    def secenekleri_yukle(self):
        """Acilir listeleri veritabanindan doldurur."""
        veterinerler = sorgu("SELECT p.personel_no, p.ad || ' ' || p.soyad "
                             "FROM veteriner v JOIN personel p ON p.personel_no = v.personel_no "
                             "ORDER BY 1")
        vet_listesi = [f"{n} - {a}" for n, a in veterinerler]
        self.f_vet["values"] = vet_listesi
        self.vet["values"] = vet_listesi
        hayvanlar = sorgu("SELECT hayvan_no, ad FROM hayvan ORDER BY 1")
        self.hayvan["values"] = [f"{n} - {a}" for n, a in hayvanlar]
        sekreterler = sorgu("SELECT p.personel_no, p.ad || ' ' || p.soyad "
                            "FROM sekreter s JOIN personel p ON p.personel_no = s.personel_no "
                            "ORDER BY 1")
        self.sekreter["values"] = [f"{n} - {a}" for n, a in sekreterler]

    def listeyi_doldur(self, satirlar):
        self.liste.delete(*self.liste.get_children())
        for s in satirlar:
            # saati 10:00:00 yerine 10:00 olarak goster
            s = list(s)
            s[2] = str(s[2])[:5]
            self.liste.insert("", "end", values=s)

    def tumunu_goster(self):
        self.f_vet.set("")
        self.f_tarih.delete(0, "end")
        try:
            self.listeyi_doldur(sorgu(
                "SELECT r.randevu_no, r.tarih, r.saat, h.ad, s.ad || ' ' || s.soyad, "
                "p.ad || ' ' || p.soyad, r.durum "
                "FROM randevu r "
                "JOIN hayvan h ON h.hayvan_no = r.hayvan_no "
                "JOIN hayvan_sahibi s ON s.sahip_no = h.sahip_no "
                "JOIN personel p ON p.personel_no = r.veteriner_no "
                "ORDER BY r.tarih, r.saat"))
        except Exception as h:
            hata_mesaji(h)

    # LISTELEME: veteriner secilirse veteriner_randevulari fonksiyonu kullanilir
    def listele(self):
        tarih = self.f_tarih.get().strip() or None
        if not self.f_vet.get() and not tarih:
            messagebox.showwarning("Eksik bilgi", "Veteriner veya tarih seçin.")
            return
        try:
            if self.f_vet.get():
                vet_adi = self.f_vet.get().split(" - ")[1]
                satirlar = sorgu("SELECT * FROM veteriner_randevulari(%s, %s)",
                                 (no_al(self.f_vet.get()), tarih))
                # fonksiyon veteriner adini dondurmedigi icin araya eklenir
                satirlar = [s[:5] + (vet_adi,) + s[5:] for s in satirlar]
            else:
                satirlar = sorgu(
                    "SELECT r.randevu_no, r.tarih, r.saat, h.ad, s.ad || ' ' || s.soyad, "
                    "p.ad || ' ' || p.soyad, r.durum "
                    "FROM randevu r "
                    "JOIN hayvan h ON h.hayvan_no = r.hayvan_no "
                    "JOIN hayvan_sahibi s ON s.sahip_no = h.sahip_no "
                    "JOIN personel p ON p.personel_no = r.veteriner_no "
                    "WHERE r.tarih = %s ORDER BY r.saat", (tarih,))
            self.listeyi_doldur(satirlar)
            if not satirlar:
                bilgi(self, "Randevu bulunamadı.")
        except Exception as h:
            hata_mesaji(h)

    def secildi(self, event):
        secim = self.liste.selection()
        if not secim:
            return
        self.secili_no = self.liste.item(secim[0])["values"][0]
        hayvan_no, vet_no, sekreter_no, tarih, saat, durum = sorgu(
            "SELECT hayvan_no, veteriner_no, sekreter_no, tarih, saat, durum "
            "FROM randevu WHERE randevu_no = %s", (self.secili_no,))[0]
        self.secim_yap(self.hayvan, hayvan_no)
        self.secim_yap(self.vet, vet_no)
        self.secim_yap(self.sekreter, sekreter_no)
        self.tarih.delete(0, "end"); self.tarih.insert(0, str(tarih))
        self.saat.set(str(saat)[:5])
        self.durum.set(durum)

    def secim_yap(self, kutu, numara):
        for deger in kutu["values"]:
            if no_al(deger) == numara:
                kutu.set(deger)
                return
        kutu.set("")

    def form_degerleri(self):
        if not (self.hayvan.get() and self.vet.get() and self.sekreter.get()
                and self.tarih.get() and self.saat.get() and self.durum.get()):
            messagebox.showwarning("Eksik bilgi", "Tüm alanları doldurun.")
            return None
        return (self.tarih.get(), self.saat.get(), self.durum.get(),
                no_al(self.hayvan.get()), no_al(self.vet.get()), no_al(self.sekreter.get()))

    # EKLEME (cakisma varsa tetikleyici engeller, mesaji gosterilir)
    def ekle(self):
        degerler = self.form_degerleri()
        if degerler is None:
            return
        if self.durum.get() != "Bekliyor":
            messagebox.showwarning("Uyarı", "Yeni randevu 'Bekliyor' durumunda eklenir.")
            return
        try:
            komut("INSERT INTO randevu (tarih, saat, durum, hayvan_no, veteriner_no, sekreter_no) "
                  "VALUES (%s, %s, %s, %s, %s, %s)", degerler)
            self.temizle()
            self.tumunu_goster()
            bilgi(self, "Randevu eklendi.")
        except Exception as h:
            hata_mesaji(h)

    # GUNCELLEME: sadece bekleyen randevu; iptal icin durum 'İptal' secilip guncellenir
    def guncelle(self):
        if self.secili_no is None:
            messagebox.showwarning("Uyarı", "Önce listeden bir randevu seçin.")
            return
        degerler = self.form_degerleri()
        if degerler is None:
            return
        # Sadece bekleyen randevular guncellenebilir;
        # tamamlanan veya iptal edilen randevularda degisiklik yapilamaz.
        mevcut_durum = sorgu("SELECT durum FROM randevu WHERE randevu_no = %s",
                             (self.secili_no,))[0][0]
        if mevcut_durum != "Bekliyor":
            messagebox.showwarning("Uyarı", "Sadece bekleyen randevular güncellenebilir.")
            return
        if self.durum.get() == "Tamamlandı":
            messagebox.showwarning("Uyarı", "Randevu, muayene kaydedildiğinde "
                                   "otomatik olarak tamamlanır.")
            return
        try:
            komut("UPDATE randevu SET tarih = %s, saat = %s, durum = %s, hayvan_no = %s, "
                  "veteriner_no = %s, sekreter_no = %s WHERE randevu_no = %s",
                  degerler + (self.secili_no,))
            self.tumunu_goster()
            bilgi(self, "Randevu güncellendi.")
        except Exception as h:
            hata_mesaji(h)

    # SILME
    def sil(self):
        if self.secili_no is None:
            messagebox.showwarning("Uyarı", "Önce listeden bir randevu seçin.")
            return
        mevcut_durum = sorgu("SELECT durum FROM randevu WHERE randevu_no = %s",
                             (self.secili_no,))[0][0]
        if mevcut_durum != "Bekliyor":
            messagebox.showwarning("Uyarı", "Sadece bekleyen randevular silinebilir.")
            return
        if not messagebox.askyesno("Onay", "Seçili randevu silinsin mi?"):
            return
        try:
            komut("DELETE FROM randevu WHERE randevu_no = %s", (self.secili_no,))
            self.temizle()
            self.tumunu_goster()
            bilgi(self, "Randevu silindi.")
        except Exception as h:
            hata_mesaji(h, "Bu randevunun muayenesi yapılmış, silinemez.")

    def temizle(self):
        self.secili_no = None
        for kutu in (self.hayvan, self.vet, self.sekreter, self.saat):
            kutu.set("")
        self.tarih.delete(0, "end")
        self.durum.set("Bekliyor")
        self.liste.selection_remove(self.liste.selection())


# =====================================================================
# 3) MUAYENE SEKMESI
#    Muayene kaydedilince fatura tetikleyiciyle otomatik olusur.
#    Ilac eklenince stok tetikleyiciyle duser, fatura artar.
#    Asi eklenince fatura tetikleyiciyle artar.
# =====================================================================
class MuayeneSekmesi(ttk.Frame):
    def __init__(self, ust):
        super().__init__(ust, padding=10)

        # --- 1) Muayene listesi ---
        sutunlar = ("no", "tarih", "hayvan", "veteriner", "sikayet", "fatura", "odeme")
        basliklar = ("No", "Tarih", "Hayvan", "Veteriner", "Şikayet", "Fatura (TL)", "Ödeme")
        self.liste = ttk.Treeview(self, columns=sutunlar, show="headings", height=7)
        for s, b in zip(sutunlar, basliklar):
            self.liste.heading(s, text=b)
            self.liste.column(s, width=50 if s == "no" else 125)
        self.liste.pack(fill="both", expand=True)
        self.liste.bind("<<TreeviewSelect>>", self.secildi)

        # --- 2) Secili muayenenin detayi ve tedavi ekleme ---
        detay = ttk.LabelFrame(self, text="Seçili Muayene", padding=8)
        detay.pack(fill="x", pady=8)

        self.bilgi = ttk.Label(detay, text="Listeden bir muayene seçin.")
        self.bilgi.pack(anchor="w")

        t_sutun = ("tur", "ad", "detay", "tutar")
        t_baslik = ("Tür", "Ad", "Detay", "Tutar (TL)")
        self.tedavi = ttk.Treeview(detay, columns=t_sutun, show="headings", height=5)
        for s, b in zip(t_sutun, t_baslik):
            self.tedavi.heading(s, text=b)
        self.tedavi.column("tur", width=80)
        self.tedavi.column("ad", width=200)
        self.tedavi.column("detay", width=330)
        self.tedavi.column("tutar", width=100)
        self.tedavi.pack(fill="x", pady=5)

        ekle = ttk.Frame(detay)
        ekle.pack(fill="x")

        ttk.Label(ekle, text="Teşhis:").grid(row=0, column=0, sticky="w")
        self.teshis = ttk.Combobox(ekle, state="readonly", width=28)
        self.teshis.grid(row=0, column=1, padx=5, pady=2, sticky="w")
        ttk.Button(ekle, text="Teşhis Ekle", command=self.teshis_ekle).grid(
            row=0, column=5, sticky="ew", pady=2)

        ttk.Label(ekle, text="İlaç:").grid(row=1, column=0, sticky="w")
        self.ilac = ttk.Combobox(ekle, state="readonly", width=28)
        self.ilac.grid(row=1, column=1, padx=5, pady=2, sticky="w")
        ttk.Label(ekle, text="Adet:").grid(row=1, column=2, sticky="w")
        self.adet = ttk.Spinbox(ekle, from_=1, to=50, width=5)
        self.adet.set(1)
        self.adet.grid(row=1, column=3, padx=5, sticky="w")
        self.kullanim = ttk.Entry(ekle, width=22)
        self.kullanim.insert(0, "Günde 1 kez")
        self.kullanim.grid(row=1, column=4, padx=5, sticky="w")
        ttk.Button(ekle, text="İlaç Ekle", command=self.ilac_ekle).grid(
            row=1, column=5, sticky="ew", pady=2)

        ttk.Label(ekle, text="Aşı:").grid(row=2, column=0, sticky="w")
        self.asi = ttk.Combobox(ekle, state="readonly", width=28)
        self.asi.grid(row=2, column=1, padx=5, pady=2, sticky="w")
        ttk.Label(ekle, text="Teknisyen:").grid(row=2, column=2, sticky="w")
        self.teknisyen = ttk.Combobox(ekle, state="readonly", width=20)
        self.teknisyen.grid(row=2, column=3, columnspan=2, padx=5, sticky="w")
        ttk.Button(ekle, text="Aşı Ekle", command=self.asi_ekle).grid(
            row=2, column=5, sticky="ew", pady=2)

        ttk.Button(ekle, text="Faturayı Ödendi Yap", command=self.odendi_yap).grid(
            row=3, column=5, sticky="ew", pady=(6, 0))

        # --- 3) Yeni muayene ---
        yeni = ttk.LabelFrame(self, text="Yeni Muayene (bekleyen randevu için)", padding=8)
        yeni.pack(fill="x")

        ttk.Label(yeni, text="Randevu:").grid(row=0, column=0, sticky="w")
        self.randevu = ttk.Combobox(yeni, state="readonly", width=45)
        self.randevu.grid(row=0, column=1, columnspan=3, padx=5, pady=2, sticky="w")
        self.randevu_bilgi = ttk.Label(yeni, text="", foreground="#d9822b")
        self.randevu_bilgi.grid(row=0, column=4, padx=5, sticky="w")

        ttk.Label(yeni, text="Şikayet:").grid(row=1, column=0, sticky="w")
        self.sikayet = ttk.Entry(yeni, width=30)
        self.sikayet.grid(row=1, column=1, padx=5, pady=2)
        ttk.Label(yeni, text="Bulgular:").grid(row=1, column=2, sticky="w")
        self.bulgular = ttk.Entry(yeni, width=30)
        self.bulgular.grid(row=1, column=3, padx=5, pady=2)

        ttk.Label(yeni, text="Ücret (TL):").grid(row=2, column=0, sticky="w")
        self.ucret = ttk.Entry(yeni, width=12)
        self.ucret.grid(row=2, column=1, padx=5, pady=2, sticky="w")
        ttk.Button(yeni, text="Muayeneyi Kaydet", command=self.muayene_kaydet).grid(
            row=2, column=3, sticky="e", pady=2)

        self.secili_no = None
        self.secenekleri_yukle()
        self.listeyi_yenile()

    def secenekleri_yukle(self):
        """Acilir listeleri veritabanindan doldurur."""
        self.teshis["values"] = [f"{n} - {a}" for n, a in
                                 sorgu("SELECT teshis_no, teshis_adi FROM teshis ORDER BY 1")]
        self.ilac["values"] = [f"{n} - {a} (stok {s})" for n, a, s in
                               sorgu("SELECT ilac_no, ilac_adi, stok_miktari FROM ilac ORDER BY 1")]
        self.asi["values"] = [f"{n} - {a}" for n, a in
                              sorgu("SELECT asi_no, asi_adi FROM asi ORDER BY 1")]
        self.teknisyen["values"] = [f"{n} - {a}" for n, a in sorgu(
            "SELECT p.personel_no, p.ad || ' ' || p.soyad FROM teknisyen t "
            "JOIN personel p ON p.personel_no = t.personel_no ORDER BY 1")]
        # Sadece bekleyen ve henuz muayenesi olmayan randevular
        self.randevu["values"] = [
            f"{n} - {t} {str(s)[:5]} {h} ({v})" for n, t, s, h, v in sorgu(
                "SELECT r.randevu_no, r.tarih, r.saat, h.ad, p.ad || ' ' || p.soyad "
                "FROM randevu r JOIN hayvan h ON h.hayvan_no = r.hayvan_no "
                "JOIN personel p ON p.personel_no = r.veteriner_no "
                "WHERE r.durum = 'Bekliyor' "
                "AND NOT EXISTS (SELECT 1 FROM muayene m WHERE m.randevu_no = r.randevu_no) "
                "ORDER BY r.tarih, r.saat")]
        if self.randevu["values"]:
            self.randevu_bilgi.config(text="")
        else:
            self.randevu.set("")
            self.randevu_bilgi.config(text="Bekleyen randevu yok.")

    def listeyi_yenile(self):
        self.liste.delete(*self.liste.get_children())
        for satir in sorgu(
                "SELECT m.muayene_no, m.muayene_tarihi, h.ad, p.ad || ' ' || p.soyad, "
                "m.sikayet, f.toplam_tutar, f.odeme_durumu "
                "FROM muayene m "
                "JOIN randevu r ON r.randevu_no = m.randevu_no "
                "JOIN hayvan h ON h.hayvan_no = r.hayvan_no "
                "JOIN personel p ON p.personel_no = r.veteriner_no "
                "LEFT JOIN fatura f ON f.muayene_no = m.muayene_no "
                "ORDER BY m.muayene_tarihi, m.muayene_no"):
            self.liste.insert("", "end", iid=str(satir[0]), values=satir)
        # secili muayene varsa secimi ve detayi koru
        if self.secili_no is not None and self.liste.exists(str(self.secili_no)):
            self.liste.selection_set(str(self.secili_no))
            self.liste.see(str(self.secili_no))
            self.detayi_goster()

    def secildi(self, event):
        secim = self.liste.selection()
        if secim:
            self.secili_no = int(secim[0])
            self.detayi_goster()

    def detayi_goster(self):
        hayvan, bulgular, tutar, odeme = sorgu(
            "SELECT h.ad, m.bulgular, f.toplam_tutar, f.odeme_durumu "
            "FROM muayene m JOIN randevu r ON r.randevu_no = m.randevu_no "
            "JOIN hayvan h ON h.hayvan_no = r.hayvan_no "
            "LEFT JOIN fatura f ON f.muayene_no = m.muayene_no "
            "WHERE m.muayene_no = %s", (self.secili_no,))[0]
        self.bilgi.config(text=f"Muayene {self.secili_no} - {hayvan} - Bulgular: {bulgular or '-'}"
                               f"   |   Fatura toplamı: {tutar} TL ({odeme})")
        self.tedavi.delete(*self.tedavi.get_children())
        for satir in sorgu(
                "SELECT 'Teşhis', t.teshis_adi, t.aciklama, NULL "
                "FROM muayene_teshis mt JOIN teshis t ON t.teshis_no = mt.teshis_no "
                "WHERE mt.muayene_no = %s "
                "UNION ALL "
                "SELECT 'İlaç', i.ilac_adi, ri.adet || ' adet - ' || ri.kullanim_sekli, "
                "ri.adet * i.birim_fiyat "
                "FROM recete r JOIN recete_ilac ri ON ri.recete_no = r.recete_no "
                "JOIN ilac i ON i.ilac_no = ri.ilac_no WHERE r.muayene_no = %s "
                "UNION ALL "
                "SELECT 'Aşı', a.asi_adi, 'Teknisyen: ' || p.ad || ' ' || p.soyad || "
                "' - Sonraki doz: ' || au.sonraki_doz_tarihi, a.ucret "
                "FROM asi_uygulama au JOIN asi a ON a.asi_no = au.asi_no "
                "JOIN personel p ON p.personel_no = au.teknisyen_no "
                "WHERE au.muayene_no = %s",
                (self.secili_no, self.secili_no, self.secili_no)):
            self.tedavi.insert("", "end", values=["" if d is None else d for d in satir])

    def secim_kontrol(self):
        if self.secili_no is None:
            messagebox.showwarning("Uyarı", "Önce listeden bir muayene seçin.")
            return False
        return True

    def islem_sonrasi(self, mesaj):
        self.ilac.set("")          # secim temizlenir, eski stok yazisi kalmaz
        self.secenekleri_yukle()   # ilac stoklari guncellensin
        self.listeyi_yenile()      # fatura tutari guncellensin
        bilgi(self, mesaj)

    # TESHIS EKLEME
    def teshis_ekle(self):
        if not self.secim_kontrol():
            return
        if not self.teshis.get():
            messagebox.showwarning("Eksik bilgi", "Bir teşhis seçin.")
            return
        try:
            komut("INSERT INTO muayene_teshis (muayene_no, teshis_no) VALUES (%s, %s)",
                  (self.secili_no, no_al(self.teshis.get())))
            self.teshis.set("")   
            self.islem_sonrasi("Teşhis eklendi.")
        except Exception as h:
            hata_mesaji(h)

    # ILAC EKLEME: recete yoksa once olusturulur, ikisi tek islemde yapilir.
    # Stok yetmezse tetikleyici hata verir ve islemin tamami geri alinir.
    def ilac_ekle(self):
        if not self.secim_kontrol():
            return
        if not (self.ilac.get() and self.kullanim.get()):
            messagebox.showwarning("Eksik bilgi", "İlaç ve kullanım şeklini girin.")
            return
        try:
            with baglan() as bag:
                with bag.cursor() as cur:
                    cur.execute("INSERT INTO recete (muayene_no, recete_tarihi) "
                                "SELECT muayene_no, muayene_tarihi FROM muayene m "
                                "WHERE muayene_no = %s AND NOT EXISTS "
                                "(SELECT 1 FROM recete r WHERE r.muayene_no = m.muayene_no)",
                                (self.secili_no,))
                    cur.execute("INSERT INTO recete_ilac (recete_no, ilac_no, adet, kullanim_sekli) "
                                "VALUES ((SELECT recete_no FROM recete WHERE muayene_no = %s), "
                                "%s, %s, %s)",
                                (self.secili_no, no_al(self.ilac.get()),
                                 int(self.adet.get()), self.kullanim.get()))
                bag.commit()
            self.islem_sonrasi("İlaç reçeteye eklendi.")
        except Exception as h:
            hata_mesaji(h)

    # ASI EKLEME: sonraki doz tarihi = uygulama tarihi + asinin tekrar gunu
    def asi_ekle(self):
        if not self.secim_kontrol():
            return
        if not (self.asi.get() and self.teknisyen.get()):
            messagebox.showwarning("Eksik bilgi", "Aşı ve teknisyen seçin.")
            return
        try:
            komut("INSERT INTO asi_uygulama (muayene_no, asi_no, teknisyen_no, "
                  "uygulama_tarihi, sonraki_doz_tarihi) "
                  "SELECT m.muayene_no, a.asi_no, %s, m.muayene_tarihi, "
                  "m.muayene_tarihi + a.tekrar_gun "
                  "FROM muayene m, asi a WHERE m.muayene_no = %s AND a.asi_no = %s",
                  (no_al(self.teknisyen.get()), self.secili_no, no_al(self.asi.get())))
            self.asi.set("")         
            self.teknisyen.set("")
            self.islem_sonrasi("Aşı eklendi.")
        except Exception as h:
            hata_mesaji(h)

    def odendi_yap(self):
        if not self.secim_kontrol():
            return
        try:
            komut("UPDATE fatura SET odeme_durumu = 'Ödendi' WHERE muayene_no = %s",
                  (self.secili_no,))
            self.islem_sonrasi("Fatura ödendi olarak işaretlendi.")
        except Exception as h:
            hata_mesaji(h)

    # YENI MUAYENE: muayene eklenir. Tetikleyici faturayi olusturur ve
    # randevunun durumunu 'Tamamlandı' yapar.
    def muayene_kaydet(self):
        if not self.randevu["values"]:
            messagebox.showwarning("Uyarı", "Bekleyen randevu yok. "
                                   "Önce Randevular sekmesinden randevu ekleyin.")
            return
        if not (self.randevu.get() and self.sikayet.get() and self.ucret.get()):
            messagebox.showwarning("Eksik bilgi", "Randevu, şikayet ve ücret zorunludur.")
            return
        try:
            ucret = float(self.ucret.get().replace(",", "."))
        except ValueError:
            messagebox.showwarning("Hatalı bilgi", "Ücret bir sayı olmalıdır.")
            return
        randevu_no = no_al(self.randevu.get())
        try:
            with baglan() as bag:
                with bag.cursor() as cur:
                    cur.execute("INSERT INTO muayene (randevu_no, muayene_tarihi, sikayet, "
                                "bulgular, ucret) "
                                "SELECT randevu_no, tarih, %s, %s, %s FROM randevu "
                                "WHERE randevu_no = %s RETURNING muayene_no",
                                (self.sikayet.get(), self.bulgular.get() or None,
                                 ucret, randevu_no))
                    yeni_no = cur.fetchone()[0]
                bag.commit()
            self.secili_no = yeni_no
            for kutu in (self.sikayet, self.bulgular, self.ucret):
                kutu.delete(0, "end")
            self.randevu.set("")
            self.islem_sonrasi("Muayene kaydedildi, fatura otomatik oluşturuldu.")
        except Exception as h:
            hata_mesaji(h)


# =====================================================================
# 4) CIRO SEKMESI
# =====================================================================
class CiroSekmesi(ttk.Frame):
    def __init__(self, ust):
        super().__init__(ust, padding=20)
        ttk.Label(self, text="Yıl:").grid(row=0, column=0, sticky="w")
        self.yil = ttk.Spinbox(self, from_=2020, to=2035, width=8)
        self.yil.set(2026)
        self.yil.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Ay:").grid(row=1, column=0, sticky="w")
        self.ay = ttk.Spinbox(self, from_=1, to=12, width=8)
        self.ay.set(11)
        self.ay.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(self, text="Ciroyu Hesapla", command=self.hesapla).grid(
            row=2, column=0, columnspan=2, pady=10)
        self.sonuc = ttk.Label(self, text="", font=("Helvetica", 16, "bold"))
        self.sonuc.grid(row=3, column=0, columnspan=2)

    # aylik_ciro fonksiyonunu kullanir
    def hesapla(self):
        try:
            ciro = sorgu("SELECT aylik_ciro(%s, %s)",
                         (int(self.yil.get()), int(self.ay.get())))[0][0]
            self.sonuc.config(text=f"Ödenmiş faturaların toplamı: {ciro} TL")
        except Exception as h:
            hata_mesaji(h)


# =====================================================================
# ANA PENCERE
# =====================================================================
def main():
    pencere = tk.Tk()
    pencere.title("Veteriner Kliniği Takip ve Yönetim Sistemi")
    pencere.geometry("1000x780")

    try:
        baglan().close()
    except Exception as h:
        messagebox.showerror("Bağlantı hatası",
                             f"Veritabanına bağlanılamadı:\n{h}")
        pencere.destroy()
        return

    sekmeler = ttk.Notebook(pencere)
    sekmeler.pack(fill="both", expand=True)
    hayvan_sekmesi = HayvanSekmesi(sekmeler)
    sekmeler.add(hayvan_sekmesi, text="Hayvanlar")
    randevu_sekmesi = RandevuSekmesi(sekmeler)
    sekmeler.add(randevu_sekmesi, text="Randevular")
    muayene_sekmesi = MuayeneSekmesi(sekmeler)
    sekmeler.add(muayene_sekmesi, text="Muayene")
    sekmeler.add(CiroSekmesi(sekmeler), text="Ciro")

    # Bir sekmeye gecilince listesi ve acilir kutulari yenilenir
    # (baska sekmede yapilan degisiklikler hemen gorunsun diye)
    def sekme_degisti(event):
        secili = sekmeler.select()
        if secili == str(hayvan_sekmesi):
            hayvan_sekmesi.ara()   
        elif secili == str(randevu_sekmesi):
            randevu_sekmesi.secenekleri_yukle()
            randevu_sekmesi.tumunu_goster()
        elif secili == str(muayene_sekmesi):
            muayene_sekmesi.secenekleri_yukle()
            muayene_sekmesi.listeyi_yenile()
    sekmeler.bind("<<NotebookTabChanged>>", sekme_degisti)

    pencere.mainloop()


if __name__ == "__main__":
    main()
