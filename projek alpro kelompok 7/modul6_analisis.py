"""
MODUL 6: ANALISIS KOMPLEKSITAS & PENGUJIAN KINERJA EMPIRIS
----------------------------------------------------------
Menampilkan tabel teoretis Big-O (Waktu & Ruang) serta melakukan benchmark
pengukuran waktu eksekusi nyata (dalam milidetik) mulai dari 100 paket CSV
hingga ukuran benchmark sebelumnya: 500, 1000, 2000, dan 4000 data.
"""
import math
import random
import sys
import time

from modul2_hash_table import NAMA_CSV, muat_csv
from modul2_hash_table import CustomHashTable
from modul3_sorting import bubble_sort, selection_sort, quick_sort
from modul4_searching import linear_search, binary_search
from modul5_graf import bfs, dfs

UKURAN_UJI_LANJUTAN = (500, 1000, 2000, 4000)

# Tabel kompleksitas teoretis: (Nama Algoritma, Best, Average, Worst, Space)
TABEL_TEORI = [
    ("Bubble Sort",     "O(n)",       "O(n^2)",     "O(n^2)",   "O(1)"),
    ("Selection Sort",  "O(n^2)",     "O(n^2)",     "O(n^2)",   "O(1)"),
    ("Quick Sort",      "O(n log n)", "O(n log n)", "O(n^2)",   "O(log n)"),
    ("Linear Search",   "O(1)",       "O(n)",       "O(n)",     "O(1)"),
    ("Binary Search",   "O(1)",       "O(log n)",   "O(log n)", "O(1)"),
    ("Hash Table",      "O(1)",       "O(1+n/M)",   "O(n)",     "O(n)"),
    ("BFS",             "O(V+E)",     "O(V+E)",     "O(V+E)",   "O(V)"),
    ("DFS",             "O(V+E)",     "O(V+E)",     "O(V+E)",   "O(V)"),
]


# DFS rekursif dipakai pada graf sintetis hingga 4000 simpul.
sys.setrecursionlimit(20000)


def buat_data_pertumbuhan(data_csv, jumlah_maksimum):
    """Pertahankan data CSV sebagai awalan, lalu tambahkan paket simulasi."""
    data = list(data_csv)
    if len(data) >= jumlah_maksimum:
        return data[:jumlah_maksimum]

    acak = random.Random(42)
    resi_terpakai = {paket["resi_id"] for paket in data}
    pilihan_resi = [
        resi for resi in range(10000, 100000)
        if resi not in resi_terpakai
    ]
    resi_tambahan = acak.sample(pilihan_resi, jumlah_maksimum - len(data))

    for nomor, resi in enumerate(resi_tambahan, start=len(data) + 1):
        tahun = acak.randint(2025, 2030)
        bulan = acak.randint(1, 12)
        tanggal = acak.randint(1, 28)
        data.append({
            "resi_id": resi,
            "kode_barang": f"SIM-{nomor:04d}",
            "nama_barang": f"Barang Simulasi {nomor}",
            "kategori": "Pangan",
            "berat_kg": round(acak.uniform(0.05, 10.0), 2),
            "expired_date": f"{tahun}-{bulan:02d}-{tanggal:02d}",
            "kondisi": "Baik",
            "rak_tujuan": "R-201",
        })
    return data


def buat_graf_pertumbuhan(jumlah_simpul, acak):
    """Membuat graf terhubung dengan jumlah sisi sebanding dengan simpul."""
    graf = {simpul: [] for simpul in range(jumlah_simpul)}
    sisi = [
        (simpul, acak.randrange(simpul))
        for simpul in range(1, jumlah_simpul)
    ]
    sisi.extend(
        (acak.randrange(jumlah_simpul), acak.randrange(jumlah_simpul))
        for _ in range(jumlah_simpul)
    )

    for asal, tujuan in sisi:
        if asal != tujuan:
            graf[asal].append(tujuan)
            graf[tujuan].append(asal)
    return graf


def ukur_waktu_ms(fungsi, ulang=1):
    """Mengukur rata-rata waktu eksekusi suatu fungsi dalam satuan milidetik (ms)."""
    mulai = time.perf_counter()
    for _ in range(ulang):
        fungsi()
    selesai = time.perf_counter()
    return (selesai - mulai) / ulang * 1000


def tampilkan_tabel_teori():
    """Mencetak tabel perbandingan kompleksitas teoretis Big-O."""
    print("\n=== A. KOMPLEKSITAS TEORETIS (Big-O) ===")
    print(f"{'Algoritma':<16}{'Best':<12}{'Average':<12}{'Worst':<10}{'Space':<10}")
    print("-" * 60)
    for nama, best, avg, worst, space in TABEL_TEORI:
        print(f"{nama:<16}{best:<12}{avg:<12}{worst:<10}{space:<10}")


def prediksi_pertumbuhan(orde, n):
    """Menghitung rasio pertumbuhan teoretis f(n) terhadap ukuran awal."""
    if orde == "O(1)":
        return 1
    if orde == "O(log n)":
        return math.log2(n)
    if orde == "O(n)":
        return n
    if orde == "O(n log n)":
        return n * math.log2(n)
    if orde == "O(n^2)":
        return n * n
    return n


