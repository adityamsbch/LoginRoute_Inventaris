# LogiRoute Engine — SmartLogistics Hub v1.0

Prototipe sistem gudang berbasis **Command-Line Interface (CLI)** untuk UAS
**Algoritma dan Pemrograman** — Program Studi Informatika, Universitas Jambi.

Program mengintegrasikan enam modul pada panduan proyek: registrasi paket, Hash Table buatan sendiri,
sorting, searching, graf gudang (BFS & DFS), dan uji kinerja empiris. Data uji adalah
`data_paket_gudang.csv` (100 paket) yang diberikan dosen.

> Hanya memakai **pustaka standar Python 3** (`csv`, `random`, `time`, `datetime`, `collections`).
> Tidak ada yang perlu di-install.

---

## 1. Cara Menjalankan

```bash
cd logiroute_engine
python main.py          # atau: python3 main.py
```

Syarat: Python 3.8+ dan `data_paket_gudang.csv` berada di folder yang sama dengan `main.py`.
Data dimuat otomatis saat program mulai; menu **8** memuat ulang (reset) data dari CSV.

---

## 2. Struktur File dan Tanggung Jawabnya

Program dibagi menjadi `main.py` dan enam modul sesuai tugasnya. `main.py` memuat data, menampilkan menu,
membaca pilihan pengguna, lalu meneruskan pekerjaan ke modul terkait.

```
logiroute_engine/
├── main.py                 # OTAK PROGRAM - menu CLI (0-8) & pengatur alur
├── modul1_registrasi.py    # Validasi, registrasi, dan label paket
├── modul2_hash_table.py    # Hash Table, CSV inventaris, dan tampilan paket
├── modul3_sorting.py       # Bubble Sort, Selection Sort, dan Quick Sort
├── modul4_searching.py     # Linear Search dan Binary Search
├── modul5_graf.py          # Graf gudang, BFS, dan DFS
├── modul6_analisis.py      # Kompleksitas dan benchmark
├── operasi.py              # Nama operasi lama yang diarahkan ke modul aktif
├── data_paket_gudang.csv   # Data inventaris dari dosen (100 paket)
└── README.md
```

| File | Isi (fungsi / kelas) | Modul & tugas pada panduan |
|---|---|---|
| `main.py` | `main()`, menu utama, dan kelola CSV | Pengatur alur CLI |
| `modul1_registrasi.py` | Validasi input, pembuatan ID, penentuan rak, dan registrasi | Modul 1 |
| `modul2_hash_table.py` | `CustomHashTable`, `hash_function()`, `muat_csv()`, `simpan_csv()`, `tampilkan_paket()` | Modul 2 dan dukungan data inventaris |
| `modul3_sorting.py` | `bubble_sort()`, `selection_sort()`, `quick_sort()`, `menu_sorting()` | Modul 3 |
| `modul4_searching.py` | `linear_search()`, `binary_search()`, `menu_searching()` | Modul 4 |
| `modul5_graf.py` | Graf gudang, `bfs()`, `dfs()`, pemetaan zona, menu navigasi | Modul 5 |
| `modul6_analisis.py` | Tabel Big-O dan `uji_kinerja()` | Modul 6 |
| `operasi.py` | Alias kompatibilitas untuk registrasi dan benchmark aktif | Kompatibilitas |

Alur impor utama satu arah (tanpa siklus):

```
main.py ──► modul1_registrasi.py ──► modul2_hash_table.py
   ├──────► modul2_hash_table.py
   ├──────► modul3_sorting.py ─────► modul2_hash_table.py
   ├──────► modul4_searching.py ───► modul2_hash_table.py
   ├──────► modul5_graf.py
   └──────► modul6_analisis.py ────► modul2-5
```

Algoritma sorting, searching, BFS, dan DFS dikelola langsung oleh modul masing-masing. File data dan algoritma
terpisah dari rancangan awal tidak lagi menjadi sumber implementasi kedua.

---

## 3. Menu Program

```
========================================================
     LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0
========================================================
1. Registrasi Paket Baru (Modul 1: Validasi & Intake)
2. Tampilkan Status Custom Hash Table (Modul 2)
3. Menu Sorting Inventaris (Modul 3)
4. Menu Pencarian Paket (Modul 4)
5. Navigasi Jalur Terpendek AGV - BFS (Modul 5)
6. Tur Patroli Inspeksi Lorong - DFS (Modul 5)
7. Jalankan Uji Kinerja Empiris Runtime (Modul 6)
8. Muat Data Sampel CSV / Reset Data
0. Keluar dari Sistem
========================================================
```

---

## 4. Data Inventaris (`data_paket_gudang.csv`)

Kolom sesuai skema entitas pada panduan:

