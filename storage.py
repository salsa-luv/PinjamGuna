"""File handling CSV untuk menyimpan data PinjamGuna secara permanen."""

import csv
from pathlib import Path


class PenyimpananData:
    """Membaca dan menulis file jurusan, fasilitas, dan peminjaman."""

    HEADER_JURUSAN = ["id_jurusan", "nama_jurusan"]
    HEADER_FASILITAS = [
        "id_fasilitas", "nama", "id_jurusan", "jenis",
        "kategori", "stok", "kapasitas"
    ]
    HEADER_PEMINJAMAN = [
        "id_peminjaman", "nama_peminjam", "id_jurusan", "nama_jurusan",
        "id_fasilitas", "nama_fasilitas", "jenis", "tujuan", "jumlah",
        "tanggal", "jam_mulai", "jam_selesai", "status"
    ]

    def __init__(self, folder_data=None):
        """Menentukan lokasi folder data dan menyiapkan header CSV."""
        if folder_data is None:
            folder_data = Path(__file__).resolve().parent / "data"
        self.folder = Path(folder_data)
        self.folder.mkdir(parents=True, exist_ok=True)

        self.file_jurusan = self.folder / "jurusan.csv"
        self.file_fasilitas = self.folder / "fasilitas.csv"
        self.file_peminjaman = self.folder / "peminjaman.csv"

        self._siapkan_file(self.file_jurusan, self.HEADER_JURUSAN)
        self._siapkan_file(self.file_fasilitas, self.HEADER_FASILITAS)
        self._siapkan_file(self.file_peminjaman, self.HEADER_PEMINJAMAN)

    def _siapkan_file(self, path, header):
        """Membuat file CSV dan header jika file belum tersedia atau kosong."""
        if not path.exists() or path.stat().st_size == 0:
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(header)

    def _baca(self, path, header):
        """Membaca CSV serta memeriksa kesesuaian nama kolom."""
        try:
            with open(path, "r", newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                kolom = reader.fieldnames or []
                hilang = [nama for nama in header if nama not in kolom]
                if hilang:
                    raise ValueError(
                        f"Format {path.name} tidak sesuai. Kolom hilang: {', '.join(hilang)}"
                    )
                return list(reader)
        except FileNotFoundError:
            self._siapkan_file(path, header)
            return []

    def _simpan(self, path, header, data):
        """Menulis ulang seluruh isi CSV menggunakan context manager."""
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=header)
            writer.writeheader()
            for baris in data:
                writer.writerow({kolom: baris.get(kolom, "") for kolom in header})

    def _tambah(self, path, header, data):
        """Menambahkan satu baris ke CSV menggunakan mode append."""
        with open(path, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=header)
            writer.writerow({kolom: data.get(kolom, "") for kolom in header})

    # Jurusan
    def baca_jurusan(self):
        return self._baca(self.file_jurusan, self.HEADER_JURUSAN)

    def simpan_jurusan(self, data):
        self._simpan(self.file_jurusan, self.HEADER_JURUSAN, data)

    def tambah_jurusan(self, data):
        self._tambah(self.file_jurusan, self.HEADER_JURUSAN, data)

    # Fasilitas
    def baca_fasilitas(self):
        return self._baca(self.file_fasilitas, self.HEADER_FASILITAS)

    def simpan_fasilitas(self, data):
        self._simpan(self.file_fasilitas, self.HEADER_FASILITAS, data)

    def tambah_fasilitas(self, data):
        self._tambah(self.file_fasilitas, self.HEADER_FASILITAS, data)

    # Peminjaman
    def baca_peminjaman(self):
        return self._baca(self.file_peminjaman, self.HEADER_PEMINJAMAN)

    def simpan_peminjaman(self, data):
        self._simpan(self.file_peminjaman, self.HEADER_PEMINJAMAN, data)

    def tambah_peminjaman(self, data):
        self._tambah(self.file_peminjaman, self.HEADER_PEMINJAMAN, data)
