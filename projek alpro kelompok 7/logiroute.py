import csv
import os
import random
import sys
import time
from collections import deque
from datetime import datetime
from operator import itemgetter

sys.setrecursionlimit(20000)   # DFS rekursif pada graf besar (uji kinerja)

M = 13                         # ukuran hash table (bilangan prima)
NAMA_CSV = "data_paket_gudang_1.csv"
KATEGORI = ["Elektronik", "Pangan", "Fashion", "Kosmetik", "Kesehatan", "Peralatan"]

# MODUL 2 - CUSTOM HASH TABLE (Separate Chaining)
def hash_function(key, ukuran=M):
    """Polynomial rolling hash: h = (h*31 + ASCII karakter) mod ukuran."""
    h = 0
    for ch in str(key):
        h = (h * 31 + ord(ch)) % ukuran
    return h


class CustomHashTable:
    """Setiap slot berisi list [key, data]. Tabrakan = beberapa item di satu slot."""

    def __init__(self, ukuran=M):
        self.ukuran = ukuran
        self.tabel = [[] for _ in range(ukuran)]
        self.count = 0

    def insert(self, key, data):
        slot = self.tabel[hash_function(key, self.ukuran)]
        for pasangan in slot:              # key sudah ada -> perbarui
            if pasangan[0] == key:
                pasangan[1] = data
                return
        slot.append([key, data])
        self.count += 1

    def search(self, key):
        slot = self.tabel[hash_function(key, self.ukuran)]
        for k, data in slot:
            if k == key:
                return data
        return None

    def delete(self, key):
        slot = self.tabel[hash_function(key, self.ukuran)]
        for i, (k, _) in enumerate(slot):
            if k == key:
                slot.pop(i)
                self.count -= 1
                return True
        return False

    def display_table(self):
        print(f"\n{'Slot':<5}{'Isi':<5}Daftar key (rantai)")
        print("-" * 70)
        for i, slot in enumerate(self.tabel):
            isi = " -> ".join(k for k, _ in slot) if slot else "(kosong)"
            tanda = "  <== KOLISI" if len(slot) > 1 else ""
            print(f"[{i:2}]  {len(slot):<4}{isi}{tanda}")
        terpakai = sum(1 for s in self.tabel if s)
        print("-" * 70)
        print(f"Total item: {self.count} | Slot terpakai: {terpakai}/{self.ukuran} | "
              f"Kolisi: {self.count - terpakai} | "
              f"Rantai terpanjang: {max(len(s) for s in self.tabel)}")
        
# MODUL 3 - SORTING
def bubble_sort(data, kunci):
    """Tukar elemen bertetangga; berhenti lebih awal jika tak ada pertukaran."""
    n = len(data)
    for i in range(n - 1):
        ada_tukar = False
        for j in range(n - 1 - i):
            if kunci(data[j]) > kunci(data[j + 1]):
                data[j], data[j + 1] = data[j + 1], data[j]
                ada_tukar = True
        if not ada_tukar:
            break


def selection_sort(data, kunci):
    """Cari elemen terkecil di sisa data, tukar ke posisi depan (maks n-1 pertukaran)."""
    n = len(data)
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            if kunci(data[j]) < kunci(data[min_idx]):
                min_idx = j
        if min_idx != i:
            data[i], data[min_idx] = data[min_idx], data[i]


def quick_sort(data, kunci, kiri=0, kanan=None):
    """Quick Sort rekursif (Divide & Conquer), pivot = elemen tengah."""
    if kanan is None:
        kanan = len(data) - 1
    if kiri >= kanan:                      # basis rekursi: 0/1 elemen
        return
    tengah = (kiri + kanan) // 2           # pilih pivot tengah, pindah ke ujung
    data[tengah], data[kanan] = data[kanan], data[tengah]
    pivot = kunci(data[kanan])
    batas = kiri
    for i in range(kiri, kanan):           # partisi: yang < pivot ke kiri
        if kunci(data[i]) < pivot:
            data[i], data[batas] = data[batas], data[i]
            batas += 1
    data[batas], data[kanan] = data[kanan], data[batas]   # pivot ke posisi akhir
    quick_sort(data, kunci, kiri, batas - 1)
    quick_sort(data, kunci, batas + 1, kanan)


