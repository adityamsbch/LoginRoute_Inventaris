"""
MODUL 3: MANAJEMEN PRIORITAS & PENGURUTAN INVENTARIS (SORTING)
--------------------------------------------------------------
Menyediakan tiga algoritma pengurutan untuk kebutuhan operasional gudang:
1. Bubble Sort    : Mengurutkan berdasarkan berat paket (ringan -> berat).
2. Selection Sort : Mengurutkan produk pangan/kesehatan berdasarkan tanggal
                    kedaluwarsa terdekat (FEFO: First Expired, First Out).
3. Quick Sort     : Mengurutkan berdasarkan resi_id secara cepat (Divide & Conquer).
"""
from modul2_hash_table import tampilkan_paket


def bubble_sort(data, kolom="berat_kg"):
    """
    Membandingkan dua elemen yang bersebelahan dan menukarnya jika salah urutan.
    Berhenti lebih cepat jika dalam satu putaran tidak ada pertukaran sama sekali.
    """
    panjang = len(data)
    for i in range(panjang - 1):
        ada_pertukaran = False
        for j in range(panjang - 1 - i):
            if data[j][kolom] > data[j + 1][kolom]:
                data[j], data[j + 1] = data[j + 1], data[j]
                ada_pertukaran = True
        if not ada_pertukaran:
            break


def selection_sort(data, kolom="expired_date"):
    """
    Mencari nilai terkecil pada sisa data, lalu menukarnya ke posisi depan.
    Keunggulan: jumlah pertukaran memori paling sedikit (maksimal n-1 kali).
    """
    panjang = len(data)
    for i in range(panjang - 1):
        indeks_terkecil = i
        for j in range(i + 1, panjang):
            if data[j][kolom] < data[indeks_terkecil][kolom]:
                indeks_terkecil = j
        if indeks_terkecil != i:
            data[i], data[indeks_terkecil] = data[indeks_terkecil], data[i]


def quick_sort(data, kolom="resi_id", kiri=0, kanan=None):
    """
    Mengurutkan data dengan strategi Divide & Conquer secara rekursif.
    Elemen tengah dipilih sebagai pivot pembanding.
    """
    if kanan is None:
        kanan = len(data) - 1

    # Basis rekursi: jika bagian data kosong atau hanya 1 elemen, sudah terurut
    if kiri >= kanan:
        return

    # Pilih elemen tengah sebagai pivot dan pindahkan sementara ke ujung kanan
    tengah = (kiri + kanan) // 2
    data[tengah], data[kanan] = data[kanan], data[tengah]
    nilai_pivot = data[kanan][kolom]

    # Pindahkan semua data yang lebih kecil dari pivot ke sisi kiri 'batas'
    batas = kiri
    for i in range(kiri, kanan):
        if data[i][kolom] < nilai_pivot:
            data[i], data[batas] = data[batas], data[i]
            batas += 1

    # Kembalikan pivot ke posisi finalnya di antara bagian kiri dan kanan
    data[batas], data[kanan] = data[kanan], data[batas]

    # Urutkan sisi kiri dan sisi kanan secara rekursif
    quick_sort(data, kolom, kiri, batas - 1)
    quick_sort(data, kolom, batas + 1, kanan)


def menu_sorting(inventaris):
    """Menu interaktif untuk menjalankan Bubble Sort, Selection Sort, dan Quick Sort."""
    print("\n--- MENU SORTING INVENTARIS ---")
    print("1. Bubble Sort    (Berat paket: ringan -> berat)")
    print("2. Selection Sort (Expired terdekat: khusus Pangan & Kesehatan)")
    print("3. Quick Sort     (Tracking ID / Resi: kecil -> besar)")
    pilih = input("Pilih [1-3]: ").strip()

    if pilih == "1":
        salinan = list(inventaris)
        bubble_sort(salinan, "berat_kg")
        print("\nHASIL BUBBLE SORT - Urutan berat ringan -> berat")
        tampilkan_paket(salinan)

    elif pilih == "2":
        salinan = []
        for paket in inventaris:
            if paket["kategori"] in ("Pangan", "Kesehatan"):
                salinan.append(paket)
        selection_sort(salinan, "expired_date")
        print("\nHASIL SELECTION SORT - Kedaluwarsa terdekat dahulu (FEFO)")
        tampilkan_paket(salinan)

    elif pilih == "3":
        salinan = list(inventaris)
        quick_sort(salinan, "resi_id")
        print("\nHASIL QUICK SORT - Tracking ID kecil -> besar")
        tampilkan_paket(salinan)

    else:
        print("[!] Pilihan tidak valid.")
