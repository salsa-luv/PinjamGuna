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