# MODUL 4 - SEARCHING
def linear_search(data, kata):
    """Cek satu per satu; cocok jika kata merupakan bagian dari nama barang."""
    kata = kata.lower()
    return [p for p in data if kata in p["nama_barang"].lower()]


def sudah_terurut(data):
    """Prasyarat Binary Search: resi_id harus naik."""
    return all(data[i]["resi_id"] <= data[i + 1]["resi_id"] for i in range(len(data) - 1))


def binary_search(data, resi):
    """Bagi dua rentang pencarian. Mengembalikan (indeks, jumlah langkah)."""
    kiri, kanan, langkah = 0, len(data) - 1, 0
    while kiri <= kanan:
        langkah += 1
        tengah = (kiri + kanan) // 2
        if data[tengah]["resi_id"] == resi:
            return tengah, langkah
        if data[tengah]["resi_id"] < resi:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return -1, langkah

# MODUL 5 - GRAF GUDANG (Adjacency List, BFS, DFS)
NAMA_ZONA = {
    "A": "Dock Penerimaan", "B": "Zona Sortir Cepat", "C": "Rak Aisle 1 (Elektronik)",
    "D": "Rak Aisle 2 (Fashion/Pangan)", "E": "Zona Cold Storage",
    "F": "Area Pengepakan", "G": "Dock Pengiriman",
}
LORONG = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("B", "E"),
          ("C", "D"), ("D", "F"), ("E", "F"), ("F", "G")]


def bangun_graf():
    """Adjacency list tak berarah: {zona: [tetangga, ...]}."""
    graf = {z: [] for z in NAMA_ZONA}
    for u, v in LORONG:
        graf[u].append(v)
        graf[v].append(u)
    return graf


def zona_dari_rak(rak):
    """RETUR -> B, R-1xx -> C, R-2xx -> D, R-3xx -> E."""
    if rak == "RETUR":
        return "B"
    return {"1": "C", "2": "D", "3": "E"}.get(rak[2:3])


def bfs(graf, awal, tujuan):
    """BFS dengan Queue. Mengembalikan jalur terpendek (list) atau None."""
    antrian = deque([awal])
    induk = {awal: None}                   # sekaligus penanda 'sudah dikunjungi'
    while antrian:
        u = antrian.popleft()
        if u == tujuan:
            break
        for v in graf[u]:
            if v not in induk:
                induk[v] = u
                antrian.append(v)
    if tujuan not in induk:
        return None
    jalur, node = [], tujuan               # rekonstruksi mundur lewat 'induk'
    while node is not None:
        jalur.append(node)
        node = induk[node]
    return jalur[::-1]


def dfs(graf, u, dikunjungi, urutan):
    """DFS rekursif: masuk sedalam mungkin, lalu mundur (backtrack)."""
    dikunjungi.add(u)
    urutan.append(u)
    for v in graf[u]:
        if v not in dikunjungi:
            dfs(graf, v, dikunjungi, urutan)

# MODUL 1 - REGISTRASI PAKET
ZONA_RAK = {"Elektronik": "1", "Peralatan": "1", "Fashion": "2",
            "Pangan": "2", "Kosmetik": "3", "Kesehatan": "3"}


def hitung_rak(kode, kategori):
    """Hashing kode barang -> nomor rak. Contoh: Elektronik + slot 0 -> R-101."""
    return f"R-{ZONA_RAK[kategori]}{hash_function(kode) + 1:02d}"


def input_pilihan(pesan, pilihan):
    while True:
        isi = input(pesan).strip().capitalize()
        if isi in pilihan:
            return isi
        print(f"  [!] Pilih salah satu: {', '.join(pilihan)}")