def uji_kinerja():
    """Bandingkan waktu aktual dengan pertumbuhan Big-O pada beberapa ukuran."""
    data_csv, _ = muat_csv(NAMA_CSV)
    if not data_csv:
        raise ValueError(f"Tidak ada data paket untuk diuji pada '{NAMA_CSV}'.")

    ukuran_awal = len(data_csv)
    daftar_ukuran = sorted(set((ukuran_awal,) + UKURAN_UJI_LANJUTAN))
    data_maksimum = buat_data_pertumbuhan(data_csv, daftar_ukuran[-1])

    daftar_uji = [
        ("Bubble Sort", "O(n^2)"),
        ("Selection Sort", "O(n^2)"),
        ("Quick Sort", "O(n log n)"),
        ("Linear Search*", "O(n)"),
        ("Binary Search", "O(log n)"),
        ("Hash Table M=13", "O(n)"),
        ("BFS (V+E)", "O(n)"),
        ("DFS (V+E)", "O(n)"),
    ]
    catatan_waktu = {nama: [] for nama, _ in daftar_uji}
    acak = random.Random(42)

    for n in daftar_ukuran:
        data = data_maksimum[:n]
        data_terurut = list(data)
        quick_sort(data_terurut, "resi_id")
        resi_uji = acak.sample([paket["resi_id"] for paket in data], min(100, n))
        kode_uji = acak.sample([paket["kode_barang"] for paket in data], min(100, n))

        tabel = CustomHashTable()
        for paket in data:
            tabel.insert(paket["kode_barang"], paket)

        graf = buat_graf_pertumbuhan(n, acak)

        catatan_waktu["Bubble Sort"].append(
            ukur_waktu_ms(lambda: bubble_sort(list(data), "berat_kg"))
        )
        catatan_waktu["Selection Sort"].append(
            ukur_waktu_ms(lambda: selection_sort(list(data), "expired_date"))
        )
        catatan_waktu["Quick Sort"].append(
            ukur_waktu_ms(lambda: quick_sort(list(data), "resi_id"), ulang=3)
        )
        catatan_waktu["Linear Search*"].append(
            ukur_waktu_ms(lambda: linear_search(data, "kata-tidak-ditemukan"), ulang=20)
        )
        catatan_waktu["Binary Search"].append(
            ukur_waktu_ms(
                lambda: [binary_search(data_terurut, resi) for resi in resi_uji],
                ulang=10,
            ) / len(resi_uji)
        )
        catatan_waktu["Hash Table M=13"].append(
            ukur_waktu_ms(
                lambda: [tabel.search(kode) for kode in kode_uji],
                ulang=10,
            ) / len(kode_uji)
        )
        catatan_waktu["BFS (V+E)"].append(
            ukur_waktu_ms(lambda: bfs(graf, 0, -1), ulang=10)
        )
        catatan_waktu["DFS (V+E)"].append(
            ukur_waktu_ms(lambda: dfs(graf, 0, set(), []), ulang=10)
        )

    print("\n=== UJI KINERJA EMPIRIS: PERTUMBUHAN DATA ===")
    print(f"Sumber data: {NAMA_CSV}")
    print(f"Data CSV aktual: {ukuran_awal} paket; dipakai sebagai titik awal pertumbuhan.")
    print("Untuk ukuran di atas CSV, data paket simulasi ditambahkan.")
    print("BFS/DFS memakai graf sintetis terhubung dengan jumlah simpul sesuai ukuran uji.")
    tampilkan_tabel_teori()

    print("\n=== HASIL PENGUKURAN (rata-rata milidetik) ===")
    kepala = f"{'Algoritma':<18}" + "".join(f"{'n=' + str(n):>10}" for n in daftar_ukuran)
    kepala += f"{'Rasio':>9}{'Prediksi':>10}  {'Orde':<11}{'Hasil'}"
    print(kepala)
    print("-" * len(kepala))

    for nama, orde in daftar_uji:
        waktu = catatan_waktu[nama]
        rasio = waktu[-1] / waktu[0] if waktu[0] else 0
        prediksi = (
            prediksi_pertumbuhan(orde, daftar_ukuran[-1])
            / prediksi_pertumbuhan(orde, daftar_ukuran[0])
        )
        status = "SESUAI" if prediksi and 0.5 <= rasio / prediksi <= 2.5 else "MENYIMPANG"
        baris_waktu = "".join(f"{nilai:>10.4f}" for nilai in waktu)
        print(
            f"{nama:<18}{baris_waktu}{rasio:>9.1f}{prediksi:>10.1f}  "
            f"{orde:<11}{status}"
        )

    print("-" * len(kepala))
    print(
        f"Rasio dan prediksi membandingkan n={daftar_ukuran[-1]} "
        f"dengan n={daftar_ukuran[0]}."
    )
    print("Prediksi dihitung dari orde Big-O; hasil waktu dapat berbeda antar komputer.")
    print("Linear Search diuji dengan kata yang tidak ditemukan (kasus terburuk).")
    print("Hash Table memakai M=13 tetap; rasio aktual dipengaruhi distribusi kolisi dan overhead.")
