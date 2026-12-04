<<<<<<< HEAD
"""Titik masuk aplikasi desktop PinjamGuna."""

import tkinter as tk
from tkinter import messagebox

from services import LayananPinjamGuna
from storage import PenyimpananData
from ui import PinjamGunaApp


def main():
    """Membuat layanan dan menjalankan antarmuka Tkinter."""
    try:
        penyimpanan = PenyimpananData()
        layanan = LayananPinjamGuna(penyimpanan)
        layanan.siapkan_data_awal()

        root = tk.Tk()
        PinjamGunaApp(root, layanan)
        root.mainloop()
    except (OSError, ValueError) as error:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("PinjamGuna - Kesalahan", str(error))
        root.destroy()


if __name__ == "__main__":
    main()
=======

import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os

# Lokasi penyimpanan data barang
DATA_FOLDER = "data"
FILE_BARANG = os.path.join(DATA_FOLDER, "barang.csv")

class PinjamGunaApp:
    """Class utama untuk mengatur tampilan aplikasi PinjamGuna."""

    def __init__(self, root):
        self.root = root
        self.root.title("PinjamGuna - Sistem Peminjaman Fasilitas")
        self.root.geometry("850x550")
        self.root.configure(bg="#f4f7f5")

        # Membuat folder dan file data jika belum tersedia
        self.persiapkan_file()

        self.buat_tampilan()
        self.tampilkan_data()

    def persiapkan_file(self):
        """Membuat folder data dan file CSV jika belum tersedia."""
        os.makedirs(DATA_FOLDER, exist_ok=True)

        if not os.path.exists(FILE_BARANG):
            with open(FILE_BARANG, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Nama Barang", "Kategori", "Stok"])

    def buat_tampilan(self):
        """Membuat komponen antarmuka aplikasi."""

        # Judul aplikasi
        judul = tk.Label(
            self.root,
            text="PINJAMGUNA",
            font=("Arial", 22, "bold"),
            bg="#f4f7f5",
            fg="#24734d"
        )
        judul.pack(pady=(20, 5))

        subjudul = tk.Label(
            self.root,
            text="Sistem Informasi Peminjaman Barang dan Ruangan",
            font=("Arial", 10),
            bg="#f4f7f5",
            fg="#555555"
        )
        subjudul.pack(pady=(0, 20))

        # Form input barang
        frame_form = tk.LabelFrame(
            self.root,
            text="Tambah Data Barang",
            font=("Arial", 11, "bold"),
            bg="#ffffff",
            padx=15,
            pady=15
        )
        frame_form.pack(fill="x", padx=25, pady=5)

        tk.Label(frame_form, text="ID Barang", bg="white").grid(
            row=0, column=0, sticky="w", padx=5
        )
        tk.Label(frame_form, text="Nama Barang", bg="white").grid(
            row=0, column=1, sticky="w", padx=5
        )
        tk.Label(frame_form, text="Kategori", bg="white").grid(
            row=0, column=2, sticky="w", padx=5
        )
        tk.Label(frame_form, text="Stok", bg="white").grid(
            row=0, column=3, sticky="w", padx=5
        )

        self.input_id = tk.Entry(frame_form, width=15)
        self.input_nama = tk.Entry(frame_form, width=20)
        self.input_kategori = tk.Entry(frame_form, width=15)
        self.input_stok = tk.Entry(frame_form, width=10)

        self.input_id.grid(row=1, column=0, padx=5, pady=8)
        self.input_nama.grid(row=1, column=1, padx=5, pady=8)
        self.input_kategori.grid(row=1, column=2, padx=5, pady=8)
        self.input_stok.grid(row=1, column=3, padx=5, pady=8)

        tombol_tambah = tk.Button(
            frame_form,
            text="Tambah Barang",
            bg="#24734d",
            fg="white",
            command=self.tambah_barang,
            padx=10
        )
        tombol_tambah.grid(row=1, column=4, padx=10)

        # Tabel data barang
        frame_tabel = tk.LabelFrame(
            self.root,
            text="Daftar Barang",
            font=("Arial", 11, "bold"),
            bg="white",
            padx=15,
            pady=15
        )
        frame_tabel.pack(fill="both", expand=True, padx=25, pady=15)

        kolom = ("id", "nama", "kategori", "stok")

        self.tabel = ttk.Treeview(
            frame_tabel,
            columns=kolom,
            show="headings",
            height=12
        )

        self.tabel.heading("id", text="ID Barang")
        self.tabel.heading("nama", text="Nama Barang")
        self.tabel.heading("kategori", text="Kategori")
        self.tabel.heading("stok", text="Stok")

        self.tabel.column("id", width=100, anchor="center")
        self.tabel.column("nama", width=250)
        self.tabel.column("kategori", width=180)
        self.tabel.column("stok", width=100, anchor="center")

        self.tabel.pack(fill="both", expand=True)

    def tampilkan_data(self):
        """Membaca data CSV dan menampilkannya ke tabel."""

        for item in self.tabel.get_children():
            self.tabel.delete(item)

        try:
            with open(FILE_BARANG, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for data in reader:
                    self.tabel.insert(
                        "",
                        "end",
                        values=(
                            data["ID"],
                            data["Nama Barang"],
                            data["Kategori"],
                            data["Stok"]
                        )
                    )

        except FileNotFoundError:
            messagebox.showerror("Error", "File data barang tidak ditemukan.")

        except (ValueError, KeyError):
            messagebox.showerror("Error", "Format data barang tidak valid.")

    def tambah_barang(self):
        """Menyimpan barang baru ke file CSV."""

        id_barang = self.input_id.get().strip()
        nama = self.input_nama.get().strip()
        kategori = self.input_kategori.get().strip()
        stok = self.input_stok.get().strip()

        # Validasi input
        if not id_barang or not nama or not kategori or not stok:
            messagebox.showwarning("Peringatan", "Semua kolom wajib diisi!")
            return

        try:
            jumlah_stok = int(stok)

            if jumlah_stok <= 0:
                raise ValueError("Stok harus lebih dari 0.")

            # Memeriksa ID agar tidak duplikat
            with open(FILE_BARANG, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for data in reader:
                    if data["ID"] == id_barang:
                        messagebox.showwarning(
                            "Peringatan",
                            "ID barang sudah digunakan!"
                        )
                        return

            # Menambahkan data ke CSV
            with open(FILE_BARANG, "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([
                    id_barang,
                    nama,
                    kategori,
                    jumlah_stok
                ])

            messagebox.showinfo("Berhasil", "Data barang berhasil ditambahkan!")

            # Mengosongkan form
            self.input_id.delete(0, tk.END)
            self.input_nama.delete(0, tk.END)
            self.input_kategori.delete(0, tk.END)
            self.input_stok.delete(0, tk.END)

            # Memperbarui tabel
            self.tampilkan_data()

        except ValueError as error:
            messagebox.showerror("Input Tidak Valid", str(error))

# Menjalankan aplikasi
if __name__ == "__main__":
    root = tk.Tk()
    app = PinjamGunaApp(root)
    root.mainloop()
>>>>>>> dcc685994adb11c6ce25022d5861dcbefe0eb2ae