| Kolom | Tipe | Keterangan |
|---|---|---|
| `resi_id` | Integer (5 digit, unik) | Kunci Quick Sort & Binary Search |
| `kode_barang` | String (`PKG-01` … `PKG-100`) | Kunci Hash Table |
| `nama_barang` | String | Kunci Linear Search |
| `kategori` | String | Elektronik, Pangan, Fashion, Kosmetik, Kesehatan, Peralatan |
| `berat_kg` | Float | Kunci Bubble Sort (0,04 – 5,05 kg) |
| `expired_date` | String `YYYY-MM-DD` | Kunci Selection Sort |
| `kondisi` | `Baik` / `Rusak` | Status fisik saat inspeksi |
| `rak_tujuan` | String | `R-1xx`, `R-2xx`, `R-3xx`, atau `RETUR` |

**Ringkasan isi data**

- **100 paket**, 100 `resi_id` unik, 100 `kode_barang` unik, 41 nilai rak berbeda.
- Kategori: Elektronik 30 · Pangan 25 · Fashion 19 · Kosmetik 12 · Kesehatan 12 · Peralatan 2.
- Kondisi: **92 Baik**, **8 Rusak** (PKG-04, 08, 16, 35, 44, 51, 63, 70). Semua paket rusak berada di rak `RETUR`, dan semua paket di `RETUR` berstatus rusak.
- Sebaran zona hasil pemetaan rak → zona: **Zona D = 41**, **Zona C = 29**, **Zona E = 22**, **Zona B (RETUR) = 8**.
  Zona C berisi Elektronik dan Peralatan, Zona D berisi Pangan dan Fashion, Zona E berisi Kosmetik dan Kesehatan.
- Sasaran Selection Sort (Pangan + Kesehatan, kondisi Baik): **32 paket**; paling cepat kedaluwarsa
  *Nugget Ayam Crispy Frozen Pack 500g* (2025-04-05).

**Pemetaan rak → zona** (`zona_dari_rak` di `modul5_graf.py`)

| Rak | Zona | Keterangan |
|---|---|---|
| `R-1xx` | C | Aisle 1 — Elektronik |
| `R-2xx` | D | Aisle 2 — Fashion & Pangan |
| `R-3xx` | E | Cold Storage / Obat / Kosmetik |
| `RETUR` | B | Zona Sortir Cepat |

**Catatan terhadap contoh tabel pada panduan.** Tabel contoh di panduan (misalnya resi `10521` untuk PKG-01,
dan PKG-04 di rak `R-102`) hanya ilustrasi. Program memakai nilai pada CSV: PKG-01 berresi `25613`,
dan PKG-04 (monitor, kondisi Rusak) berada di `RETUR`.

---

## 5. Penjelasan Singkat per Modul

### Modul 1 — Registrasi Paket (`modul1_registrasi.py`)
Urutan: periksa kondisi → input atribut → validasi → buat resi → tentukan rak → simpan → cetak label.
Input ditolak (dengan pesan `[DITOLAK]`) bila kondisi bukan Baik/Rusak, ada isian kosong, kode barang sudah ada,
berat bukan angka atau ≤ 0, atau tanggal bukan format `YYYY-MM-DD` yang valid (mis. `2026-13-45`).
Paket **Rusak** tetap dicatat tetapi rak tujuannya dipaksa `RETUR` (Zona B).
Paket yang lolos validasi disimpan ke list, Hash Table, **dan ditambahkan ke baris baru di CSV**.
Rak paket normal = awalan kategori (Elektronik → `R-1`, Kosmetik/Kesehatan → `R-3`, lainnya → `R-2`)
ditambah hasil `hash_function(kode) + 1`.

### Modul 2 — Custom Hash Table (`modul2_hash_table.py`)
- `hash_function(key)`: jumlah nilai ASCII karakter, lalu `% M` dengan **M = 13**.
  Contoh: `PKG-01` = 368, 368 mod 13 = slot 4.
- **Separate Chaining**: tiap slot adalah list `[key, data]`; kunci yang bertabrakan ditambahkan ke rantai yang sama.
- Pada data CSV: 100 item pada 13 slot → **87 tabrakan**, load factor **7,69**,
  rantai terpendek 6 item (slot 3) dan terpanjang 10 item (slot 0 dan 12).
  Kondisi ini disengaja agar tabrakan terlihat jelas di menu 2.

### Modul 3 — Sorting (`modul3_sorting.py`)
| Algoritma | Kunci | Catatan |
|---|---|---|
| Bubble Sort | `berat_kg` naik | berhenti dini bila tidak ada pertukaran |
| Selection Sort | `expired_date` terdekat dulu | FIFO; hanya Pangan & Kesehatan berkondisi Baik |
| Quick Sort rekursif | `resi_id` naik | pivot tengah; list `kiri`/`tengah`/`kanan` |

Semua fungsi bekerja pada salinan sehingga data asli tidak berubah.

### Modul 4 — Searching (`modul4_searching.py`)
- **Linear Search**: pencarian substring pada nama barang, tidak peka huruf besar/kecil. Contoh: `kopi` → *Kopi Arabika Kerinci Single Origin 250g*.
- **Binary Search**: memakai `is_sorted_by_resi()` lebih dulu; jika data belum terurut, otomatis dijalankan `quick_sort_resi()`. Jumlah langkah ditampilkan.

