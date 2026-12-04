"""Model data untuk aplikasi PinjamGuna."""

from dataclasses import asdict, dataclass


@dataclass
class Fasilitas:
    """Merepresentasikan barang atau ruangan milik suatu jurusan."""

    id_fasilitas: str
    nama: str
    id_jurusan: str
    jenis: str
    kategori: str
    stok: int = 0
    kapasitas: int = 0

    def to_dict(self):
        """Mengubah objek fasilitas menjadi dictionary untuk CSV."""
        return asdict(self)


@dataclass
class Peminjaman:
    """Merepresentasikan satu pengajuan peminjaman fasilitas."""

    id_peminjaman: str
    nama_peminjam: str
    id_jurusan: str
    nama_jurusan: str
    id_fasilitas: str
    nama_fasilitas: str
    jenis: str
    tujuan: str
    jumlah: int
    tanggal: str
    jam_mulai: str
    jam_selesai: str
    status: str = "Menunggu Persetujuan"

    def to_dict(self):
        """Mengubah objek peminjaman menjadi dictionary untuk CSV."""
        return asdict(self)
