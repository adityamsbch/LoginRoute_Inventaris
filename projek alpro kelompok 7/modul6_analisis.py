"""
MODUL 6: ANALISIS KOMPLEKSITAS & PENGUJIAN KINERJA EMPIRIS
----------------------------------------------------------
Menampilkan tabel teoretis Big-O (Waktu & Ruang) serta melakukan benchmark
pengukuran waktu eksekusi nyata (dalam milidetik) untuk ukuran data
n = 500, 1000, 2000, dan 4000.
"""
import math
import random
import sys
import time

from modul2_hash_table import CustomHashTable, UKURAN_TABEL_DEFAULT
from modul3_sorting import bubble_sort, selection_sort, quick_sort
from modul4_searching import linear_search, binary_search
from modul5_graf import bfs, dfs

# Memperbesar batas rekursi agar DFS pada graf uji ukuran n=4000 berjalan aman
sys.setrecursionlimit(20000)

# Tabel kompleksitas teoretis: (Nama Algoritma, Best, Average, Worst, Space)
TABEL_TEORI = [
    ("Bubble Sort",     "O(n)",       "O(n^2)",     "O(n^2)",   "O(1)"),
    ("Selection Sort",  "O(n^2)",     "O(n^2)",     "O(n^2)",   "O(1)"),
    ("Quick Sort",      "O(n log n)", "O(n log n)", "O(n^2)",   "O(log n)"),
    ("Linear Search",   "O(1)",       "O(n)",       "O(n)",     "O(1)"),
    ("Binary Search",   "O(1)",       "O(log n)",   "O(log n)", "O(1)"),
    ("Hash Table",      "O(1)",       "O(1)",       "O(n)",     "O(n)"),
    ("BFS",             "O(V+E)",     "O(V+E)",     "O(V+E)",   "O(V)"),
    ("DFS",             "O(V+E)",     "O(V+E)",     "O(V+E)",   "O(V)"),
]


def buat_data_acak(jumlah):
    """Membuat data paket simulasi secara acak sebanyak 'jumlah' buah."""
    daftar_resi = random.sample(range(10000, 100000), jumlah)
    data = []
    for indeks, resi in enumerate(daftar_resi):
        tahun = random.randint(2025, 2030)
        bulan = random.randint(1, 12)
        tanggal = random.randint(1, 28)
        paket = {
            "resi_id": resi,
            "kode_barang": f"PKG-{indeks + 1}",
            "nama_barang": f"Barang {random.randint(1, 1000000)}",
            "kategori": "Pangan",
            "berat_kg": round(random.uniform(0.05, 10.0), 2),
            "expired_date": f"{tahun}-{bulan:02d}-{tanggal:02d}",
            "kondisi": "Baik",
            "rak_tujuan": "R-201",
        }
        data.append(paket)
    return data


def buat_graf_acak(jumlah_simpul):
    """Membuat graf terhubung acak dengan 'jumlah_simpul' node dan sekitar 2n sisi."""
    graf = {i: [] for i in range(jumlah_simpul)}

    # Langkah 1: Hubungkan berantai agar semua simpul dijamin terhubung
    daftar_sisi = [(i, random.randrange(i)) for i in range(1, jumlah_simpul)]
    # Langkah 2: Tambah sisi acak untuk variasi jalur
    for _ in range(jumlah_simpul):
        daftar_sisi.append((random.randrange(jumlah_simpul), random.randrange(jumlah_simpul)))

    for u, v in daftar_sisi:
        if u != v:
            graf[u].append(v)
            graf[v].append(u)

    return graf


def bilangan_prima_berikutnya(n):
    """Mencari bilangan prima terkecil yang bernilai >= n."""
    kandidat = max(2, n)
    while True:
        prima = True
        for pembagi in range(2, int(kandidat ** 0.5) + 1):
            if kandidat % pembagi == 0:
                prima = False
                break
        if prima:
            return kandidat
        kandidat += 1


def ukur_waktu_ms(fungsi, ulang=1):
    """Mengukur rata-rata waktu eksekusi suatu fungsi dalam satuan milidetik (ms)."""
    mulai = time.perf_counter()
    for _ in range(ulang):
        fungsi()
    selesai = time.perf_counter()
    return (selesai - mulai) / ulang * 1000


def prediksi_pertumbuhan(orde, n):
    """Menghitung faktor pertumbuhan teoretis f(n) sesuai notasi Big-O."""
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


