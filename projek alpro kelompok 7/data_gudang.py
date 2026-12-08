"""
PENGELOLAAN DATA GUDANG (CSV & TAMPILAN TABEL)
----------------------------------------------
Menangani pembacaan file CSV ke memori (list inventaris + Hash Table),
penyimpanan ulang ke CSV, serta pencetakan daftar paket dalam bentuk tabel rapi.
"""
import csv
import os

from modul2_hash_table import CustomHashTable

# Lokasi default CSV diarahkan ke folder tempat file program ini berada
FOLDER_PROYEK = os.path.dirname(os.path.abspath(__file__))
NAMA_CSV = os.path.join(FOLDER_PROYEK, "data_paket_gudang.csv")

KOLOM_CSV = [
    "resi_id",
    "kode_barang",
    "nama_barang",
    "kategori",
    "berat_kg",
    "expired_date",
    "kondisi",
    "rak_tujuan",
]


def muat_csv(path=NAMA_CSV):
    """
    Membaca data paket dari file CSV dan memasukkannya ke:
    1) list 'inventaris' untuk sorting/searching, dan
    2) 'tabel' (CustomHashTable) untuk pencarian cepat kode barang.
    """
    inventaris = []
    tabel = CustomHashTable()

    with open(path, encoding="utf-8-sig", newline="") as file:
        pembaca = csv.DictReader(file)
        for baris in pembaca:
            baris["resi_id"] = int(baris["resi_id"])
            baris["berat_kg"] = float(baris["berat_kg"])
            inventaris.append(baris)
            tabel.insert(baris["kode_barang"], baris)

    return inventaris, tabel


def simpan_csv(inventaris, path=NAMA_CSV):
    """Menyimpan seluruh data paket di list inventaris ke file CSV."""
    with open(path, "w", encoding="utf-8", newline="") as file:
        penulis = csv.DictWriter(file, fieldnames=KOLOM_CSV)
        penulis.writeheader()
        for paket in inventaris:
            baris = dict(paket)
            baris["berat_kg"] = f"{paket['berat_kg']:.2f}"
            penulis.writerow(baris)


def tampilkan_paket(data, batas=10):
    """Mencetak daftar paket dalam format tabel yang rapi di terminal."""
    if not data:
        print("\n(Tidak ada data paket untuk ditampilkan.)")
        return

    print(
        f"\n{'No':>3} {'Resi':>5} {'Kode':<7} {'Nama Barang':<34} "
        f"{'Kategori':<10} {'Berat':>6} {'Expired':<10} {'Rak':<6}"
    )
    print("-" * 92)

    jumlah_tampil = len(data) if batas is None else min(len(data), batas)
    for nomor in range(jumlah_tampil):
        p = data[nomor]
        print(
            f"{nomor + 1:>3} {p['resi_id']:>5} {p['kode_barang']:<7} "
            f"{p['nama_barang'][:34]:<34} {p['kategori']:<10} "
            f"{p['berat_kg']:>6.2f} {p['expired_date']:<10} {p['rak_tujuan']:<6}"
        )

    if batas is not None and len(data) > batas:
        print(f"... menampilkan {batas} dari {len(data)} data")