### Modul 5 — Graf Gudang (`modul5_graf.py`)
Zona A–G, 9 lorong tak berarah: `A-B, A-C, B-C, B-D, B-E, C-D, D-F, E-F, F-G`.

```
GRAF = {"A": ["B","C"], "B": ["A","C","D","E"], "C": ["A","B","D"],
        "D": ["B","C","F"], "E": ["B","F"], "F": ["D","E","G"], "G": ["F"]}
```

- **BFS** (Queue) dari A; menerima zona atau kode rak. Hasil dari A: B(1 hop), C(1), D(2: A→B→D), E(2: A→B→E), F(3: A→B→D→F), G(4: A→B→D→F→G).
- **DFS** (rekursif) dari A → urutan `A → B → C → D → F → E → G`; semua zona terhubung sehingga **tidak ada zona terisolasi**.

### Modul 6 — Benchmark (`modul6_analisis.py`)
Menjalankan benchmark pada ukuran 100 (inventaris aktual CSV), 500, 1000, 2000, dan 4000.
Data CSV menjadi titik awal; data simulasi ditambahkan untuk ukuran lebih besar. Tabel
membandingkan rasio waktu ukur dari ukuran awal ke ukuran terbesar dengan prediksi pertumbuhan
Big-O. BFS/DFS memakai graf sintetis terhubung dengan jumlah simpul yang sama pada setiap
ukuran uji. Hash Table tetap memakai M=13, sehingga distribusi kolisi dan overhead dapat
membuat rasio waktu aktual berbeda dari prediksi sederhana O(n).

Contoh bentuk hasil (waktu berbeda antar komputer):

```
Algoritma           n=100     n=500    n=1000    n=2000    n=4000   Rasio  Prediksi  Orde
Bubble Sort            ...       ...       ...       ...       ...     ...       ...  O(n^2)
Selection Sort         ...       ...       ...       ...       ...     ...       ...  O(n^2)
Quick Sort             ...       ...       ...       ...       ...     ...       ...  O(n log n)
Linear Search*         ...       ...       ...       ...       ...     ...       ...  O(n)
Binary Search          ...       ...       ...       ...       ...     ...       ...  O(log n)
Hash Table M=13        ...       ...       ...       ...       ...     ...       ...  O(n)
BFS (V+E)              ...       ...       ...       ...       ...     ...       ...  O(n)
DFS (V+E)              ...       ...       ...       ...       ...     ...       ...  O(n)
```

---

## 6. Kompleksitas Ringkas

| Algoritma | Best | Average | Worst | Ruang |
|---|---|---|---|---|
| Bubble Sort | O(n) | O(n²) | O(n²) | O(1) |
| Selection Sort | O(n²) | O(n²) | O(n²) | O(1) |
| Quick Sort (implementasi ini) | O(n log n) | O(n log n) | O(n²) | O(n) |
| Linear Search | O(1) | O(n) | O(n) | O(1) |
| Binary Search | O(1) | O(log n) | O(log n) | O(1) |
| Hash Table (chaining) | O(1) | O(1 + n/M) | O(n) | O(n + M) |
| BFS / DFS | — | O(V + E) | O(V + E) | O(V) |

---

## 7. Contoh Penggunaan Cepat

1. Menu **2** → lihat distribusi slot dan 87 tabrakan.
2. Menu **3 → 2** → daftar Pangan/Kesehatan dari yang paling cepat kedaluwarsa.
3. Menu **4 → 2**, masukkan `94829` → Binary Search resi (data otomatis diurutkan dulu).
4. Menu **5**, masukkan `R-301` → rute `A -> B -> E`, 2 lompatan.
5. Menu **6** → patroli DFS dan pemeriksaan zona terisolasi.
6. Menu **1** → registrasi paket baru; coba berat `-2` atau tanggal `2026-13-45` untuk melihat validasi.

## 8. Catatan dan Batasan

- **Setiap paket baru disimpan ke `data_paket_gudang.csv`** melalui fungsi `simpan_csv()` pada modul 2, sehingga data tetap ada setelah program ditutup dan ikut termuat saat menu 8 atau saat program dijalankan lagi. Paket yang ditolak validasi tidak disimpan. Salin CSV asli dosen sebelum mencoba registrasi bila Anda ingin menjaga data aslinya.
- Banyak paket Pangan/Kesehatan pada CSV memiliki tanggal kedaluwarsa yang sudah lewat
  (28 dari 32 sasaran Selection Sort per 7 Desember 2026). Program tetap mengurutkannya
  karena panduan hanya meminta urutan terdekat, bukan menyaring yang sudah kedaluwarsa.
- Quick Sort memakai list baru pada setiap rekursi (sederhana, tetapi memakai memori O(n));
  versi in-place akan memakai O(log n).
- Ukuran Hash Table tetap (M = 13) dan tidak di-resize, sehingga rantai memanjang bila data bertambah.
