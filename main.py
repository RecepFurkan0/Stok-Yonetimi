import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3

class Veritabani:
    def __init__(self):
        self. conn = sqlite3.connect('veritabani.db')
        self. cursor = self.conn.cursor()
        self.tablo_olustur()

    def tablo_olustur(self):
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS Urunler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            urun_adi TEXT,
            fiyat REAL,
            adet INTEGER,
            kritik_stok INTEGER
            )
        ''')
        self.conn.commit()


    def urun_ekle(self, urun_adi, fiyat, adet, kritik_stok):
        self.cursor.execute("INSERT INTO Urunler (urun_adi, fiyat, adet, kritik_stok) VALUES (?,?,?,?)", (urun_adi, fiyat, adet, kritik_stok))
        self.conn.commit()

    def urun_sil(self, urun_id):
        self.cursor.execute("DELETE FROM Urunler WHERE id = ?", (urun_id,))
        self.conn.commit()

    def urun_guncelle(self, urun_id, urun_adi, fiyat, adet, kritik_stok):
        self.cursor.execute("UPDATE Urunler SET urun_adi = ?, fiyat = ?, adet = ?, kritik_stok = ? WHERE id = ? ", (urun_adi, fiyat, adet, kritik_stok, urun_id))
        self.conn.commit()

    def tum_urunleri_getir(self):
        self.cursor.execute("SELECT * FROM Urunler")
        return self.cursor.fetchall()

    def urun_ara(self, kelime):
        self.cursor.execute("SELECT * FROM Urunler WHERE urun_adi LIKE ?", ("%" + kelime + "%",))
        return self.cursor.fetchall()

    def kritik_stoklari_getir(self):
        self.cursor.execute("SELECT * FROM Urunler WHERE adet <= kritik_stok")
        return self.cursor.fetchall()


class StokUygulamasi:
    def __init__(self, pencere):
        self.pencere = pencere
        self.pencere.title("Stok Takip Sistemi")
        self.pencere.geometry("1000x600")
        self.db = Veritabani()

        frame_giris = tk.LabelFrame(self.pencere, text="Ürün İşlemleri")
        frame_giris.pack(padx=10, pady=10, fill="x")

        tk.Label(frame_giris, text="Ürün Adı:").grid(row=0, column=0, padx=5, pady=5)
        self.giris_ad = tk.Entry(frame_giris)
        self.giris_ad.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_giris, text="Fiyat:").grid(row=0, column=2, padx=5, pady=5)
        self.giris_fiyat = tk.Entry(frame_giris)
        self.giris_fiyat.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(frame_giris, text="Adet:").grid(row=0, column=4, padx=5, pady=5)
        self.giris_adet = tk.Entry(frame_giris)
        self.giris_adet.grid(row=0, column=5, padx=5, pady=5)

        tk.Label(frame_giris, text="Kritik stok:").grid(row=0, column=6, padx=5, pady=5)
        self.giris_kritik_stok = tk.Entry(frame_giris)
        self.giris_kritik_stok.grid(row=0, column=7, padx=5, pady=5)

        frame_buton = tk.Frame(self.pencere)
        frame_buton.pack(pady=10)

        tk.Button(frame_buton, text="Ekle", command=self.ekle, width=15, bg="#4CAF50", fg="white").grid(row=0, column=0, padx=5)
        tk.Button(frame_buton, text="Güncelle", command=self.guncelle, width=15, bg="#2196F3", fg="white").grid(row=0, column=1, padx=5)
        tk.Button(frame_buton, text="Sil", command=self.sil, width=15, bg="#F44336", fg="white").grid(row=0, column=2, padx=5)
        tk.Button(frame_buton, text="Temizle", command=self.temizle, width=15, bg="#FF9800", fg="white").grid(row=0, column=3, padx=5)

        frame_ara = tk.Frame(self.pencere)
        frame_ara.pack(pady=5)

        tk.Label(frame_ara, text="Ürün Ara:").pack(side=tk.LEFT)
        self.giris_ara = tk.Entry(frame_ara)
        self.giris_ara.pack(side=tk.LEFT, padx=5)
        tk.Button(frame_ara, text="Ara", command=self.ara, width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_ara, text="Tümünü Göster", command=self.listele).pack(side=tk.LEFT, padx=5)

        tk.Button(frame_ara, text="Kritik Stokları Göster", command=self.kritik_stok_filtrele, bg="#D32F2F", fg="white").pack(side=tk.LEFT, padx=20)


        self.liste = ttk.Treeview(self.pencere, columns=("ID", "Ürün Adı","Fiyat","Adet", "Kritik Stok"), show="headings")
        self.liste.heading("ID", text="ID")
        self.liste.heading("Ürün Adı", text="Ürün Adı")
        self.liste.heading("Fiyat", text="Fiyat")
        self.liste.heading("Adet", text="Stok Adedi")
        self.liste.heading("Kritik Stok", text="Kritik Seviye")

        self.liste.column("ID", width=30)
        self.liste.column("Ürün Adı", width=200)
        self.liste.column("Fiyat", width=100)
        self.liste.column("Adet", width=100)
        self.liste.column("Kritik Stok", width=100)

        self.liste.pack(fill="both", expand=True, padx=10, pady=10)

        self.liste.bind("<Double-1>", self.secileni_doldur)

        self.liste.tag_configure('kritik', background="#ffcccc")

        self.listele()

        self.pencere.protocol("WM_DELETE_WINDOW", self.uygulamayi_kapat)

    def ekle(self):
        if not self.giris_ad.get().strip():
            messagebox.showerror("Hata", "Ürün adı boş olamaz!")
            return

        if not self.giris_fiyat.get().strip():
            messagebox.showerror("Hata","Fiyat alanı boş bırakılamaz!")
            return

        try:
            self.db.urun_ekle(self.giris_ad.get(), float(self.giris_fiyat.get()), int(self.giris_adet.get()), int(self.giris_kritik_stok.get()))
            self.listele()
            self.temizle()
            messagebox.showinfo("Başarılı","Ürün Eklendi")
        except ValueError:
            messagebox.showerror("Hata","Lütfen sayısal değerleri doğru giriniz!")

    def listele(self):
        for i in self.liste.get_children():
            self.liste.delete(i)

        veriler = self.db.tum_urunleri_getir()
        for veri in veriler:
            if veri[3] <= veri[4]:
                self.liste.insert("", "end", values=veri, tags=('kritik',))
            else:
                self.liste.insert("", "end", values=veri)

    def kritik_stok_filtrele(self):
        for i in self.liste.get_children():
            self.liste.delete(i)

        veriler = self.db.kritik_stoklari_getir()

        if not veriler:
            messagebox.showinfo("Bilgi","Kritik seviyede ürün bulunmuyor!")
            self.listele()
            return

        for veri in veriler:
            self.liste.insert("", "end", values=veri, tags=('kritik',))

    def sil(self):
        secili = self.liste.selection()
        if not secili:
            messagebox.showwarning("Uyarı","Lütfen silinecek ürünü seçin")
            return

        item = self.liste.item(secili[0])
        self.db.urun_sil(item['values'][0])
        self.listele()
        self.temizle()
        messagebox.showinfo("Bilgi","Ürün Silindi")

    def guncelle(self):
        secili = self.liste.selection()
        if not secili:
            messagebox.showwarning("Uyarı","Güncellenecek ürünü seçin")
            return

        if not self.giris_ad.get().strip():
            messagebox.showerror("Hata","Ürün adı boş olamaz!")
            return

        item = self.liste.item(secili[0])
        try:
            self.db.urun_guncelle(item['values'][0], self.giris_ad.get(), float(self.giris_fiyat.get()), int(self.giris_adet.get()), int(self.giris_kritik_stok.get()))
            self.listele()
            self.temizle()
            messagebox.showinfo("Bilgi","Ürün Güncellendi")
        except ValueError:
            messagebox.showerror("Hata","Değerleri kontrol ediniz")

    def secileni_doldur(self, event):
        self.temizle()
        secili = self.liste.selection()
        if not secili: return
        item = self.liste.item(secili[0])
        degerleri = item['values']
        self.giris_ad.insert(0, degerleri[1])
        self.giris_fiyat.insert(0, str(degerleri[2]))
        self.giris_adet.insert(0, str(degerleri[3]))
        self.giris_kritik_stok.insert(0, str(degerleri[4]))

    def ara(self):
        kelime = self.giris_ara.get()

        if not kelime:
            self.listele()
            return

        sonuclar = self.db.urun_ara(kelime)
        for i in self.liste.get_children():
            self.liste.delete(i)
        for veri in sonuclar:
            if veri[3] <= veri[4]:
                self.liste.insert("", "end", values=veri, tags=('kritik',))
            else:
                self.liste.insert("", "end", values=veri)

    def temizle(self):
        self.giris_ad.delete(0, tk.END)
        self.giris_fiyat.delete(0, tk.END)
        self.giris_adet.delete(0, tk.END)
        self.giris_kritik_stok.delete(0, tk.END)
        self.giris_ara.delete(0, tk.END)

    def uygulamayi_kapat(self):
        if messagebox.askokcancel("Çıkış","Programdan çıkmak istiyor musunuz?"):
            self.db.conn.close()
            self.pencere.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = StokUygulamasi(root)
    root.mainloop()
