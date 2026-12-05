"""Antarmuka desktop PinjamGuna menggunakan Tkinter dan ttk."""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta

from services import TUJUAN_PEMINJAMAN


class PinjamGunaApp:
    """Menampilkan Dashboard Anggota dan Dashboard Admin."""

    NAVY = "#183B32"
    GREEN = "#267653"
    GREEN_DARK = "#1D6042"
    GREEN_LIGHT = "#EAF4ED"
    BG = "#F4F7F5"
    WHITE = "#FFFFFF"
    TEXT = "#24352D"
    MUTED = "#718078"
    BORDER = "#DFE8E1"
    RED = "#B64B45"
    AMBER = "#A66D16"

    # Menginisialisasi aplikasi, mengatur jendela utama, dan menampilkan dashboard.
    def __init__(self, root, layanan):
        self.root = root
        self.layanan = layanan
        self.root.title("PinjamGuna | Peminjaman Fasilitas Organisasi")
        self.root.geometry("1240x740")
        self.root.minsize(1040, 660)

# Membuka aplikasi dalam kondisi maksimal
        try:
              self.root.state("zoomed")
        except tk.TclError:
              pass

        self.root.configure(bg=self.BG)

        self.sort_state = {}
        self.facility_lookup = {}
        self.member_facility_lookup = {}
        self.selected_facility_id = None

        self._atur_style()
        self._buat_shell()
        self._buat_halaman_anggota()
        self._buat_halaman_admin()
        self.tampilkan_halaman("anggota")
        self._perbarui_semua()

    # ------------------------- STYLE & SHELL -------------------------

    # Mengatur tema, warna, dan tampilan komponen antarmuka aplikasi.
    def _atur_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=self.WHITE,
                        fieldbackground=self.WHITE, foreground=self.TEXT,
                        rowheight=30, borderwidth=0,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#EAF0EC",
                        foreground=self.NAVY,
                        font=("Segoe UI", 9, "bold"),
                        padding=(8, 8), relief="flat")
        style.map("Treeview", background=[("selected", "#D8EBDD")],
                  foreground=[("selected", self.NAVY)])
        style.configure("TEntry", padding=7)
        style.configure("TCombobox", padding=6)
        style.configure("TNotebook", background=self.BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(13, 8),
                        font=("Segoe UI", 9, "bold"))

    # Membuat kerangka utama aplikasi yang terdiri dari sidebar dan area konten.
    def _buat_shell(self):
        self.sidebar = tk.Frame(self.root, bg=self.NAVY, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="PinjamGuna", bg=self.NAVY,
                 fg=self.WHITE, font=("Segoe UI", 21, "bold")).pack(
                     anchor="w", padx=22, pady=(28, 2))
        tk.Label(self.sidebar, text="PEMINJAMAN FASILITAS ORGANISASI",
                 bg=self.NAVY, fg="#C5D8CE",
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", padx=23, pady=(0, 35))

        self.nav_anggota = tk.Button(
            self.sidebar, text="  Dashboard Anggota", anchor="w",
            command=lambda: self.tampilkan_halaman("anggota"),
            relief="flat", bd=0, padx=18, pady=13,
            bg=self.GREEN, fg=self.WHITE, activebackground=self.GREEN_DARK,
            activeforeground=self.WHITE, font=("Segoe UI", 10, "bold"))
        self.nav_anggota.pack(fill="x", padx=12, pady=4)

        self.nav_admin = tk.Button(
            self.sidebar, text="  Dashboard Admin", anchor="w",
            command=lambda: self.tampilkan_halaman("admin"),
            relief="flat", bd=0, padx=18, pady=13,
            bg=self.NAVY, fg="#D5E3DB", activebackground=self.GREEN_DARK,
            activeforeground=self.WHITE, font=("Segoe UI", 10, "bold"))
        self.nav_admin.pack(fill="x", padx=12, pady=4)

        tk.Frame(self.sidebar, bg="#426356", height=1).pack(
            fill="x", padx=18, pady=22)
        tk.Label(self.sidebar, text="Sistem peminjaman barang\ndan ruangan organisasi",
                 bg=self.NAVY, fg="#C5D8CE", justify="left",
                 font=("Segoe UI", 9)).pack(anchor="w", padx=22)

        self.content = tk.Frame(self.root, bg=self.BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.page_member = tk.Frame(self.content, bg=self.BG)
        self.page_admin = tk.Frame(self.content, bg=self.BG)

    # Menampilkan halaman Dashboard Anggota atau Dashboard Admin sesuai pilihan.
    def tampilkan_halaman(self, halaman):
        self.page_member.pack_forget()
        self.page_admin.pack_forget()
        if halaman == "anggota":
            self.page_member.pack(fill="both", expand=True)
            self.nav_anggota.configure(bg=self.GREEN, fg=self.WHITE)
            self.nav_admin.configure(bg=self.NAVY, fg="#D5E3DB")
        else:
            self.page_admin.pack(fill="both", expand=True)
            self.nav_admin.configure(bg=self.GREEN, fg=self.WHITE)
            self.nav_anggota.configure(bg=self.NAVY, fg="#D5E3DB")
        self._perbarui_semua()

    # Membuat judul halaman beserta deskripsi singkat.
    def _judul_halaman(self, parent, judul, deskripsi):
        area = tk.Frame(parent, bg=self.BG)
        area.pack(fill="x", padx=28, pady=(24, 15))
        tk.Label(area, text=judul, bg=self.BG, fg=self.NAVY,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(area, text=deskripsi, bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 0))

    # Membuat panel atau wadah dengan tampilan latar putih.
    def _panel(self, parent):
        frame = tk.Frame(parent, bg=self.WHITE,
                         highlightbackground=self.BORDER,
                         highlightthickness=1)
        return frame

    # Membuat tabel untuk menampilkan data beserta scrollbar vertikal dan horizontal.
    def _buat_tabel(self, parent, kolom, tinggi=8):
        wrap = tk.Frame(parent, bg=self.WHITE)
        wrap.pack(fill="both", expand=True, padx=12, pady=10)

        identifiers = [item[0] for item in kolom]

        tree = ttk.Treeview(
            wrap,
            columns=identifiers,
            show="headings",
            height=tinggi
        )

        for col, label, width in kolom:
            tree.heading(col, text=label)
            tree.column(
                col,
                width=width,
                minwidth=65,
                anchor="w"
            )

    # Scrollbar vertikal
        scroll_y = ttk.Scrollbar(
            wrap,
            orient="vertical",
            command=tree.yview
        )

    # Scrollbar horizontal
        scroll_x = ttk.Scrollbar(
            wrap,
            orient="horizontal",
            command=tree.xview
        )

        tree.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )

        tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)

        return tree

    # Mengisi tabel dengan data dan kolom yang telah ditentukan.
    def _isi_tabel(self, tree, data, kolom):
        tree.delete(*tree.get_children())
        for item in data:
            tree.insert("", "end", values=tuple(item.get(k, "") for k in kolom))

    # ------------------------- DASHBOARD ANGGOTA -------------------------

    # Membuat halaman Dashboard Anggota yang berisi form dan riwayat peminjaman.
    def _buat_halaman_anggota(self):
        self._judul_halaman(
            self.page_member, "Dashboard Anggota",
            "Ajukan peminjaman fasilitas dan pantau riwayat pengajuanmu."
        )

        # Wadah yang bisa diatur tinggi panelnya
        self.member_pane = tk.PanedWindow(
            self.page_member,
            orient=tk.VERTICAL,
            sashwidth=8,
            sashrelief="raised",
            bg=self.BG,
            bd=0,
            relief="flat"
        )
        self.member_pane.pack(
            fill="both", expand=True, padx=28, pady=(0, 22)
        )

        # ================= FORM PENGAJUAN =================

        form = self._panel(self.member_pane)

        tk.Label(
            form, text="Form Pengajuan Peminjaman",
            bg=self.WHITE, fg=self.NAVY,
            font=("Segoe UI", 12, "bold")
        ).grid(
            row=0, column=0, columnspan=4,
            sticky="w", padx=16, pady=(14, 8)
        )

        self.m_nama = tk.StringVar()
        self.m_jurusan = tk.StringVar()
        self.m_jenis = tk.StringVar(value="Barang")
        self.m_fasilitas = tk.StringVar()
        self.m_jumlah = tk.StringVar(value="1")
        self.m_tanggal = tk.StringVar(
            value=(date.today() + timedelta(days=1)).isoformat()
        )
        self.m_mulai = tk.StringVar(value="09:00")
        self.m_selesai = tk.StringVar(value="11:00")
        self.m_tujuan = tk.StringVar(value=TUJUAN_PEMINJAMAN[0])

        self._field(form, "Nama peminjam", self.m_nama, 1, 0)

        self.m_jurusan_box = self._combo_field(
            form, "Tujuan Peminjaman", self.m_jurusan,
            [], 1, 2, self._ubah_jurusan_anggota
        )

        self.m_jenis_box = self._combo_field(
            form, "Jenis fasilitas", self.m_jenis,
            ["Barang", "Ruangan"], 2, 0,
            self._ubah_jenis_anggota
        )

        self.m_fasilitas_box = self._combo_field(
            form, "Fasilitas", self.m_fasilitas,
            [], 2, 2, self._tampilkan_ketersediaan
        )

        self._field(form, "Jumlah / peserta", self.m_jumlah, 3, 0)
        self._field(form, "Tanggal (YYYY-MM-DD)", self.m_tanggal, 3, 2)
        self._field(form, "Jam mulai (HH:MM)", self.m_mulai, 4, 0)
        self._field(form, "Jam selesai (HH:MM)", self.m_selesai, 4, 2)

        self._combo_field(
            form, "Dipinjam Untuk", self.m_tujuan,
            TUJUAN_PEMINJAMAN, 5, 0, None, span=3
        )

        self.ketersediaan_label = tk.Label(
            form,
            text="Pilih tujuan peminjaman, jenis, dan fasilitas.",
            bg=self.WHITE, fg=self.MUTED,
            font=("Segoe UI", 8)
        )
        self.ketersediaan_label.grid(
            row=6, column=0, columnspan=4,
            sticky="w", padx=16, pady=(4, 0)
        )

        tk.Button(
            form, text="Ajukan Peminjaman",
            command=self._ajukan_peminjaman,
            bg=self.GREEN, fg=self.WHITE,
            activebackground=self.GREEN_DARK,
            relief="flat", padx=18, pady=9,
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=7, column=0, sticky="w",
            padx=16, pady=14
        )

    # ================= RIWAYAT PEMINJAMAN =================

        history = self._panel(self.member_pane)

        tk.Label(
            history, text="Riwayat Peminjaman",
            bg=self.WHITE, fg=self.NAVY,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=16, pady=(12, 0))

        cols = [
            ("nama_peminjam", "Nama", 120),
            ("nama_fasilitas", "Fasilitas", 145),
            ("tanggal", "Tanggal", 95),
            ("jam_mulai", "Mulai", 65),
            ("jam_selesai", "Selesai", 65),
            ("jumlah", "Jumlah", 65),
            ("status", "Status", 145)
        ]

    # PENTING: buat tabel sebelum panel dimasukkan
    # agar self.member_tree sudah tersedia.
        self.member_tree = self._buat_tabel(history, cols, 8)

    # Masukkan kedua panel setelah isinya selesai dibuat
        self.member_pane.add(form, minsize=380, stretch="never")
        self.member_pane.add(history, minsize=120, stretch="always")

    # Posisi awal pemisah panel
        self.root.after(
            300,
            lambda: self.member_pane.sash_place(0, 0, 430)
        )

    # Membuat komponen input teks untuk mengisi data pada form.
    def _field(self, parent, label, variable, row, col):
        box = tk.Frame(parent, bg=self.WHITE)
        box.grid(row=row, column=col, sticky="ew", padx=16, pady=3)
        parent.grid_columnconfigure(col, weight=1)
        tk.Label(box, text=label, bg=self.WHITE, fg=self.TEXT,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 3))
        ttk.Entry(box, textvariable=variable).pack(fill="x")

    # Membuat komponen pilihan atau Combobox pada form.
    def _combo_field(self, parent, label, variable, values, row, col,
                     callback=None, span=1):
        box = tk.Frame(parent, bg=self.WHITE)
        box.grid(row=row, column=col, columnspan=span,
                 sticky="ew", padx=16, pady=3)
        parent.grid_columnconfigure(col, weight=1)
        tk.Label(box, text=label, bg=self.WHITE, fg=self.TEXT,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 3))
        combo = ttk.Combobox(box, textvariable=variable,
                             values=values, state="readonly")
        combo.pack(fill="x")
        if callback:
            combo.bind("<<ComboboxSelected>>", lambda event: callback())
        return combo

    # Memperbarui pilihan fasilitas ketika jurusan anggota berubah.
    def _ubah_jurusan_anggota(self):
        self._perbarui_pilihan_fasilitas()

    # Memperbarui pilihan fasilitas ketika jenis fasilitas berubah.
    def _ubah_jenis_anggota(self):
        self._perbarui_pilihan_fasilitas()

    # Menampilkan daftar fasilitas berdasarkan jurusan dan jenis yang dipilih anggota.
    def _perbarui_pilihan_fasilitas(self):
        jurusan = self._nama_ke_id_jurusan(self.m_jurusan.get())
        data = self.layanan.fasilitas_anggota(jurusan, self.m_jenis.get()) if jurusan else []
        self.member_facility_lookup = {x["nama"]: x for x in data}
        values = list(self.member_facility_lookup)
        self.m_fasilitas_box.configure(values=values)
        self.m_fasilitas.set(values[0] if values else "")
        self._tampilkan_ketersediaan()

    # Menampilkan informasi ketersediaan fasilitas berdasarkan jadwal peminjaman.
    def _tampilkan_ketersediaan(self):
        fasilitas = self.member_facility_lookup.get(self.m_fasilitas.get())
        if not fasilitas:
            self.ketersediaan_label.configure(text="Tidak ada fasilitas pada pilihan tersebut.")
            return
        try:
            tersedia = self.layanan.stok_tersedia(
                fasilitas, self.m_tanggal.get(), self.m_mulai.get(), self.m_selesai.get())
            if fasilitas["jenis"] == "Barang":
                teks = f"Stok tersedia pada jadwal tersebut: {tersedia} unit"
            else:
                teks = "Ruangan tersedia" if tersedia else "Ruangan sudah terjadwal"
            self.ketersediaan_label.configure(text=teks)
        except ValueError:
            self.ketersediaan_label.configure(text="Isi tanggal dan jam dengan format yang benar.")

    # Memproses pengajuan peminjaman dari anggota dan menampilkan hasilnya.
    def _ajukan_peminjaman(self):
        try:
            jurusan_id = self._nama_ke_id_jurusan(self.m_jurusan.get())
            jurusan = next(x for x in self.layanan.ambil_jurusan()
                           if x["id_jurusan"] == jurusan_id)
            hasil = self.layanan.buat_peminjaman(
                {"nama": self.m_nama.get(), "id_jurusan": jurusan_id,
                 "nama_jurusan": jurusan["nama_jurusan"]},
                nama_fasilitas=self.m_fasilitas.get(),
                jenis=self.m_jenis.get(), jumlah=self.m_jumlah.get(),
                tanggal=self.m_tanggal.get(), jam_mulai=self.m_mulai.get(),
                jam_selesai=self.m_selesai.get(), tujuan=self.m_tujuan.get())
            messagebox.showinfo("Berhasil", f"Pengajuan {hasil['id_peminjaman']} berhasil dikirim.")
            self._perbarui_semua()
        except (ValueError, StopIteration) as error:
            messagebox.showerror("Pengajuan gagal", str(error))

    # ------------------------- DASHBOARD ADMIN -------------------------

    # Membuat halaman Dashboard Admin beserta tab ringkasan, fasilitas, dan pengajuan.
    def _buat_halaman_admin(self):
        self._judul_halaman(
            self.page_admin, "Dashboard Admin",
            "Kelola jurusan, fasilitas, dan persetujuan peminjaman.")
        self.notebook = ttk.Notebook(self.page_admin)
        self.notebook.pack(fill="both", expand=True, padx=28, pady=(0, 22))

        self.tab_ringkasan = tk.Frame(self.notebook, bg=self.BG)
        self.tab_fasilitas = tk.Frame(self.notebook, bg=self.BG)
        self.tab_pengajuan = tk.Frame(self.notebook, bg=self.BG)
        self.notebook.add(self.tab_ringkasan, text="Ringkasan")
        self.notebook.add(self.tab_fasilitas, text="Kelola Fasilitas")
        self.notebook.add(self.tab_pengajuan, text="Pengajuan")

        self._buat_tab_ringkasan()
        self._buat_tab_fasilitas()
        self._buat_tab_pengajuan()

    # Membuat tab ringkasan yang menampilkan statistik dan pengajuan terbaru.
    def _buat_tab_ringkasan(self):
        self.summary_frame = tk.Frame(self.tab_ringkasan, bg=self.BG)
        self.summary_frame.pack(fill="x", padx=8, pady=12)
        self.summary_labels = {}
        for key, label in [
            ("total_fasilitas", "Total Fasilitas"),
            ("total_barang", "Jenis Barang"),
            ("total_ruangan", "Jenis Ruangan"),
            ("total_stok", "Total Stok Barang"),
            ("menunggu", "Menunggu Persetujuan"),
            ("disetujui", "Disetujui"),
        ]:
            card = tk.Frame(self.summary_frame, bg=self.WHITE,
                            highlightbackground=self.BORDER, highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=5)
            tk.Label(card, text=label, bg=self.WHITE, fg=self.MUTED,
                     font=("Segoe UI", 8)).pack(anchor="w", padx=12, pady=(12, 2))
            value = tk.Label(card, text="0", bg=self.WHITE, fg=self.GREEN,
                             font=("Segoe UI", 20, "bold"))
            value.pack(anchor="w", padx=12, pady=(0, 12))
            self.summary_labels[key] = value

        panel = self._panel(self.tab_ringkasan)
        panel.pack(fill="both", expand=True, padx=8, pady=8)
        tk.Label(panel, text="Data Pengajuan Terbaru", bg=self.WHITE,
                 fg=self.NAVY, font=("Segoe UI", 11, "bold")).pack(
                     anchor="w", padx=14, pady=(12, 0))
        cols = [("id_peminjaman", "ID", 70),
                ("nama_peminjam", "Peminjam", 130),
                ("nama_fasilitas", "Fasilitas", 150),
                ("tanggal", "Tanggal", 100),
                ("status", "Status", 160)]
        self.summary_tree = self._buat_tabel(panel, cols, 9)

    # Membuat tab untuk menambah, mengubah, menghapus, mencari, dan mengurutkan fasilitas.
    def _buat_tab_fasilitas(self):
        form = self._panel(self.tab_fasilitas)
        form.pack(fill="x", padx=8, pady=10)
        tk.Label(form, text="Tambah / Ubah Fasilitas", bg=self.WHITE,
                 fg=self.NAVY, font=("Segoe UI", 11, "bold")).grid(
                     row=0, column=0, columnspan=4, sticky="w",
                     padx=14, pady=(12, 5))
        self.a_nama = tk.StringVar()
        self.a_jurusan = tk.StringVar()
        self.a_jenis = tk.StringVar(value="Barang")
        self.a_kategori = tk.StringVar()
        self.a_stok = tk.StringVar(value="1")
        self.a_kapasitas = tk.StringVar(value="0")
        self._field(form, "Nama fasilitas", self.a_nama, 1, 0)
        self.a_jurusan_box = self._combo_field(form, "Jurusan", self.a_jurusan,
                                                [], 1, 2, None)
        self._combo_field(form, "Jenis", self.a_jenis, ["Barang", "Ruangan"],
                          2, 0, self._ubah_jenis_admin)
        self._field(form, "Kategori", self.a_kategori, 2, 2)
        self._field(form, "Stok barang", self.a_stok, 3, 0)
        self._field(form, "Kapasitas ruangan", self.a_kapasitas, 3, 2)

        buttons = tk.Frame(form, bg=self.WHITE)
        buttons.grid(row=4, column=0, columnspan=4, sticky="w",
                     padx=14, pady=12)
        self._tombol(buttons, "Tambah", self._tambah_fasilitas)
        self._tombol(buttons, "Simpan Perubahan", self._ubah_fasilitas)
        self._tombol(buttons, "Hapus", self._hapus_fasilitas, warna=self.RED)
        self._tombol(buttons, "Bersihkan", self._bersihkan_form_admin, warna=self.MUTED)

        searchbar = tk.Frame(self.tab_fasilitas, bg=self.BG)
        searchbar.pack(fill="x", padx=8, pady=(0, 4))
        tk.Label(searchbar, text="Cari fasilitas:", bg=self.BG,
                 fg=self.TEXT).pack(side="left")
        self.a_cari = tk.StringVar()
        entry = ttk.Entry(searchbar, textvariable=self.a_cari, width=28)
        entry.pack(side="left", padx=8)
        entry.bind("<KeyRelease>", lambda event: self._muat_tabel_fasilitas())
        self.a_urut = tk.StringVar(value="Nama A-Z")
        combo = ttk.Combobox(searchbar, textvariable=self.a_urut,
                             values=["Nama A-Z", "Nama Z-A", "Stok terbesar",
                                     "Kapasitas terbesar"], state="readonly", width=20)
        combo.pack(side="left", padx=5)
        combo.bind("<<ComboboxSelected>>", lambda event: self._muat_tabel_fasilitas())

        panel = self._panel(self.tab_fasilitas)
        panel.pack(fill="both", expand=True, padx=8, pady=(4, 8))
        cols = [("id_fasilitas", "ID", 65), ("nama", "Nama Fasilitas", 170),
                ("nama_jurusan", "Jurusan", 140), ("jenis", "Jenis", 85),
                ("kategori", "Kategori", 120), ("stok", "Stok", 65),
                ("kapasitas", "Kapasitas", 85)]
        self.facility_tree = self._buat_tabel(panel, cols, 8)
        self.facility_tree.bind("<<TreeviewSelect>>", self._pilih_fasilitas)

    # Membuat tab untuk menampilkan daftar pengajuan peminjaman.
    def _buat_tab_pengajuan(self):
        panel = self._panel(self.tab_pengajuan)
        panel.pack(fill="both", expand=True, padx=8, pady=10)
        tk.Label(panel, text="Daftar Pengajuan Peminjaman", bg=self.WHITE,
                 fg=self.NAVY, font=("Segoe UI", 11, "bold")).pack(
                     anchor="w", padx=14, pady=(12, 0))
        cols = [("id_peminjaman", "ID", 65),
                ("nama_peminjam", "Peminjam", 120),
                ("nama_jurusan", "Jurusan", 130),
                ("nama_fasilitas", "Fasilitas", 140),
                ("tanggal", "Tanggal", 95),
                ("jam_mulai", "Mulai", 65),
                ("jam_selesai", "Selesai", 65),
                ("jumlah", "Jumlah", 60),
                ("status", "Status", 145)]
        self.booking_tree = self._buat_tabel(panel, cols, 12)
        buttons = tk.Frame(panel, bg=self.WHITE)
        buttons.pack(anchor="w", padx=14, pady=(0, 12))
        self._tombol(buttons, "Setujui", lambda: self._ubah_status("Disetujui"))
        self._tombol(buttons, "Tolak", lambda: self._ubah_status("Ditolak"),
                     warna=self.RED)

    # Membuat tombol dengan teks, perintah, dan warna yang dapat disesuaikan.
    def _tombol(self, parent, teks, perintah, warna=None):
        tk.Button(parent, text=teks, command=perintah,
                  bg=warna or self.GREEN, fg=self.WHITE,
                  activebackground=self.GREEN_DARK, activeforeground=self.WHITE,
                  relief="flat", padx=13, pady=7,
                  font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 7))

    # ------------------------- AKSI ADMIN -------------------------

    # Mengatur nilai stok atau kapasitas berdasarkan jenis fasilitas yang dipilih.
    def _ubah_jenis_admin(self):
        if self.a_jenis.get() == "Barang":
            self.a_stok.set("1")
            self.a_kapasitas.set("0")
        else:
            self.a_stok.set("0")
            self.a_kapasitas.set("1")

    # Memproses penambahan fasilitas baru melalui form admin.
    def _tambah_fasilitas(self):
        try:
            jurusan_id = self._nama_ke_id_jurusan(self.a_jurusan.get())
            self.layanan.tambah_fasilitas(
                nama=self.a_nama.get(), id_jurusan=jurusan_id,
                jenis=self.a_jenis.get(), kategori=self.a_kategori.get(),
                stok=self.a_stok.get(), kapasitas=self.a_kapasitas.get())
            messagebox.showinfo("Berhasil", "Fasilitas berhasil ditambahkan.")
            self._bersihkan_form_admin()
            self._perbarui_semua()
        except ValueError as error:
            messagebox.showerror("Gagal menambah fasilitas", str(error))

    # Memproses perubahan data fasilitas yang telah dipilih dari tabel.
    def _ubah_fasilitas(self):
        if not self.selected_facility_id:
            messagebox.showwarning("Pilih fasilitas", "Pilih fasilitas dari tabel terlebih dahulu.")
            return
        try:
            self.layanan.ubah_fasilitas(
                self.selected_facility_id, nama=self.a_nama.get(),
                id_jurusan=self._nama_ke_id_jurusan(self.a_jurusan.get()),
                jenis=self.a_jenis.get(), kategori=self.a_kategori.get(),
                stok=self.a_stok.get(), kapasitas=self.a_kapasitas.get())
            messagebox.showinfo("Berhasil", "Data fasilitas berhasil diperbarui.")
            self._bersihkan_form_admin()
            self._perbarui_semua()
        except ValueError as error:
            messagebox.showerror("Gagal mengubah fasilitas", str(error))

    # Menghapus fasilitas yang telah dipilih setelah mendapat konfirmasi admin.
    def _hapus_fasilitas(self):
        if not self.selected_facility_id:
            messagebox.showwarning("Pilih fasilitas", "Pilih fasilitas dari tabel terlebih dahulu.")
            return
        if not messagebox.askyesno("Konfirmasi", "Hapus fasilitas yang dipilih?"):
            return
        try:
            self.layanan.hapus_fasilitas(self.selected_facility_id)
            messagebox.showinfo("Berhasil", "Fasilitas berhasil dihapus.")
            self._bersihkan_form_admin()
            self._perbarui_semua()
        except ValueError as error:
            messagebox.showerror("Gagal menghapus fasilitas", str(error))

    # Mengambil data fasilitas dari tabel dan menampilkannya pada form admin.
    def _pilih_fasilitas(self, _event=None):
        pilihan = self.facility_tree.selection()
        if not pilihan:
            return
        values = self.facility_tree.item(pilihan[0], "values")
        self.selected_facility_id = values[0]
        data = next((x for x in self.layanan.ambil_fasilitas()
                     if x["id_fasilitas"] == self.selected_facility_id), None)
        if not data:
            return
        self.a_nama.set(data["nama"])
        self.a_jurusan.set(self._id_ke_nama_jurusan(data["id_jurusan"]))
        self.a_jenis.set(data["jenis"])
        self.a_kategori.set(data["kategori"])
        self.a_stok.set(data["stok"])
        self.a_kapasitas.set(data["kapasitas"])

    # Mengosongkan form admin dan mengatur kembali nilai input ke kondisi awal.
    def _bersihkan_form_admin(self):
        self.selected_facility_id = None
        self.a_nama.set("")
        self.a_kategori.set("")
        self.a_stok.set("1")
        self.a_kapasitas.set("0")
        self.a_jenis.set("Barang")
        if hasattr(self, "facility_tree"):
            for item in self.facility_tree.selection():
                self.facility_tree.selection_remove(item)

    # Memproses perubahan status pengajuan peminjaman oleh admin.
    def _ubah_status(self, status):
        pilihan = self.booking_tree.selection()
        if not pilihan:
            messagebox.showwarning("Pilih pengajuan", "Pilih pengajuan dari tabel terlebih dahulu.")
            return
        booking_id = self.booking_tree.item(pilihan[0], "values")[0]
        try:
            self.layanan.ubah_status_peminjaman(booking_id, status)
            messagebox.showinfo("Berhasil", f"Pengajuan {booking_id} telah {status.lower()}.")
            self._perbarui_semua()
        except ValueError as error:
            messagebox.showerror("Gagal memproses pengajuan", str(error))

    # ------------------------- REFRESH DATA -------------------------

    # Mengubah nama jurusan menjadi ID jurusan berdasarkan data penyimpanan.
    def _nama_ke_id_jurusan(self, nama):
        return next((x["id_jurusan"] for x in self.layanan.ambil_jurusan()
                     if x["nama_jurusan"] == nama), "")

    # Mengubah ID jurusan menjadi nama jurusan berdasarkan data penyimpanan.
    def _id_ke_nama_jurusan(self, identitas):
        return next((x["nama_jurusan"] for x in self.layanan.ambil_jurusan()
                     if x["id_jurusan"] == identitas), "")

    # Memperbarui seluruh tampilan data pada Dashboard Anggota dan Dashboard Admin.
    def _perbarui_semua(self):
        if not hasattr(self, "page_member"):
            return
        jurusan = self.layanan.ambil_jurusan()
        nama_jurusan = [x["nama_jurusan"] for x in jurusan]
        if hasattr(self, "m_jurusan_box"):
            self.m_jurusan_box.configure(values=nama_jurusan)
            self.a_jurusan_box.configure(values=nama_jurusan)
            if self.m_jurusan.get() not in nama_jurusan:
                self.m_jurusan.set(nama_jurusan[0] if nama_jurusan else "")
            if self.a_jurusan.get() not in nama_jurusan:
                self.a_jurusan.set(nama_jurusan[0] if nama_jurusan else "")
            self._perbarui_pilihan_fasilitas()

        bookings = self.layanan.ambil_peminjaman()
        member_data = [x for x in bookings if x["nama_peminjam"].casefold()
                       == self.m_nama.get().strip().casefold()] if self.m_nama.get().strip() else bookings
        self._isi_tabel(self.member_tree, member_data,
                        ["nama_peminjam", "nama_fasilitas", "tanggal",
                         "jam_mulai", "jam_selesai", "jumlah", "status"])

        if hasattr(self, "facility_tree"):
            self._muat_tabel_fasilitas()
            self._isi_tabel(self.booking_tree, bookings,
                            ["id_peminjaman", "nama_peminjam", "nama_jurusan",
                             "nama_fasilitas", "tanggal", "jam_mulai",
                             "jam_selesai", "jumlah", "status"])
            terbaru = sorted(bookings, key=lambda x: x.get("tanggal", ""), reverse=True)
            self._isi_tabel(self.summary_tree, terbaru[:10],
                            ["id_peminjaman", "nama_peminjam", "nama_fasilitas",
                             "tanggal", "status"])
            ringkasan = self.layanan.ringkasan()
            for key, label in self.summary_labels.items():
                label.configure(text=str(ringkasan.get(key, 0)))

    # Memuat data fasilitas ke tabel admin setelah proses pencarian dan pengurutan.
    def _muat_tabel_fasilitas(self):
        if not hasattr(self, "facility_tree"):
            return
        jurusan = {x["id_jurusan"]: x["nama_jurusan"]
                   for x in self.layanan.ambil_jurusan()}
        data = []
        for item in self.layanan.ambil_fasilitas():
            baris = dict(item)
            baris["nama_jurusan"] = jurusan.get(item["id_jurusan"], "-")
            data.append(baris)

        keyword = self.a_cari.get().strip() if hasattr(self, "a_cari") else ""
        if keyword:
            data = self.layanan.cari_data(
                data, keyword, "nama", "nama_jurusan", "jenis", "kategori")
        urut = self.a_urut.get() if hasattr(self, "a_urut") else "Nama A-Z"
        if urut == "Nama Z-A":
            data = self.layanan.urutkan_data(data, "nama", descending=True)
        elif urut == "Stok terbesar":
            data = self.layanan.urutkan_data(data, "stok", descending=True)
        elif urut == "Kapasitas terbesar":
            data = self.layanan.urutkan_data(data, "kapasitas", descending=True)
        else:
            data = self.layanan.urutkan_data(data, "nama")
        self._isi_tabel(self.facility_tree, data,
                        ["id_fasilitas", "nama", "nama_jurusan",
                         "jenis", "kategori", "stok", "kapasitas"])
