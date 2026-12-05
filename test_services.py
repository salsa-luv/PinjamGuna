
"""Unit test untuk fungsi pengolahan data PinjamGuna."""

import tempfile
import unittest
from datetime import date, timedelta

from services import LayananPinjamGuna
from storage import PenyimpananData

class TestPinjamGuna(unittest.TestCase):
    """Menguji searching, sorting, fasilitas, dan bentrok jadwal."""

    # Menyiapkan penyimpanan sementara, layanan, data awal, dan data pengguna untuk pengujian.
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.storage = PenyimpananData(self.temp.name)
        self.service = LayananPinjamGuna(self.storage)

        # Mengisi data awal versi terbaru
        self.service.siapkan_data_awal()

        self.nama_jurusan = "Jurusan Ilmu Komputer"
        self.tanggal = (date.today() + timedelta(days=2)).isoformat()

        self.user = {
            "nama": "Salsa",
            "id_jurusan": "J001",
            "nama_jurusan": self.nama_jurusan,
        }

    # Menghapus penyimpanan sementara setelah seluruh pengujian selesai.
    def tearDown(self):
        self.temp.cleanup()

    # Menguji fungsi Linear Search untuk mencari fasilitas berdasarkan nama atau kategori.
    def test_linear_search(self):
        hasil = self.service.cari_data(
            self.service.ambil_fasilitas(),
            "tangga",
            "nama",
            "kategori"
        )

        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0]["nama"], "Tangga")

    # Menguji fungsi Merge Sort untuk memastikan data fasilitas terurut berdasarkan nama.
    def test_merge_sort(self):
        data = self.service.ambil_fasilitas()
        hasil = self.service.urutkan_data(data, "nama")

        nama = [item["nama"] for item in hasil]

        self.assertEqual(
            nama,
            sorted(nama, key=str.casefold)
        )

    # Menguji proses penambahan fasilitas baru dan memastikan data tersimpan dengan benar.
    def test_tambah_fasilitas(self):
        hasil = self.service.tambah_fasilitas(
            nama="Laptop",
            id_jurusan="J001",
            jenis="Barang",
            kategori="Elektronik",
            stok="3",
            kapasitas="0",
        )

        self.assertEqual(hasil["nama"], "Laptop")
        self.assertEqual(hasil["stok"], 3)

    # Menguji apakah peminjaman barang mengurangi jumlah ketersediaan stok.
    def test_peminjaman_mengurangi_ketersediaan_barang(self):
        fasilitas = next(
            item for item in self.service.ambil_fasilitas()
            if item["nama"] == "Proyektor"
            and item["id_jurusan"] == "J001"
        )

        tersedia_awal = self.service.stok_tersedia(
            fasilitas,
            self.tanggal,
            "09:00",
            "10:00"
        )

        self.service.buat_peminjaman(
            self.user,
            nama_fasilitas="Proyektor",
            jenis="Barang",
            tanggal=self.tanggal,
            jam_mulai="09:00",
            jam_selesai="10:00",
            tujuan="Rapat koordinasi",
            jumlah="2",
        )

        tersedia_akhir = self.service.stok_tersedia(
            fasilitas,
            self.tanggal,
            "09:00",
            "10:00"
        )

        self.assertEqual(tersedia_awal - tersedia_akhir, 2)

    # Menguji agar ruangan tidak dapat dipesan pada jadwal yang bertabrakan.
    def test_ruangan_tidak_boleh_dipesan_bersamaan(self):
        self.service.buat_peminjaman(
            self.user,
            nama_fasilitas="Ruang RPL",
            jenis="Ruangan",
            tanggal=self.tanggal,
            jam_mulai="09:00",
            jam_selesai="11:00",
            tujuan="Rapat koordinasi",
            jumlah="20",
        )

        with self.assertRaises(ValueError):
            self.service.buat_peminjaman(
                self.user,
                nama_fasilitas="Ruang RPL",
                jenis="Ruangan",
                tanggal=self.tanggal,
                jam_mulai="10:00",
                jam_selesai="12:00",
                tujuan="Kegiatan organisasi",
                jumlah="15",
            )

# Menjalankan seluruh unit test ketika file dieksekusi secara langsung.
if __name__ == "__main__":
    unittest.main()