# LogiRoute Engine — SmartLogistics Hub v1.0

Prototipe sistem manajemen gudang berbasis *Command-Line Interface* (CLI) untuk Proyek UAS Mata Kuliah **Algoritma dan Pemrograman (INF102) / 3 SKS**.  
Program ditulis dalam Python murni (tanpa pustaka eksternal) dan disusun secara modular agar setiap fungsi mudah dipahami, diuji, dan ditelusuri (*code walkthrough*).

---

## Cara Menjalankan Program

1. Pastikan **Python 3** sudah terpasang (`python --version`).
2. Buka terminal di folder proyek `projek alpro kelompok 7`.
3. Jalankan program utama:
   ```bash
   python main.py
   ```
4. Saat dijalankan, program otomatis memuat data awal dari `data_paket_gudang.csv` jika berkas tersedia di folder yang sama.

---

## Struktur Berkas & Pemetaan Modul

| Berkas | Modul Panduan | Fungsi Utama |
| :--- | :--- | :--- |
| `main.py` | Program Utama CLI | Menampilkan menu utama (`0–8`), memuat CSV awal, dan memanggil tiap modul. |
| `data_gudang.py` | Utilitas Data | Membaca CSV (`muat_csv`), menyimpan CSV (`simpan_csv`), dan mencetak tabel (`tampilkan_paket`). |
| `modul1_registrasi.py` | **Modul 1 (15%)** | Penerimaan paket baru, validasi input, pembuatan resi/kode unik, pemetaan rak, dan cetak label resi. |
| `modul2_hash_table.py` | **Modul 2 (15%)** | `CustomHashTable` dengan *Polynomial Rolling Hash* (`M = 13`) dan *Separate Chaining*. |
| `modul3_sorting.py` | **Modul 3 (15%)** | Pengurutan inventaris menggunakan `bubble_sort`, `selection_sort`, dan `quick_sort`. |
| `modul4_searching.py` | **Modul 4 (15%)** | Pencarian paket menggunakan `linear_search` dan `binary_search` (dengan cek terurut). |
| `modul5_graf.py` | **Modul 5 (20%)** | Pemodelan graf gudang (*Adjacency List*), rute terpendek `bfs`, dan patroli `dfs`. |
| `modul6_analisis.py` | **Modul 6 (20%)** | Tabel kompleksitas teoretis Big-O dan pengujian kinerja empiris (`uji_kinerja`). |
| `data_paket_gudang.csv` | Basis Data Awal | Data inventaris paket (8 kolom, 101 data sampel). |

---

## Ringkasan Spesifikasi Tiap Modul

### Modul 1 — Alur Penerimaan Paket (`modul1_registrasi.py`)
- Memeriksa kondisi fisik (`Baik` atau `Rusak`). Paket `Rusak` dialihkan ke rak `RETUR` (Zona `B`).
- Memvalidasi atribut paket: nama tidak kosong, kategori sah (`Elektronik`, `Pangan`, `Fashion`, `Kosmetik`, `Kesehatan`, `Peralatan`), `berat_kg > 0`, dan `expired_date` berformat `YYYY-MM-DD`.
- Menghasilkan `resi_id` acak 5 digit unik dan `kode_barang` unik (`PKG-xx`).
- Menentukan rak tujuan dari kategori + `hash_function(kode_barang)` (contoh: `R-101`).
- Menyimpan ke list `inventaris`, `CustomHashTable`, dan CSV (otomatis *rollback* jika gagal menulis CSV).

### Modul 2 — Custom Hash Table (`modul2_hash_table.py`)
- Fungsi hash mandiri: `h = (h * 31 + ord(karakter)) % ukuran` dengan `ukuran = 13` (bilangan prima).
- Penanganan kolisi menggunakan **Separate Chaining** (setiap slot berupa list `[key, data]`).
- Operasi: `insert(key, data)`, `search(key)`, `delete(key)`, dan `display_table()` (menampilkan seluruh slot, tanda kolisi, jumlah item, dan rantai terpanjang).