def tanggal_valid(teks):
    if len(teks) != 10:
        return False
    try:
        datetime.strptime(teks, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def registrasi_paket(inventaris, tabel):
    print("\n--- REGISTRASI PAKET BARU ---")
    kondisi = input_pilihan("Kondisi fisik (Baik/Rusak): ", ["Baik", "Rusak"])
    if kondisi == "Rusak":
        print("  [!] Paket RUSAK -> ditolak dari rak reguler, dialihkan ke RETUR.")

    nama = ""
    while not nama:
        nama = input("Nama barang  : ").strip()
        if not nama:
            print("  [!] Nama tidak boleh kosong.")
    kategori = input_pilihan(f"Kategori ({'/'.join(KATEGORI)}): ", KATEGORI)

    while True:
        try:
            berat = float(input("Berat (kg)   : ").replace(",", "."))
            if berat > 0:
                break
            print("  [!] Berat harus lebih dari 0.")
        except ValueError:
            print("  [!] Berat harus berupa angka.")

    while True:
        expired = input("Expired (YYYY-MM-DD): ").strip()
        if tanggal_valid(expired):
            break
        print("  [!] Format tanggal salah / tanggal tidak ada.")

    resi_ada = {p["resi_id"] for p in inventaris}     # resi 5 digit unik
    resi = random.randint(10000, 99999)
    while resi in resi_ada:
        resi = random.randint(10000, 99999)

    nomor = len(inventaris) + 1                       # kode barang unik
    while tabel.search(f"PKG-{nomor:02d}"):
        nomor += 1
    kode = f"PKG-{nomor:02d}"

    rak = "RETUR" if kondisi == "Rusak" else hitung_rak(kode, kategori)
    paket = {"resi_id": resi, "kode_barang": kode, "nama_barang": nama,
             "kategori": kategori, "berat_kg": berat, "expired_date": expired,
             "kondisi": kondisi, "rak_tujuan": rak}
    inventaris.append(paket)
    tabel.insert(kode, paket)

    print("\n+----------------- LABEL RESI -----------------+")
    print(f"  Resi : {resi}      Kode : {kode}")
    print(f"  Nama : {nama}")
    print(f"  Rak  : {rak} (Zona {zona_dari_rak(rak)})   Berat: {berat} kg")
    print("+----------------------------------------------+")

# DATA & TAMPILAN
def muat_csv(path):
    """Baca CSV -> (list paket, hash table)."""
    inventaris, tabel = [], CustomHashTable()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for baris in csv.DictReader(f):
            baris["resi_id"] = int(baris["resi_id"])
            baris["berat_kg"] = float(baris["berat_kg"])
            inventaris.append(baris)
            tabel.insert(baris["kode_barang"], baris)
    return inventaris, tabel


def tampilkan(data, limit=10):
    print(f"\n{'No':>3} {'Resi':>5} {'Kode':<7} {'Nama Barang':<34} {'Kategori':<10} "
          f"{'Berat':>5} {'Expired':<10} {'Rak':<6}")
    print("-" * 92)
    for i, p in enumerate(data[:limit], 1):
        print(f"{i:>3} {p['resi_id']:>5} {p['kode_barang']:<7} {p['nama_barang'][:34]:<34} "
              f"{p['kategori']:<10} {p['berat_kg']:>5.2f} {p['expired_date']:<10} {p['rak_tujuan']:<6}")
    if len(data) > limit:
        print(f"... menampilkan {limit} dari {len(data)} data")

# MENU
def menu_hash(tabel, inventaris):
    print("\n1. Tampilkan bucket  2. Cari kode barang  3. Hapus kode barang")
    pilih = input("Pilih [1-3]: ").strip()
    if pilih == "1":
        tabel.display_table()
    elif pilih == "2":
        kode = input("Kode barang (mis. PKG-05): ").strip().upper()
        p = tabel.search(kode)
        if p:
            print(f"Slot hash: {hash_function(kode)} | {p['nama_barang']} | Rak: {p['rak_tujuan']}")
        else:
            print("Kode tidak ditemukan.")
    elif pilih == "3":
        kode = input("Kode barang yang dihapus: ").strip().upper()
        p = tabel.search(kode)
        if p and tabel.delete(kode):
            inventaris.remove(p)
            print(f"{kode} dihapus. Sisa item: {tabel.count}")
        else:
            print("Kode tidak ditemukan.")


def menu_sorting(inventaris):
    print("\n1. Bubble Sort (berat)  2. Selection Sort (expired, Pangan/Kesehatan)  3. Quick Sort (resi)")
    pilih = input("Pilih [1-3]: ").strip()
    if pilih == "1":
        salinan = list(inventaris)
        bubble_sort(salinan, itemgetter("berat_kg"))
        print("\nBUBBLE SORT - berat paket ringan -> berat")
        tampilkan(salinan)
    elif pilih == "2":
        salinan = [p for p in inventaris if p["kategori"] in ("Pangan", "Kesehatan")]
        selection_sort(salinan, itemgetter("expired_date"))
        print("\nSELECTION SORT - kedaluwarsa terdekat dahulu (FEFO)")
        tampilkan(salinan)
    elif pilih == "3":
        salinan = list(inventaris)
        quick_sort(salinan, itemgetter("resi_id"))
        print("\nQUICK SORT - Tracking ID kecil -> besar")
        tampilkan(salinan)


def menu_searching(inventaris):
    print("\n1. Linear Search (nama barang)  2. Binary Search (Tracking ID)")
    pilih = input("Pilih [1-2]: ").strip()
    if pilih == "1":
        kata = input("Kata kunci nama barang: ").strip()
        hasil = linear_search(inventaris, kata)
        print(f"Ditemukan {len(hasil)} paket (memeriksa {len(inventaris)} data).")
        tampilkan(hasil)
    elif pilih == "2":
        if not sudah_terurut(inventaris):
            print("[i] Data belum terurut -> Quick Sort dijalankan dulu.")
            quick_sort(inventaris, itemgetter("resi_id"))
        else:
            print("[i] Data sudah terurut berdasarkan Tracking ID.")
        try:
            resi = int(input("Tracking ID (5 digit): "))
        except ValueError:
            print("Tracking ID harus angka.")
            return
        idx, langkah = binary_search(inventaris, resi)
        if idx == -1:
            print(f"Tidak ditemukan ({langkah} langkah).")
        else:
            print(f"Ditemukan pada indeks {idx} ({langkah} langkah).")
            tampilkan([inventaris[idx]])


def pilih_tujuan(graf, tabel):
    """Terima kode zona (A-G), kode rak (R-301/RETUR), atau kode barang (PKG-xx)."""
    teks = input("Tujuan (zona A-G / rak R-xxx / kode PKG-xx): ").strip().upper()
    if teks in graf:
        return teks
    if teks == "RETUR" or teks.startswith("R-"):
        return zona_dari_rak(teks)
    p = tabel.search(teks)
    return zona_dari_rak(p["rak_tujuan"]) if p else None


def menu_bfs(graf, tabel):
    tujuan = pilih_tujuan(graf, tabel)
    if tujuan is None:
        print("Tujuan tidak dikenali.")
        return
    jalur = bfs(graf, "A", tujuan)
    print("\nRute terpendek :", " -> ".join(jalur))
    print("Nama zona      :", " -> ".join(NAMA_ZONA[z] for z in jalur))
    print("Jumlah lompatan:", len(jalur) - 1)


def menu_dfs(graf):
    dikunjungi, urutan = set(), []
    dfs(graf, "A", dikunjungi, urutan)
    print("\nUrutan patroli DFS:", " -> ".join(urutan))
    for z in urutan:
        print(f"  {z} = {NAMA_ZONA[z]}")
    terisolasi = [z for z in graf if z not in dikunjungi]
    print("Zona terisolasi   :", ", ".join(terisolasi) if terisolasi
          else "TIDAK ADA (semua zona terhubung)")


# MODUL 6 - UJI KINERJA EMPIRIS
TEORI = [  # (algoritma, best, average, worst, ruang)
    ("Bubble Sort",     "O(n)",       "O(n^2)",     "O(n^2)", "O(1)"),
    ("Selection Sort",  "O(n^2)",     "O(n^2)",     "O(n^2)", "O(1)"),
    ("Quick Sort",      "O(n log n)", "O(n log n)", "O(n^2)", "O(log n)"),
    ("Linear Search",   "O(1)",       "O(n)",       "O(n)",   "O(1)"),
    ("Binary Search",   "O(1)",       "O(log n)",   "O(log n)", "O(1)"),
    ("Hash Table",      "O(1)",       "O(1)",       "O(n)",   "O(n)"),
    ("BFS",             "O(V+E)",     "O(V+E)",     "O(V+E)", "O(V)"),
    ("DFS",             "O(V+E)",     "O(V+E)",     "O(V+E)", "O(V)"),
]


def buat_data_acak(n):
    resi = random.sample(range(10000, 100000), n)
    return [{"resi_id": r, "kode_barang": f"PKG-{i + 1}",
             "nama_barang": f"Barang {random.randint(1, 10**6)}", "kategori": "Pangan",
             "berat_kg": round(random.uniform(0.05, 10), 2),
             "expired_date": f"{random.randint(2025, 2030)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
             "kondisi": "Baik", "rak_tujuan": "R-201"} for i, r in enumerate(resi)]


def buat_graf_acak(n):
    """Graf terhubung dengan n simpul dan sekitar 2n sisi."""
    graf = {i: [] for i in range(n)}
    pasangan = [(i, random.randrange(i)) for i in range(1, n)]            # pohon perentang
    pasangan += [(random.randrange(n), random.randrange(n)) for _ in range(n)]
    for u, v in pasangan:
        if u != v:
            graf[u].append(v)
            graf[v].append(u)
    return graf


def bilangan_prima_berikut(n):
    while True:
        if n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1)):
            return n
        n += 1


