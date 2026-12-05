"""Logika bisnis PinjamGuna: fasilitas, pencarian, sorting, dan jadwal."""

from datetime import date, datetime, timedelta

from models import Fasilitas, Peminjaman

TUJUAN_PEMINJAMAN = [
    "Kegiatan organisasi",
    "Rapat koordinasi",
    "Seminar atau pelatihan",
    "Praktikum atau pembelajaran",
    "Kegiatan kemahasiswaan",
    "Lainnya",
]

STATUS_AKTIF = ("Menunggu Persetujuan", "Disetujui")

# Mengatur proses fasilitas dan peminjaman yang dipakai oleh UI
class LayananPinjamGuna:
    
    # Menginisialisasi layanan ddengan menghubungkan objek penyimpanan data
    def __init__(self, penyimpanan):
        self.penyimpanan = penyimpanan

    # Mengambil seluruh data jurusan atau unit dari penyimpanan
    def ambil_jurusan(self):
        return self.penyimpanan.baca_jurusan()

    # Mengambil seluruh data fasilitas yang tersedia
    def ambil_fasilitas(self):
        return self.penyimpanan.baca_fasilitas()

    # Mengambil seluruh data transaksi peminjaman
    def ambil_peminjaman(self):
        return self.penyimpanan.baca_peminjaman()

    # Menghitung jumlah total dari beberapa nilai menggunakan *args
    def hitung_total(self, *angka):
        """Menghitung total nilai dengan *args."""
        return sum(angka)

    # Memeriksa dan menyiapkan data awal jurusan serta fasilitas PinjamGuna
    def siapkan_data_awal(self):
        """Menyiapkan data awal PinjamGuna."""

        data_jurusan = self.ambil_jurusan()

        nama_jurusan_lama = {
            "Sistem Informasi",
            "Ilmu Komputer",
            "Teknik Elektro"
        }

        nama_jurusan_sekarang = {
            item["nama_jurusan"].strip()
            for item in data_jurusan
        }

     # Migrasi data contoh lama atau inisialisasi pertama
        if not data_jurusan or nama_jurusan_sekarang == nama_jurusan_lama:

            daftar_unit = [
                "Jurusan Ilmu Komputer",
                "Dekan FMIPA",
                "BEM FMIPA",
                "DPM FMIPA",
                "Rois",
                "Himbio",
                "Himaki",
                "Himafi",
                "Himatik",
                "Himakom",
                "Anemon",
            ]

            data_baru = [
                {
                    "id_jurusan": f"J{i:03d}",
                    "nama_jurusan": nama
                }
                for i, nama in enumerate(daftar_unit, start=1)
            ]

            self.penyimpanan.simpan_jurusan(data_baru)

            # Kosongkan fasilitas dan riwayat contoh yang lama
            self.penyimpanan.simpan_fasilitas([])
            self.penyimpanan.simpan_peminjaman([])

            # Masukkan fasilitas baru
            self.tambahkan_data_contoh()

    # Menghasilkan ID baru berdasarkan nomor ID terbesar yang sudah tersedia
    def _id_baru(self, prefix, data, kolom):
        """Membuat ID berikutnya dengan memeriksa nomor ID terbesar."""
        nomor_terbesar = 0
        for item in data:
            nilai = str(item.get(kolom, ""))
            if nilai.startswith(prefix) and nilai[len(prefix):].isdigit():
                nomor_terbesar = max(nomor_terbesar, int(nilai[len(prefix):]))
        return f"{prefix}{nomor_terbesar + 1:03d}"

    # Menambahkan jurusan baru setelah memvalidasi nama dan mencegah duplikasi
    def tambah_jurusan(self, nama_jurusan):
        nama = str(nama_jurusan).strip()
        if not nama:
            raise ValueError("Nama jurusan wajib diisi.")
        data = self.ambil_jurusan()
        if any(item["nama_jurusan"].casefold() == nama.casefold() for item in data):
            raise ValueError("Jurusan sudah terdaftar.")
        hasil = {"id_jurusan": self._id_baru("J", data, "id_jurusan"), "nama_jurusan": nama}
        self.penyimpanan.tambah_jurusan(hasil)
        return hasil

    # Mengisi data awal unit, organisasi, dan fasilitas tanpa membuat data duplikat
    def tambahkan_data_contoh(self):
        """Menambahkan data unit dan fasilitas contoh tanpa menggandakan data."""

        # 1. Daftar unit dan organisasi
        daftar_unit = [
            "Jurusan Ilmu Komputer",
            "Dekan FMIPA",
            "BEM FMIPA",
            "DPM FMIPA",
            "Rois",
            "Himbio",
            "Himaki",
            "Himafi",
            "Himatik",
            "Himakom",
            "Anemon",
        ]

        # Tambahkan unit yang belum tersedia
        for nama in daftar_unit:
            data_sekarang = self.ambil_jurusan()

            sudah_ada = any(
                x["nama_jurusan"].strip().casefold() == nama.casefold()
                for x in data_sekarang
            )

            # Hindari membuat duplikat Ilmu Komputer
            if nama == "Jurusan Ilmu Komputer":
                sudah_ada = sudah_ada or any(
                    x["nama_jurusan"].strip().casefold() == "ilmu komputer"
                    for x in data_sekarang
                )

            if not sudah_ada:
                self.tambah_jurusan(nama)

        # Buat pemetaan nama unit ke ID jurusan
        data_jurusan = self.ambil_jurusan()
        lookup_jurusan = {}

        for item in data_jurusan:
            nama = item["nama_jurusan"].strip().casefold()
            lookup_jurusan[nama] = item["id_jurusan"]

        # Jika data lama menggunakan nama "Ilmu Komputer"
        # gunakan ID yang sama untuk "Jurusan Ilmu Komputer"
        if "jurusan ilmu komputer" not in lookup_jurusan:
            if "ilmu komputer" in lookup_jurusan:
                lookup_jurusan["jurusan ilmu komputer"] = (
                    lookup_jurusan["ilmu komputer"]
                )

        # 2. Daftar fasilitas
        # Format: unit, nama, jenis, kategori, stok, kapasitas
        daftar_fasilitas = [
            # Jurusan Ilmu Komputer
            ("Jurusan Ilmu Komputer", "Kamera", "Barang", "Elektronik", 2, 0),
            ("Jurusan Ilmu Komputer", "Proyektor", "Barang", "Elektronik", 2, 0),
            ("Jurusan Ilmu Komputer", "HDMI", "Barang", "Aksesori", 5, 0),
            ("Jurusan Ilmu Komputer", "Ruang RPL", "Ruangan", "Laboratorium", 0, 35),
            ("Jurusan Ilmu Komputer", "Ruang Laboratorium 1", "Ruangan", "Laboratorium", 0, 30),

            # Dekan FMIPA
            ("Dekan FMIPA", "Sound System", "Barang", "Elektronik", 1, 0),
            ("Dekan FMIPA", "Mikrofon", "Barang", "Elektronik", 3, 0),
            ("Dekan FMIPA", "GIK L1C", "Ruangan", "Ruang Kegiatan", 0, 40),

            # BEM FMIPA
            ("BEM FMIPA", "Meja", "Barang", "Perlengkapan", 15, 0),
            ("BEM FMIPA", "Kursi", "Barang", "Perlengkapan", 50, 0),
            ("BEM FMIPA", "TV", "Barang", "Elektronik", 2, 0),
            ("BEM FMIPA", "Ormawa L2 A", "Ruangan", "Ruang Organisasi", 0, 35),

            # DPM FMIPA
            ("DPM FMIPA", "Meja", "Barang", "Perlengkapan", 10, 0),
            ("DPM FMIPA", "Kursi", "Barang", "Perlengkapan", 30, 0),
            ("DPM FMIPA", "Papan Tulis", "Barang", "Perlengkapan", 2, 0),
            ("DPM FMIPA", "Ormawa L2 B", "Ruangan", "Ruang Organisasi", 0, 30),

            # Rois
            ("Rois", "Sound System", "Barang", "Elektronik", 1, 0),
            ("Rois", "Mikrofon", "Barang", "Elektronik", 2, 0),
            ("Rois", "Ruang Seminar 1", "Ruangan", "Ruang Seminar", 0, 80),

            # Himbio
            ("Himbio", "Proyektor", "Barang", "Elektronik", 1, 0),
            ("Himbio", "Layar Proyektor", "Barang", "Perlengkapan", 1, 0),
            ("Himbio", "Ruang Laboratorium 2", "Ruangan", "Laboratorium", 0, 30),

            # Himaki
            ("Himaki", "Kamera", "Barang", "Elektronik", 1, 0),
            ("Himaki", "Galon", "Barang", "Perlengkapan", 3, 0),
            ("Himaki", "Ruang Seminar 2", "Ruangan", "Ruang Seminar", 0, 70),

            # Himafi
            ("Himafi", "Tangga", "Barang", "Perlengkapan", 2, 0),
            ("Himafi", "Pompa Galon", "Barang", "Perlengkapan", 1, 0),
            ("Himafi", "GIK L2", "Ruangan", "Ruang Kegiatan", 0, 40),

            # Himatik
            ("Himatik", "HDMI", "Barang", "Aksesori", 3, 0),
            ("Himatik", "TV", "Barang", "Elektronik", 1, 0),
            ("Himatik", "MIPAT A", "Ruangan", "Ruang Kegiatan", 0, 50),

            # Himakom
            ("Himakom", "Proyektor", "Barang", "Elektronik", 2, 0),
            ("Himakom", "Mikrofon", "Barang", "Elektronik", 2, 0),
            ("Himakom", "MIPAT B", "Ruangan", "Ruang Kegiatan", 0, 50),

            # Anemon
            ("Anemon", "Kursi", "Barang", "Perlengkapan", 25, 0),
            ("Anemon", "Meja", "Barang", "Perlengkapan", 8, 0),
            ("Anemon", "Galon", "Barang", "Perlengkapan", 2, 0),
        ]

        # Tambahkan fasilitas yang belum tersedia
        for unit, nama, jenis, kategori, stok, kapasitas in daftar_fasilitas:

            id_jurusan = lookup_jurusan.get(unit.casefold())

            if not id_jurusan:
                raise ValueError(
                    f"Unit/organisasi {unit} tidak ditemukan."
                )

            fasilitas_sekarang = self.ambil_fasilitas()

            sudah_ada = any(
                x["nama"].strip().casefold() == nama.casefold()
                and x["id_jurusan"] == id_jurusan
                and x["jenis"] == jenis
                for x in fasilitas_sekarang
            )

            if not sudah_ada:
                self.tambah_fasilitas(
                    nama=nama,
                    id_jurusan=id_jurusan,
                    jenis=jenis,
                    kategori=kategori,
                    stok=stok,
                    kapasitas=kapasitas,
                )

    # Menambahkan fasilitas dengan parameter fleksibel **kwargs
    def tambah_fasilitas(self, **kwargs):
        
        nama = str(kwargs.get("nama", "")).strip()
        id_jurusan = str(kwargs.get("id_jurusan", "")).strip()
        jenis = str(kwargs.get("jenis", "")).strip()
        kategori = str(kwargs.get("kategori", "")).strip()

        if not all((nama, id_jurusan, jenis, kategori)):
            raise ValueError("Nama, jurusan, jenis, dan kategori wajib diisi.")
        if jenis not in ("Barang", "Ruangan"):
            raise ValueError("Jenis fasilitas harus Barang atau Ruangan.")
        if not any(item["id_jurusan"] == id_jurusan for item in self.ambil_jurusan()):
            raise ValueError("Jurusan tidak ditemukan.")

        daftar = self.ambil_fasilitas()
        if any(item["id_jurusan"] == id_jurusan and item["nama"].casefold() == nama.casefold() for item in daftar):
            raise ValueError("Nama fasilitas sudah digunakan pada jurusan tersebut.")

        if jenis == "Barang":
            try:
                stok = int(kwargs.get("stok", 0))
            except (TypeError, ValueError) as error:
                raise ValueError("Stok harus berupa angka bulat.") from error
            if stok <= 0:
                raise ValueError("Stok barang harus lebih dari 0.")
            kapasitas = 0
        else:
            stok = 0
            try:
                kapasitas = int(kwargs.get("kapasitas", 0))
            except (TypeError, ValueError) as error:
                raise ValueError("Kapasitas harus berupa angka bulat.") from error
            if kapasitas <= 0:
                raise ValueError("Kapasitas ruangan harus lebih dari 0.")

        obj = Fasilitas(
            self._id_baru("F", daftar, "id_fasilitas"), nama,
            id_jurusan, jenis, kategori, stok, kapasitas
        )
        self.penyimpanan.tambah_fasilitas(obj.to_dict())
        return obj.to_dict()

    # Mengubah informasi fasilitas setelah memeriksa keberadaan dan jadwal peminjaman aktif
    def ubah_fasilitas(self, id_fasilitas, **kwargs):
        daftar = self.ambil_fasilitas()
        aktif = [b for b in self.ambil_peminjaman() if b["id_fasilitas"] == id_fasilitas and b["status"] in STATUS_AKTIF]
        if aktif:
            raise ValueError("Fasilitas tidak dapat diubah selama masih memiliki jadwal peminjaman aktif.")

        target = next((item for item in daftar if item["id_fasilitas"] == id_fasilitas), None)
        if target is None:
            raise ValueError("Fasilitas tidak ditemukan.")

        nama = str(kwargs.get("nama", "")).strip()
        id_jurusan = str(kwargs.get("id_jurusan", "")).strip()
        jenis = str(kwargs.get("jenis", "")).strip()
        kategori = str(kwargs.get("kategori", "")).strip()
        if not all((nama, id_jurusan, jenis, kategori)):
            raise ValueError("Semua informasi fasilitas wajib diisi.")
        if jenis not in ("Barang", "Ruangan"):
            raise ValueError("Jenis fasilitas tidak valid.")
        if not any(item["id_jurusan"] == id_jurusan for item in self.ambil_jurusan()):
            raise ValueError("Jurusan tidak ditemukan.")
        if any(item["id_fasilitas"] != id_fasilitas and item["id_jurusan"] == id_jurusan and item["nama"].casefold() == nama.casefold() for item in daftar):
            raise ValueError("Nama fasilitas sudah digunakan pada jurusan tersebut.")

        if jenis == "Barang":
            try:
                stok = int(kwargs.get("stok", 0))
            except (TypeError, ValueError) as error:
                raise ValueError("Stok harus berupa angka bulat.") from error
            if stok <= 0:
                raise ValueError("Stok barang harus lebih dari 0.")
            kapasitas = 0
        else:
            stok = 0
            try:
                kapasitas = int(kwargs.get("kapasitas", 0))
            except (TypeError, ValueError) as error:
                raise ValueError("Kapasitas harus berupa angka bulat.") from error
            if kapasitas <= 0:
                raise ValueError("Kapasitas ruangan harus lebih dari 0.")

        target.update({"nama": nama, "id_jurusan": id_jurusan, "jenis": jenis,
                       "kategori": kategori, "stok": str(stok), "kapasitas": str(kapasitas)})
        self.penyimpanan.simpan_fasilitas(daftar)

    # Menghapus fasilitas jika tidak memiliki peminjaman aktif atau menunggu persetujuan
    def hapus_fasilitas(self, id_fasilitas):
        for booking in self.ambil_peminjaman():
            if booking["id_fasilitas"] == id_fasilitas and booking["status"] in STATUS_AKTIF:
                raise ValueError("Fasilitas masih memiliki peminjaman yang aktif atau menunggu persetujuan.")
        daftar = self.ambil_fasilitas()
        hasil = [item for item in daftar if item["id_fasilitas"] != id_fasilitas]
        if len(hasil) == len(daftar):
            raise ValueError("Fasilitas tidak ditemukan.")
        self.penyimpanan.simpan_fasilitas(hasil)

    # Menampilkan fasilitas berdasarkan ID jurusan dan jenis fasilitas yang dipilih
    def fasilitas_anggota(self, id_jurusan, jenis):
        return [item for item in self.ambil_fasilitas()
                if item["id_jurusan"] == id_jurusan and item["jenis"] == jenis]

    # Mencari data menggunakan Linear Search berdasarkan kata kunci pada kolom tertentu
    def cari_data(self, data, kata_kunci, *kolom):
        """Linear Search untuk mencari kata kunci pada kolom yang dipilih."""
        kata_kunci = str(kata_kunci).strip().casefold()
        if not kata_kunci:
            return data[:]
        hasil = []
        for item in data:
            if any(kata_kunci in str(item.get(kolom_data, "")).casefold() for kolom_data in kolom):
                hasil.append(item)
        return hasil

    # Mengurutkan data menggunakan Merge Sort berdasarkan kolom dengan bantuan lambda
    def urutkan_data(self, data, kolom, descending=False):
        """Merge Sort dengan lambda sebagai fungsi penentu nilai pembanding."""
        if kolom in ("stok", "kapasitas", "jumlah"):
            key_data = lambda item: int(item.get(kolom, 0))
        else:
            key_data = lambda item: str(item.get(kolom, "")).casefold()

        # Membagi data menjadi bagian kecil, mengurutkan, lalu menggabungkannya kembali
        def merge_sort(daftar):
            if len(daftar) <= 1:
                return daftar
            tengah = len(daftar) // 2
            kiri = merge_sort(daftar[:tengah])
            kanan = merge_sort(daftar[tengah:])
            hasil = []
            i = j = 0
            while i < len(kiri) and j < len(kanan):
                if key_data(kiri[i]) <= key_data(kanan[j]):
                    hasil.append(kiri[i])
                    i += 1
                else:
                    hasil.append(kanan[j])
                    j += 1
            hasil.extend(kiri[i:])
            hasil.extend(kanan[j:])
            return hasil

        hasil = merge_sort(data[:])
        if descending:
            hasil.reverse()
        return hasil

    # Mengubah format waktu HH:MM menjadi satuan menit untuk perhitungan jadwal
    @staticmethod
    def _menit(jam):
        nilai = datetime.strptime(jam, "%H:%M")
        return nilai.hour * 60 + nilai.minute

    # Menghitung stok yang belum dipesan pada seluruh rentang waktu pilihan
    def stok_tersedia(self, fasilitas, tanggal, jam_mulai, jam_selesai):
        if fasilitas["jenis"] == "Ruangan":
            bertabrakan = any(
                item["id_fasilitas"] == fasilitas["id_fasilitas"]
                and item["tanggal"] == tanggal
                and item["status"] in STATUS_AKTIF
                and jam_mulai < item["jam_selesai"]
                and jam_selesai > item["jam_mulai"]
                for item in self.ambil_peminjaman()
            )
            return 0 if bertabrakan else 1

        stok = int(fasilitas["stok"])
        awal = self._menit(jam_mulai)
        akhir = self._menit(jam_selesai)
        bookings = [
            item for item in self.ambil_peminjaman()
            if item["id_fasilitas"] == fasilitas["id_fasilitas"]
            and item["tanggal"] == tanggal
            and item["status"] in STATUS_AKTIF
            and jam_mulai < item["jam_selesai"]
            and jam_selesai > item["jam_mulai"]
        ]
        batas = {awal, akhir}
        for item in bookings:
            batas.add(max(awal, self._menit(item["jam_mulai"])))
            batas.add(min(akhir, self._menit(item["jam_selesai"])))
        titik = sorted(batas)
        maksimum = 0
        for kiri, kanan in zip(titik, titik[1:]):
            if kiri == kanan:
                continue
            tengah = (kiri + kanan) / 2
            terpakai = sum(
                int(item["jumlah"])
                for item in bookings
                if self._menit(item["jam_mulai"]) <= tengah < self._menit(item["jam_selesai"])
            )
            maksimum = max(maksimum, terpakai)
        return max(0, stok - maksimum)

    # Membuat pengajuan peminjaman setelah memvalidasi pengguna, fasilitas, tanggal, waktu, dan jumlah
    def buat_peminjaman(self, pengguna, **kwargs):
        nama = str(pengguna.get("nama", "")).strip()
        id_jurusan = str(pengguna.get("id_jurusan", "")).strip()
        nama_jurusan = str(pengguna.get("nama_jurusan", "")).strip()
        nama_fasilitas = str(kwargs.get("nama_fasilitas", "")).strip()
        jenis = str(kwargs.get("jenis", "")).strip()
        tanggal = str(kwargs.get("tanggal", "")).strip()
        jam_mulai = str(kwargs.get("jam_mulai", "")).strip()
        jam_selesai = str(kwargs.get("jam_selesai", "")).strip()
        tujuan = str(kwargs.get("tujuan", "")).strip()

        if not all((nama, id_jurusan, nama_fasilitas, jenis, tanggal, jam_mulai, jam_selesai, tujuan)):
            raise ValueError("Semua data peminjaman wajib diisi.")
        if tujuan not in TUJUAN_PEMINJAMAN:
            raise ValueError("Pilih tujuan peminjaman dari daftar.")
        if jenis not in ("Barang", "Ruangan"):
            raise ValueError("Jenis fasilitas tidak valid.")

        try:
            tanggal_obj = date.fromisoformat(tanggal)
            self._menit(jam_mulai)
            self._menit(jam_selesai)
        except ValueError as error:
            raise ValueError("Format tanggal atau jam tidak valid.") from error
        if tanggal_obj < date.today():
            raise ValueError("Tanggal peminjaman tidak boleh di masa lalu.")
        if self._menit(jam_selesai) <= self._menit(jam_mulai):
            raise ValueError("Jam selesai harus setelah jam mulai.")
        if tanggal_obj == date.today() and self._menit(jam_mulai) <= self._menit(datetime.now().strftime("%H:%M")):
            raise ValueError("Jam mulai harus lebih besar dari waktu sekarang.")

        fasilitas = next((item for item in self.ambil_fasilitas()
                          if item["id_jurusan"] == id_jurusan
                          and item["jenis"] == jenis
                          and item["nama"].casefold() == nama_fasilitas.casefold()), None)
        if fasilitas is None:
            raise ValueError("Fasilitas tidak tersedia pada jurusan yang dipilih.")

        try:
            jumlah = int(kwargs.get("jumlah", 0))
        except (TypeError, ValueError) as error:
            raise ValueError("Jumlah harus berupa angka bulat.") from error
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")

        if jenis == "Ruangan" and jumlah > int(fasilitas["kapasitas"]):
            raise ValueError(f"Jumlah peserta melebihi kapasitas {fasilitas['kapasitas']} orang.")

        tersedia = self.stok_tersedia(fasilitas, tanggal, jam_mulai, jam_selesai)
        if jenis == "Ruangan" and tersedia < 1:
            raise ValueError("Ruangan sudah dipesan pada waktu tersebut. Pilih jadwal lain.")
        if jenis == "Barang" and jumlah > tersedia:
            raise ValueError(f"Stok tidak mencukupi pada jadwal tersebut. Tersedia {tersedia} unit.")

        daftar = self.ambil_peminjaman()
        obj = Peminjaman(
            self._id_baru("P", daftar, "id_peminjaman"),
            nama, id_jurusan, nama_jurusan,
            fasilitas["id_fasilitas"], fasilitas["nama"],
            jenis, tujuan, jumlah, tanggal, jam_mulai, jam_selesai
        )
        self.penyimpanan.tambah_peminjaman(obj.to_dict())
        return obj.to_dict()

    # Memperbarui status pengajuan peminjaman menjadi Disetujui atau Ditolak
    def ubah_status_peminjaman(self, id_peminjaman, status_baru):
        if status_baru not in ("Disetujui", "Ditolak"):
            raise ValueError("Status hanya dapat diubah menjadi Disetujui atau Ditolak.")
        daftar = self.ambil_peminjaman()
        transaksi = next((item for item in daftar if item["id_peminjaman"] == id_peminjaman), None)
        if transaksi is None:
            raise ValueError("Pengajuan tidak ditemukan.")
        if transaksi["status"] != "Menunggu Persetujuan":
            raise ValueError("Pengajuan sudah diproses sebelumnya.")
        transaksi["status"] = status_baru
        self.penyimpanan.simpan_peminjaman(daftar)

    # Menghitung dan mengembalikan ringkasan jumlah fasilitas, stok, serta transaksi peminjaman
    def ringkasan(self):
        fasilitas = self.ambil_fasilitas()
        booking = self.ambil_peminjaman()
        return {
            "total_fasilitas": len(fasilitas),
            "total_barang": sum(item["jenis"] == "Barang" for item in fasilitas),
            "total_ruangan": sum(item["jenis"] == "Ruangan" for item in fasilitas),
            "total_stok": self.hitung_total(*(int(item["stok"]) for item in fasilitas if item["jenis"] == "Barang")),
            "menunggu": sum(item["status"] == "Menunggu Persetujuan" for item in booking),
            "disetujui": sum(item["status"] == "Disetujui" for item in booking),
            "total_peminjaman": len(booking),
        }
