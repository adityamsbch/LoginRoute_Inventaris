"""
MODUL 4: MESIN PENCARIAN PAKET CEPAT (SEARCHING)
------------------------------------------------
Menyediakan dua metode pencarian paket:
1. Linear Search : Mengecek data satu per satu (cocok untuk pencarian kata
                   di nama barang pada data yang belum terurut).
2. Binary Search : Membagi dua rentang pencarian berulang kali pada data
                   yang SUDAH terurut berdasarkan resi_id.
"""
from modul2_hash_table import tampilkan_paket
from modul3_sorting import quick_sort


def linear_search(data, kata_kunci):
    """
    Mencari paket dengan memeriksa setiap elemen dari awal hingga akhir.
    Cocok jika kata_kunci merupakan bagian dari nama barang (tidak peka huruf besar/kecil).
    """
    kata = kata_kunci.lower()
    hasil = []
    for paket in data:
        if kata in paket["nama_barang"].lower():
            hasil.append(paket)
    return hasil


def sudah_terurut(data):
    """Memeriksa apakah daftar paket sudah terurut naik berdasarkan resi_id."""
    for i in range(len(data) - 1):
        if data[i]["resi_id"] > data[i + 1]["resi_id"]:
            return False
    return True


def binary_search(data, target_resi):
    """
    Mencari nomor resi pada data yang SUDAH terurut menaik.
    Mengembalikan pasangan (indeks_ditemukan, jumlah_langkah).
    Jika tidak ditemukan, indeks bernilai -1.
    """
    kiri = 0
    kanan = len(data) - 1
    langkah = 0

    while kiri <= kanan:
        langkah += 1
        tengah = (kiri + kanan) // 2
        resi_tengah = data[tengah]["resi_id"]

        if resi_tengah == target_resi:
            return tengah, langkah
        elif resi_tengah < target_resi:
            kiri = tengah + 1
        else:
            kanan = tengah - 1

    return -1, langkah


def menu_searching(inventaris):
    """Menu interaktif untuk Linear Search (nama barang) dan Binary Search (resi_id)."""
    print("\n--- MENU PENCARIAN PAKET ---")
    print("1. Linear Search (Berdasarkan nama barang / pencarian parsial)")
    print("2. Binary Search (Berdasarkan Tracking ID / resi_id)")
    pilih = input("Pilih [1-2]: ").strip()

    if pilih == "1":
        kata = input("Masukkan kata kunci nama barang: ").strip()
        hasil = linear_search(inventaris, kata)
        print(f"Ditemukan {len(hasil)} paket (memeriksa {len(inventaris)} data).")
        tampilkan_paket(hasil)

    elif pilih == "2":
        if not inventaris:
            print("[!] Data inventaris masih kosong.")
            return

        # Prasyarat wajib Binary Search: data harus terurut berdasarkan resi_id
        if not sudah_terurut(inventaris):
            print("[i] Data belum terurut -> Quick Sort dijalankan terlebih dahulu.")
            quick_sort(inventaris, "resi_id")
        else:
            print("[i] Data sudah terurut berdasarkan Tracking ID.")

        try:
            resi = int(input("Masukkan Tracking ID (5 digit): ").strip())
        except ValueError:
            print("[!] Tracking ID harus berupa angka.")
            return

        indeks, langkah = binary_search(inventaris, resi)
        if indeks == -1:
            print(f"Paket dengan Resi {resi} tidak ditemukan ({langkah} langkah).")
        else:
            print(f"Paket ditemukan pada indeks {indeks} dalam {langkah} langkah.")
            tampilkan_paket([inventaris[indeks]])

    else:
        print("[!] Pilihan tidak valid.")