def ukur_ms(fungsi, ulang=1):
    """Rata-rata waktu eksekusi dalam milidetik."""
    awal = time.perf_counter()
    for _ in range(ulang):
        fungsi()
    return (time.perf_counter() - awal) / ulang * 1000


def uji_kinerja():
    random.seed(42)
    ukuran = [500, 1000, 2000, 4000]
    bentuk = {                                       # pertumbuhan teoretis f(n)
        "O(1)": lambda n: 1,
        "O(log n)": lambda n: n.bit_length(),
        "O(n)": lambda n: n,
        "O(n log n)": lambda n: n * n.bit_length(),
        "O(n^2)": lambda n: n * n,
    }
    # (nama, orde rata-rata yang diuji) -> daftar waktu per ukuran
    uji = [("Bubble Sort", "O(n^2)"), ("Selection Sort", "O(n^2)"),
           ("Quick Sort", "O(n log n)"), ("Linear Search*", "O(n)"),
           ("Binary Search", "O(log n)"), ("Hash Table M=13", "O(n)"),
           ("Hash Table M~n", "O(1)"), ("BFS (V+E)", "O(n)"), ("DFS (V+E)", "O(n)")]
    waktu = {nama: [] for nama, _ in uji}

    print("\nMenjalankan benchmark (data acak, harap tunggu beberapa detik)...")
    for n in ukuran:
        data = buat_data_acak(n)
        kunci = [p["kode_barang"] for p in random.sample(data, 200)]
        resi = [p["resi_id"] for p in random.sample(data, 200)]
        terurut = list(data)
        quick_sort(terurut, itemgetter("resi_id"))
        tabel13, tabel_n = CustomHashTable(M), CustomHashTable(bilangan_prima_berikut(n))
        for p in data:
            tabel13.insert(p["kode_barang"], p)
            tabel_n.insert(p["kode_barang"], p)
        graf = buat_graf_acak(n)

        waktu["Bubble Sort"].append(ukur_ms(lambda: bubble_sort(list(data), itemgetter("berat_kg"))))
        waktu["Selection Sort"].append(ukur_ms(lambda: selection_sort(list(data), itemgetter("expired_date"))))
        waktu["Quick Sort"].append(ukur_ms(lambda: quick_sort(list(data), itemgetter("resi_id")), 3))
        waktu["Linear Search*"].append(ukur_ms(lambda: linear_search(data, "tidak-ada"), 20))
        waktu["Binary Search"].append(ukur_ms(lambda: [binary_search(terurut, r) for r in resi], 20) / 200)
        waktu["Hash Table M=13"].append(ukur_ms(lambda: [tabel13.search(k) for k in kunci], 10) / 200)
        waktu["Hash Table M~n"].append(ukur_ms(lambda: [tabel_n.search(k) for k in kunci], 10) / 200)
        waktu["BFS (V+E)"].append(ukur_ms(lambda: bfs(graf, 0, -1), 10))
        waktu["DFS (V+E)"].append(ukur_ms(lambda: dfs(graf, 0, set(), []), 10))

    print("\n=== A. KOMPLEKSITAS TEORETIS (Big-O) ===")
    print(f"{'Algoritma':<16}{'Best':<12}{'Average':<12}{'Worst':<10}{'Space':<10}")
    print("-" * 60)
    for baris in TEORI:
        print(f"{baris[0]:<16}{baris[1]:<12}{baris[2]:<12}{baris[3]:<10}{baris[4]:<10}")

    print("\n=== B. HASIL PENGUKURAN (milidetik, rata-rata) ===")
    kepala = f"{'Algoritma':<17}" + "".join(f"{'n=' + str(n):>10}" for n in ukuran)
    print(kepala + f"{'Rasio':>8}{'Prediksi':>10}  {'Orde':<11}{'Hasil'}")
    print("-" * 88)
    for nama, orde in uji:
        t = waktu[nama]
        rasio = t[-1] / t[0]
        prediksi = bentuk[orde](ukuran[-1]) / bentuk[orde](ukuran[0])
        cocok = "SESUAI" if 0.5 <= rasio / prediksi <= 2.5 else "MENYIMPANG"
        print(f"{nama:<17}" + "".join(f"{x:>10.4f}" for x in t)
              + f"{rasio:>8.1f}{prediksi:>10.1f}  {orde:<11}{cocok}")
    print("-" * 88)
    print(f"Rasio = waktu(n={ukuran[-1]}) / waktu(n={ukuran[0]}); data bertambah {ukuran[-1] // ukuran[0]}x.")
    print("Prediksi = pertumbuhan menurut Big-O. *Linear Search diuji pada kasus terburuk (tidak ketemu).")
    print("Hash Table M=13 : ukuran tabel tetap -> rantai makin panjang -> terukur O(n) (degradasi).")
    print("Hash Table M~n  : ukuran tabel ikut membesar -> rantai pendek -> O(1).")

# PROGRAM UTAMA
def main():
    inventaris, tabel = [], CustomHashTable()
    graf = bangun_graf()
    if os.path.exists(NAMA_CSV):
        inventaris, tabel = muat_csv(NAMA_CSV)
        print(f"[i] {len(inventaris)} data dimuat dari {NAMA_CSV}")

    while True:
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
        pilih = input("Pilih Menu [0-8]: ").strip()

        if pilih == "1":
            registrasi_paket(inventaris, tabel)
        elif pilih == "2":
            menu_hash(tabel, inventaris)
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
            aksi = input("1. Muat CSV  2. Kosongkan data: ").strip()
            if aksi == "1":
                path = input(f"Nama file [{NAMA_CSV}]: ").strip() or NAMA_CSV
                try:
                    inventaris, tabel = muat_csv(path)
                    print(f"[i] {len(inventaris)} data dimuat.")
                except (OSError, KeyError, ValueError) as e:
                    print(f"[!] Gagal memuat: {e}")
            elif aksi == "2":
                inventaris, tabel = [], CustomHashTable()
                print("[i] Data dikosongkan.")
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