def tampilkan_tabel_teori():
    """Mencetak tabel perbandingan kompleksitas teoretis Big-O."""
    print("\n=== A. KOMPLEKSITAS TEORETIS (Big-O) ===")
    print(f"{'Algoritma':<16}{'Best':<12}{'Average':<12}{'Worst':<10}{'Space':<10}")
    print("-" * 60)
    for nama, best, avg, worst, space in TABEL_TEORI:
        print(f"{nama:<16}{best:<12}{avg:<12}{worst:<10}{space:<10}")


def uji_kinerja():
    """Menjalankan pengujian kinerja empiris dan membandingkan hasilnya dengan teori Big-O."""
    random.seed(42)
    daftar_ukuran = [500, 1000, 2000, 4000]

    daftar_uji = [
        ("Bubble Sort",     "O(n^2)"),
        ("Selection Sort",  "O(n^2)"),
        ("Quick Sort",      "O(n log n)"),
        ("Linear Search*",  "O(n)"),
        ("Binary Search",   "O(log n)"),
        ("Hash Table M=13", "O(n)"),
        ("Hash Table M~n",  "O(1)"),
        ("BFS (V+E)",       "O(n)"),
        ("DFS (V+E)",       "O(n)"),
    ]
    catatan_waktu = {nama: [] for nama, _ in daftar_uji}

    print("\nMenjalankan benchmark (data acak, harap tunggu beberapa detik)...")

    for n in daftar_ukuran:
        data = buat_data_acak(n)
        sampel_paket = random.sample(data, 200)
        sampel_kode = [p["kode_barang"] for p in sampel_paket]
        sampel_resi = [p["resi_id"] for p in sampel_paket]

        data_terurut = list(data)
        quick_sort(data_terurut, "resi_id")

        # Bandingkan Hash Table ukuran tetap M=13 vs ukuran dinamis M~n
        tabel_tetap = CustomHashTable(UKURAN_TABEL_DEFAULT)
        tabel_dinamis = CustomHashTable(bilangan_prima_berikutnya(n))
        for paket in data:
            tabel_tetap.insert(paket["kode_barang"], paket)
            tabel_dinamis.insert(paket["kode_barang"], paket)

        graf = buat_graf_acak(n)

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
            ukur_waktu_ms(lambda: linear_search(data, "tidak-ada"), ulang=20)
        )
        catatan_waktu["Binary Search"].append(
            ukur_waktu_ms(lambda: [binary_search(data_terurut, r) for r in sampel_resi], ulang=20) / 200
        )
        catatan_waktu["Hash Table M=13"].append(
            ukur_waktu_ms(lambda: [tabel_tetap.search(k) for k in sampel_kode], ulang=10) / 200
        )
        catatan_waktu["Hash Table M~n"].append(
            ukur_waktu_ms(lambda: [tabel_dinamis.search(k) for k in sampel_kode], ulang=10) / 200
        )
        catatan_waktu["BFS (V+E)"].append(
            ukur_waktu_ms(lambda: bfs(graf, 0, -1), ulang=10)
        )
        catatan_waktu["DFS (V+E)"].append(
            ukur_waktu_ms(lambda: dfs(graf, 0, set(), []), ulang=10)
        )

    tampilkan_tabel_teori()

    print("\n=== B. HASIL PENGUKURAN (milidetik, rata-rata) ===")
    kepala = f"{'Algoritma':<17}" + "".join(f"{'n=' + str(n):>10}" for n in daftar_ukuran)
    print(kepala + f"{'Rasio':>8}{'Prediksi':>10}  {'Orde':<11}{'Hasil'}")
    print("-" * 88)

    for nama, orde in daftar_uji:
        t = catatan_waktu[nama]
        rasio = t[-1] / t[0]
        prediksi = prediksi_pertumbuhan(orde, daftar_ukuran[-1]) / prediksi_pertumbuhan(orde, daftar_ukuran[0])
        status = "SESUAI" if 0.5 <= (rasio / prediksi) <= 2.5 else "MENYIMPANG"

        baris_waktu = "".join(f"{nilai:>10.4f}" for nilai in t)
        print(f"{nama:<17}{baris_waktu}{rasio:>8.1f}{prediksi:>10.1f}  {orde:<11}{status}")

    print("-" * 88)
    print(f"Rasio = waktu(n={daftar_ukuran[-1]}) / waktu(n={daftar_ukuran[0]}); "
          f"data bertambah {daftar_ukuran[-1] // daftar_ukuran[0]}x.")
    print("Prediksi = pertumbuhan teoretis Big-O. *Linear Search diuji pada kasus terburuk (tidak ketemu).")
    print("Hash Table M=13 : ukuran tabel tetap -> rantai makin panjang -> terukur O(n) (degradasi).")
    print("Hash Table M~n  : ukuran tabel ikut membesar -> rantai tetap pendek -> O(1).")
