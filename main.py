
import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os

# Class untuk menyimpan data buku
class Buku:
    def __init__(self, id_buku, judul, penulis, kategori, stok):
        self.id_buku = id_buku
        self.judul = judul
        self.penulis = penulis
        self.kategori = kategori
        self.stok = stok

    def ke_dict(self):
        return {
            "id": self.id_buku,
            "judul": self.judul,
            "penulis": self.penulis,
            "kategori": self.kategori,
            "stok": self.stok
        }

# Class utama aplikasi
class RuangBukuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RuangBuku - Pengelolaan Koleksi Buku")
        self.root.geometry("900x600")
        self.root.configure(bg="#F4F7F5")

        # Lokasi file CSV
        self.folder_data = os.path.join(
            os.path.dirname(__file__), "data"
        )
        self.file_buku = os.path.join(
            self.folder_data, "buku.csv"
        )

        self.daftar_buku = []
        self.arah_sort = {}

        self.siapkan_file()
        self.baca_data()
        self.buat_tampilan()
        self.tampilkan_data()

    # Membuat folder dan file jika belum tersedia
    def siapkan_file(self):
        os.makedirs(self.folder_data, exist_ok=True)

        if not os.path.exists(self.file_buku):
            with open(self.file_buku, "w", newline="",
                      encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([
                    "id", "judul", "penulis",
                    "kategori", "stok"
                ])

    # Membaca data buku dari CSV
    def baca_data(self):
        self.daftar_buku = []

        try:
            with open(self.file_buku, "r", newline="",
                      encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for baris in reader:
                    buku = Buku(
                        baris["id"],
                        baris["judul"],
                        baris["penulis"],
                        baris["kategori"],
                        int(baris["stok"])
                    )
                    self.daftar_buku.append(buku)

        except FileNotFoundError:
            messagebox.showerror(
                "Error", "File data buku tidak ditemukan."
            )
        except (ValueError, KeyError):
            messagebox.showerror(
                "Error", "Format data buku tidak valid."
            )

    # Menyimpan seluruh data buku ke CSV
    def simpan_data(self):
        with open(self.file_buku, "w", newline="",
                  encoding="utf-8") as file:
            fieldnames = [
                "id", "judul", "penulis",
                "kategori", "stok"
            ]

            writer = csv.DictWriter(
                file, fieldnames=fieldnames
            )
            writer.writeheader()

            for buku in self.daftar_buku:
                writer.writerow(buku.ke_dict())

    # Membuat tampilan aplikasi
    def buat_tampilan(self):
        judul = tk.Label(
            self.root,
            text="RUANGBUKU",
            font=("Arial", 23, "bold"),
            bg="#F4F7F5",
            fg="#246B50"
        )
        judul.pack(pady=(18, 3))

        subjudul = tk.Label(
            self.root,
            text="Sistem Informasi Pengelolaan Koleksi Buku",
            font=("Arial", 10),
            bg="#F4F7F5",
            fg="#555555"
        )
        subjudul.pack(pady=(0, 15))

        # Form input buku
        form = tk.LabelFrame(
            self.root,
            text="Tambah Buku",
            font=("Arial", 10, "bold"),
            bg="#F4F7F5",
            padx=12,
            pady=10
        )
        form.pack(fill="x", padx=20, pady=5)

        self.input_id = self.buat_input(
            form, "ID Buku", 0, 0
        )
        self.input_judul = self.buat_input(
            form, "Judul Buku", 0, 2
        )
        self.input_penulis = self.buat_input(
            form, "Penulis", 1, 0
        )
        self.input_kategori = self.buat_input(
            form, "Kategori", 1, 2
        )
        self.input_stok = self.buat_input(
            form, "Stok", 2, 0
        )

        tombol_tambah = tk.Button(
            form,
            text="Tambah Buku",
            command=self.tambah_buku,
            bg="#246B50",
            fg="white",
            padx=15,
            pady=5
        )
        tombol_tambah.grid(
            row=2, column=2, sticky="w", padx=5, pady=8
        )

        # Bagian pencarian
        pencarian = tk.Frame(
            self.root, bg="#F4F7F5"
        )
        pencarian.pack(fill="x", padx=20, pady=12)

        tk.Label(
            pencarian,
            text="Cari Buku:",
            bg="#F4F7F5",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        self.input_cari = tk.Entry(
            pencarian, width=35
        )
        self.input_cari.pack(
            side="left", padx=8
        )

        tk.Button(
            pencarian,
            text="Cari",
            command=self.cari_buku,
            bg="#246B50",
            fg="white"
        ).pack(side="left", padx=3)

        tk.Button(
            pencarian,
            text="Reset",
            command=self.tampilkan_data
        ).pack(side="left", padx=3)

        # Tabel data buku
        tabel_frame = tk.Frame(
            self.root, bg="#F4F7F5"
        )
        tabel_frame.pack(
            fill="both", expand=True, padx=20, pady=5
        )

        kolom = (
            "id", "judul", "penulis",
            "kategori", "stok"
        )

        self.tabel = ttk.Treeview(
            tabel_frame,
            columns=kolom,
            show="headings",
            height=12
        )

        nama_kolom = {
            "id": "ID Buku",
            "judul": "Judul Buku",
            "penulis": "Penulis",
            "kategori": "Kategori",
            "stok": "Stok"
        }

        for kolom_id, nama in nama_kolom.items():
            self.tabel.heading(
                kolom_id,
                text=nama,
                command=lambda c=kolom_id: self.urutkan_data(c)
            )

        self.tabel.column("id", width=90, anchor="center")
        self.tabel.column("judul", width=230)
        self.tabel.column("penulis", width=180)
        self.tabel.column("kategori", width=150)
        self.tabel.column("stok", width=80, anchor="center")

        scrollbar = ttk.Scrollbar(
            tabel_frame,
            orient="vertical",
            command=self.tabel.yview
        )

        self.tabel.configure(
            yscrollcommand=scrollbar.set
        )

        self.tabel.pack(
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")

        # Informasi jumlah buku
        self.label_total = tk.Label(
            self.root,
            text="Total buku: 0",
            bg="#F4F7F5",
            fg="#246B50",
            font=("Arial", 10, "bold")
        )
        self.label_total.pack(
            anchor="w", padx=22, pady=10
        )

    # Membuat label dan kolom input
    def buat_input(self, parent, teks, baris, kolom):
        tk.Label(
            parent,
            text=teks,
            bg="#F4F7F5"
        ).grid(
            row=baris,
            column=kolom,
            sticky="w",
            padx=5,
            pady=5
        )

        inputan = tk.Entry(parent, width=25)
        inputan.grid(
            row=baris,
            column=kolom + 1,
            padx=5,
            pady=5
        )

        return inputan

    # Menambahkan buku baru
    def tambah_buku(self):
        try:
            id_buku = self.input_id.get().strip()
            judul = self.input_judul.get().strip()
            penulis = self.input_penulis.get().strip()
            kategori = self.input_kategori.get().strip()
            stok = self.input_stok.get().strip()

            if not all([
                id_buku, judul, penulis, kategori, stok
            ]):
                raise ValueError("Semua kolom wajib diisi.")

            if any(
                buku.id_buku == id_buku
                for buku in self.daftar_buku
            ):
                raise ValueError("ID buku sudah digunakan.")

            stok = int(stok)

            if stok < 0:
                raise ValueError("Stok tidak boleh negatif.")

            buku_baru = Buku(
                id_buku, judul, penulis, kategori, stok
            )

            self.daftar_buku.append(buku_baru)
            self.simpan_data()
            self.tampilkan_data()
            self.kosongkan_input()

            messagebox.showinfo(
                "Berhasil", "Buku berhasil ditambahkan."
            )

        except ValueError as error:
            messagebox.showwarning(
                "Peringatan", str(error)
            )

    # Mengosongkan form
    def kosongkan_input(self):
        for inputan in [
            self.input_id,
            self.input_judul,
            self.input_penulis,
            self.input_kategori,
            self.input_stok
        ]:
            inputan.delete(0, tk.END)

    # Menampilkan data ke tabel
    def tampilkan_data(self, data=None):
        if data is None:
            data = self.daftar_buku

        for item in self.tabel.get_children():
            self.tabel.delete(item)

        for buku in data:
            self.tabel.insert(
                "",
                "end",
                values=(
                    buku.id_buku,
                    buku.judul,
                    buku.penulis,
                    buku.kategori,
                    buku.stok
                )
            )

        self.label_total.config(
            text=f"Total buku ditampilkan: {len(data)}"
        )

    # Mencari buku
    def cari_buku(self):
        kata_kunci = self.input_cari.get().strip().lower()

        hasil = [
            buku for buku in self.daftar_buku
            if kata_kunci in " ".join([
                buku.id_buku,
                buku.judul,
                buku.penulis,
                buku.kategori
            ]).lower()
        ]

        self.tampilkan_data(hasil)

    # Mengurutkan data berdasarkan kolom
    def urutkan_data(self, kolom):
        self.arah_sort[kolom] = not self.arah_sort.get(
            kolom, False
        )

        if kolom == "stok":
            self.daftar_buku.sort(
                key=lambda buku: buku.stok,
                reverse=self.arah_sort[kolom]
            )
        else:
            self.daftar_buku.sort(
                key=lambda buku: getattr(buku, {
                    "id": "id_buku",
                    "judul": "judul",
                    "penulis": "penulis",
                    "kategori": "kategori"
                }[kolom]).lower(),
                reverse=self.arah_sort[kolom]
            )

        self.tampilkan_data()

# Menjalankan aplikasi
if __name__ == "__main__":
    root = tk.Tk()
    aplikasi = RuangBukuApp(root)
    root.mainloop()