"""
LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0
==========================================
Program utama berbasis Command-Line Interface (CLI) yang menghubungkan
6 modul algoritma:
- Modul 1 (modul1_registrasi.py) : Registrasi & validasi paket baru
- Modul 2 (modul2_hash_table.py) : Custom Hash Table (Separate Chaining)
- Modul 3 (modul3_sorting.py)    : Bubble Sort, Selection Sort, Quick Sort
- Modul 4 (modul4_searching.py)  : Linear Search & Binary Search
- Modul 5 (modul5_graf.py)       : Graf Gudang, Rute BFS & Patroli DFS
- Modul 6 (modul6_analisis.py)   : Analisis Big-O & Uji Kinerja Empiris
"""
import os

from data_gudang import NAMA_CSV, muat_csv, simpan_csv
from modul1_registrasi import registrasi_paket
from modul2_hash_table import CustomHashTable, menu_hash
from modul3_sorting import menu_sorting
from modul4_searching import menu_searching
from modul5_graf import bangun_graf, menu_bfs, menu_dfs
from modul6_analisis import uji_kinerja


def kelola_data_csv(inventaris, tabel):
    """Submenu untuk memuat ulang data CSV atau mengosongkan seluruh inventaris."""
    print("\n--- KELOLA DATA CSV ---")
    print("1. Muat data dari file CSV")
    print("2. Kosongkan seluruh data inventaris")
    aksi = input("Pilih [1-2]: ").strip()

    if aksi == "1":
        path = input(f"Nama/lokasi file CSV [{NAMA_CSV}]: ").strip() or NAMA_CSV
        try:
            inventaris_baru, tabel_baru = muat_csv(path)
            print(f"[i] Berhasil memuat {len(inventaris_baru)} data paket.")
            return inventaris_baru, tabel_baru
        except (OSError, KeyError, ValueError) as error:
            print(f"[!] Gagal memuat file CSV: {error}")
            return inventaris, tabel

    elif aksi == "2":
        inventaris_kosong = []
        tabel_kosong = CustomHashTable()
        try:
            simpan_csv(inventaris_kosong)
            print("[i] Data inventaris dan file CSV berhasil dikosongkan.")
            return inventaris_kosong, tabel_kosong
        except OSError as error:
            print(f"[!] Gagal memperbarui file CSV: {error}")
            return inventaris, tabel

    else:
        print("[!] Pilihan tidak valid.")
        return inventaris, tabel


def tampilkan_menu_utama():
    """Mencetak tampilan menu utama CLI sesuai panduan proyek."""
    print("\n" + "=" * 56)
    print("     LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0")
    print("=" * 56)
    print("1. Registrasi Paket Baru (Modul 1: Validasi & Intake)")
    print("2. Tampilkan Status Custom Hash Table (Modul 2: Bucket & Kolisi)")
    print("3. Menu Sorting Inventaris (Modul 3: Bubble, Selection, Quick)")
    print("4. Menu Pencarian Paket (Modul 4: Linear & Binary Search)")
    print("5. Navigasi Jalur Terpendek AGV - BFS (Modul 5: Rute Optimal)")
    print("6. Tur Patroli Inspeksi Lorong - DFS (Modul 5: Penelusuran Penuh)")
    print("7. Jalankan Uji Kinerja Empiris Runtime (Modul 6: Benchmark)")
    print("8. Muat Data Sampel CSV / Reset Data")
    print("0. Keluar dari Sistem")
    print("=" * 56)


def main():
    """Titik masuk utama program CLI LogiRoute Engine."""
    inventaris = []
    tabel = CustomHashTable()
    graf = bangun_graf()

    if os.path.exists(NAMA_CSV):
        inventaris, tabel = muat_csv(NAMA_CSV)
        print(f"[i] {len(inventaris)} data dimuat dari data_paket_gudang.csv")

    while True:
        tampilkan_menu_utama()
        pilih = input("Pilih Menu [0-8]: ").strip()

        if pilih == "1":
            registrasi_paket(inventaris, tabel)
        elif pilih == "2":
            menu_hash(tabel, inventaris, simpan_csv)
        elif pilih == "3":
            menu_sorting(inventaris)
        elif pilih == "4":
            menu_searching(inventaris)
        elif pilih == "5":
            menu_bfs(graf, tabel)
        elif pilih == "6":
            menu_dfs(graf)
        elif pilih == "7":
            uji_kinerja()
        elif pilih == "8":
            inventaris, tabel = kelola_data_csv(inventaris, tabel)
        elif pilih == "0":
            print("Terima kasih. Sistem ditutup.")
            break
        else:
            print("[!] Pilihan tidak valid.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nProgram dihentikan.")