### Modul 3 — Pengurutan Inventaris (`modul3_sorting.py`)
- **Bubble Sort** (`berat_kg`): mengurutkan dari ringan ke berat dengan *early exit* jika tidak ada pertukaran.
- **Selection Sort** (`expired_date`): mengurutkan kategori `Pangan` dan `Kesehatan` dari kedaluwarsa terdekat (*FEFO*).
- **Quick Sort Rekursif** (`resi_id`): *Divide & Conquer* dengan pivot elemen tengah dari kecil ke besar.

### Modul 4 — Pencarian Paket (`modul4_searching.py`)
- **Linear Search**: mencari potongan kata (*substring*, tidak peka huruf besar/kecil) pada `nama_barang`.
- **Binary Search**: mencari `resi_id` dengan prasyarat wajib terurut (`sudah_terurut`). Jika belum terurut, program otomatis menjalankan `quick_sort` terlebih dahulu dan menampilkan jumlah langkah pencarian.

### Modul 5 — Graf Gudang, BFS & DFS (`modul5_graf.py`)
- Denah gudang dimodelkan sebagai graf tak berarah (*Adjacency List*) dengan 7 zona (`A–G`) dan 9 lorong penghubung:
  - `A`: Dock Penerimaan | `B`: Zona Sortir Cepat (`RETUR`) | `C`: Rak Aisle 1 (`R-1xx`) | `D`: Rak Aisle 2 (`R-2xx`) | `E`: Zona Cold Storage (`R-3xx`) | `F`: Area Pengepakan | `G`: Dock Pengiriman.
- **BFS (`bfs`)**: memakai `collections.deque` untuk mencari rute dengan jumlah lompatan (*hop*) tersedikit dari `A` ke tujuan (bisa input kode zona `A–G`, rak `R-xxx`/`RETUR`, atau `PKG-xx`).
- **DFS (`dfs`)**: menelusuri seluruh lorong secara rekursif untuk patroli dan memastikan tidak ada zona yang terisolasi.

### Modul 6 — Analisis Kompleksitas & Benchmark (`modul6_analisis.py`)
- Menampilkan tabel teoretis Big-O (*Best*, *Average*, *Worst*, *Space*) untuk 8 algoritma.
- Mengukur waktu eksekusi nyata (ms) pada ukuran data acak `n = 500, 1000, 2000, 4000`, termasuk perbandingan **Hash Table `M = 13`** (terdegradasi ke `O(n)`) vs **`M ~ n`** (konstan `O(1)`), lalu mencocokkan rasio pertumbuhan dengan prediksi Big-O.

---

## Struktur Menu CLI (`main.py`)

```text
========================================================
     LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0
========================================================
1. Registrasi Paket Baru (Modul 1: Validasi & Intake)
2. Tampilkan Status Custom Hash Table (Modul 2: Bucket & Kolisi)
3. Menu Sorting Inventaris (Modul 3: Bubble, Selection, Quick)
4. Menu Pencarian Paket (Modul 4: Linear & Binary Search)
5. Navigasi Jalur Terpendek AGV - BFS (Modul 5: Rute Optimal)
6. Tur Patroli Inspeksi Lorong - DFS (Modul 5: Penelusuran Penuh)
7. Jalankan Uji Kinerja Empiris Runtime (Modul 6: Benchmark)
8. Muat Data Sampel CSV / Reset Data
0. Keluar dari Sistem
========================================================
```

---

## Skema Data Inventaris (`data_paket_gudang.csv`)

| Kolom | Tipe | Keterangan |
| :--- | :--- | :--- |
| `resi_id` | Integer (5 digit) | Kunci pelacakan utama |
| `kode_barang` | String | Kunci Hash Table (mis. `PKG-01`) |
| `nama_barang` | String | Nama deskriptif barang |
| `kategori` | String | Klasifikasi barang |
| `berat_kg` | Float | Berat paket dalam kilogram |
| `expired_date` | String | Format `YYYY-MM-DD` |
| `kondisi` | String | `Baik` atau `Rusak` |
| `rak_tujuan` | String | Nomor rak (mis. `R-101` atau `RETUR`) |
