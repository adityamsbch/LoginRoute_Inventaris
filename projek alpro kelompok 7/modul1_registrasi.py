"""
MODUL 1: ALUR PENERIMAAN PAKET & REPRESENTASI ALGORITMA
-------------------------------------------------------
Menjalankan alur lengkap saat paket baru datang di dock penerimaan:
1. Pemeriksaan kondisi fisik (Baik / Rusak)
2. Input & validasi atribut (Nama, Kategori, Berat > 0, Expired Date valid)
3. Pembuatan Resi 5 digit unik & Kode Barang unik
4. Penentuan nomor rak tujuan (Hashing atau dialihkan ke RETUR)
5. Penyimpanan ke inventaris, Hash Table, dan CSV + Cetak Label Resi
"""
import random
from datetime import datetime

from modul2_hash_table import simpan_csv
from modul2_hash_table import hash_function
from modul5_graf import zona_dari_rak

KATEGORI_VALID = ["Elektronik", "Pangan", "Fashion", "Kosmetik", "Kesehatan", "Peralatan"]

# Awalan kode rak berdasarkan kelompok kategori barang
ZONA_RAK = {
    "Elektronik": "1",
    "Peralatan": "1",
    "Fashion": "2",
    "Pangan": "2",
    "Kosmetik": "3",
    "Kesehatan": "3",
}


def tanggal_valid(teks):
    """Memastikan tanggal berformat YYYY-MM-DD dan benar-benar ada di kalender."""
    if len(teks) != 10:
        return False
    try:
        datetime.strptime(teks, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def input_pilihan(pesan, daftar_pilihan):
    """Meminta input pengguna berulang kali hingga memilih salah satu opsi yang sah."""
    while True:
        isian = input(pesan).strip().capitalize()
        if isian in daftar_pilihan:
            return isian
        print(f"  [!] Pilihan tidak valid. Pilih salah satu: {', '.join(daftar_pilihan)}")


def input_nama_barang():
    """Memastikan nama barang tidak kosong."""
    while True:
        nama = input("Nama barang  : ").strip()
        if nama:
            return nama
        print("  [!] Nama barang tidak boleh kosong.")


def input_berat_kg():
    """Memastikan berat berupa angka positif (> 0)."""
    while True:
        teks_berat = input("Berat (kg)   : ").strip().replace(",", ".")
        try:
            berat = float(teks_berat)
            if berat > 0:
                return berat
            print("  [!] Berat harus lebih dari 0.")
        except ValueError:
            print("  [!] Berat harus berupa angka.")


def input_tanggal_expired():
    """Memastikan tanggal kedaluwarsa valid dengan format YYYY-MM-DD."""
    while True:
        expired = input("Expired (YYYY-MM-DD): ").strip()
        if tanggal_valid(expired):
            return expired
        print("  [!] Format tanggal salah atau tanggal tidak valid (contoh: 2027-05-15).")


def buat_resi_unik(inventaris):
    """Menghasilkan nomor resi acak 5 digit yang belum pernah dipakai."""
    resi_terpakai = {paket["resi_id"] for paket in inventaris}
    while True:
        resi_baru = random.randint(10000, 99999)
        if resi_baru not in resi_terpakai:
            return resi_baru


def buat_kode_barang_unik(inventaris, tabel):
    """Menghasilkan kode barang berurutan (PKG-01, PKG-02, dst) yang belum dipakai."""
    nomor = len(inventaris) + 1
    while tabel.search(f"PKG-{nomor:02d}") is not None:
        nomor += 1
    return f"PKG-{nomor:02d}"


def hitung_rak(kode_barang, kategori):
    """
    Menentukan nomor rak menggunakan hasil hash kode barang.
    Contoh: kategori Elektronik (awalan 1) + hash slot 0 -> R-101.
    """
    awalan = ZONA_RAK[kategori]
    nomor_slot = hash_function(kode_barang) + 1
    return f"R-{awalan}{nomor_slot:02d}"


def registrasi_paket(inventaris, tabel):
    """Alur utama penerimaan paket baru sesuai diagram alir Modul 1."""
    print("\n--- REGISTRASI PAKET BARU ---")

    # Langkah 1: Cek kondisi fisik
    kondisi = input_pilihan("Kondisi fisik (Baik/Rusak): ", ["Baik", "Rusak"])
    if kondisi == "Rusak":
        print("  [!] Paket RUSAK -> ditolak dari rak reguler, dialihkan ke RETUR.")

    # Langkah 2: Input & validasi data barang
    nama = input_nama_barang()
    kategori = input_pilihan(f"Kategori ({'/'.join(KATEGORI_VALID)}): ", KATEGORI_VALID)
    berat = input_berat_kg()
    expired = input_tanggal_expired()

    # Langkah 3: Buat ID pelacakan unik dan kode barang
    resi = buat_resi_unik(inventaris)
    kode = buat_kode_barang_unik(inventaris, tabel)

    # Langkah 4: Tentukan rak tujuan
    if kondisi == "Rusak":
        rak = "RETUR"
    else:
        rak = hitung_rak(kode, kategori)

    paket_baru = {
        "resi_id": resi,
        "kode_barang": kode,
        "nama_barang": nama,
        "kategori": kategori,
        "berat_kg": berat,
        "expired_date": expired,
        "kondisi": kondisi,
        "rak_tujuan": rak,
    }

    # Langkah 5: Simpan ke memori dan file CSV (batalkan jika CSV gagal ditulis)
    inventaris.append(paket_baru)
    tabel.insert(kode, paket_baru)

    try:
        simpan_csv(inventaris)
    except OSError as error:
        inventaris.remove(paket_baru)
        tabel.delete(kode)
        print(f"[!] Gagal menyimpan CSV: {error}")
        return

    # Langkah 6: Cetak label resi
    zona = zona_dari_rak(rak)
    print("\n+----------------- LABEL RESI -----------------+")
    print(f"  Resi : {resi}      Kode : {kode}")
    print(f"  Nama : {nama}")
    print(f"  Rak  : {rak} (Zona {zona})   Berat: {berat:.2f} kg")
    print("+----------------------------------------------+")
