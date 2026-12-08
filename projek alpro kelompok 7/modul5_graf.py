"""
MODUL 5: NAVIGASI LORONG GUDANG & PERUTEAN (GRAF, BFS & DFS)
------------------------------------------------------------
Memodelkan denah gudang ke dalam struktur Graf (Adjacency List), lalu:
1. BFS (Breadth-First Search) : Menemukan jalur terpendek dari Dock Penerimaan (A)
                                ke zona tujuan dengan jumlah lompatan paling sedikit.
2. DFS (Depth-First Search)   : Melakukan patroli inspeksi seluruh lorong gudang dan
                                memeriksa apakah ada zona yang terisolasi.
"""
from collections import deque

# Daftar nama zona gudang (simpul/node pada graf)
NAMA_ZONA = {
    "A": "Dock Penerimaan",
    "B": "Zona Sortir Cepat",
    "C": "Rak Aisle 1 (Elektronik)",
    "D": "Rak Aisle 2 (Fashion/Pangan)",
    "E": "Zona Cold Storage",
    "F": "Area Pengepakan",
    "G": "Dock Pengiriman",
}

# Daftar lorong penghubung dua arah (sisi/edge tak berarah)
LORONG = [
    ("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("B", "E"),
    ("C", "D"), ("D", "F"), ("E", "F"), ("F", "G"),
]


def bangun_graf():
    """Membentuk Adjacency List tak berarah: {zona: [daftar_tetangga]}."""
    graf = {}
    for zona in NAMA_ZONA:
        graf[zona] = []

    for asal, tujuan in LORONG:
        graf[asal].append(tujuan)
        graf[tujuan].append(asal)

    return graf


def zona_dari_rak(rak):
    """
    Mengubah kode rak menjadi kode zona gudang:
    RETUR -> B, R-1xx -> C, R-2xx -> D, R-3xx -> E.
    """
    if rak == "RETUR":
        return "B"
    if rak.startswith("R-") and len(rak) >= 3:
        awalan_angka = rak[2]
        peta_zona = {"1": "C", "2": "D", "3": "E"}
        return peta_zona.get(awalan_angka)
    return None


def bfs(graf, awal, tujuan):
    """
    Breadth-First Search menggunakan antrean (Queue).
    Menjamin rute terpendek (jumlah lorong paling sedikit) pada graf tanpa bobot.
    """
    antrian = deque([awal])
    induk = {awal: None}  # Mencatat simpul asal agar rute bisa disusun ulang

    while antrian:
        sekarang = antrian.popleft()
        if sekarang == tujuan:
            break
        for tetangga in graf[sekarang]:
            if tetangga not in induk:
                induk[tetangga] = sekarang
                antrian.append(tetangga)

    if tujuan not in induk:
        return None

    # Menyusun ulang jalur dari tujuan mundur ke awal, lalu membaliknya
    jalur = []
    simpul = tujuan
    while simpul is not None:
        jalur.append(simpul)
        simpul = induk[simpul]
    jalur.reverse()
    return jalur


def dfs(graf, simpul, dikunjungi, urutan):
    """
    Depth-First Search secara rekursif: masuk ke lorong sedalam mungkin,
    lalu mundur (backtrack) untuk memeriksa cabang lain.
    """
    dikunjungi.add(simpul)
    urutan.append(simpul)

    for tetangga in graf[simpul]:
        if tetangga not in dikunjungi:
            dfs(graf, tetangga, dikunjungi, urutan)


def pilih_tujuan(graf, tabel):
    """Menerima input tujuan berupa kode zona (A-G), kode rak (R-xxx/RETUR), atau kode barang (PKG-xx)."""
    teks = input("Tujuan (zona A-G / rak R-xxx / kode PKG-xx): ").strip().upper()

    if teks in graf:
        return teks

    if teks == "RETUR" or teks.startswith("R-"):
        return zona_dari_rak(teks)

    paket = tabel.search(teks)
    if paket is not None:
        return zona_dari_rak(paket["rak_tujuan"])

    return None


def menu_bfs(graf, tabel):
    """Menampilkan peta zona dan mencari rute terpendek AGV dari Dock A ke tujuan."""
    print("\n--- NAVIGASI JALUR TERPENDEK AGV (BFS) ---")
    for kode, nama in NAMA_ZONA.items():
        print(f"  {kode} = {nama}")

    tujuan = pilih_tujuan(graf, tabel)
    if tujuan is None:
        print("[!] Tujuan tidak dikenali.")
        return

    jalur = bfs(graf, "A", tujuan)
    if jalur is None:
        print("[!] Zona tujuan tidak dapat dijangkau dari Dock Penerimaan (A).")
        return

    print("\nRute terpendek :", " -> ".join(jalur))
    print("Nama zona      :", " -> ".join(NAMA_ZONA[z] for z in jalur))
    print("Jumlah lompatan:", len(jalur) - 1)


def menu_dfs(graf):
    """Menjalankan tur patroli menyeluruh (DFS) dan mengecek zona terisolasi."""
    print("\n--- TUR PATROLI INSPEKSI LORONG (DFS) ---")
    dikunjungi = set()
    urutan = []
    dfs(graf, "A", dikunjungi, urutan)

    print("Urutan patroli DFS:", " -> ".join(urutan))
    for zona in urutan:
        print(f"  {zona} = {NAMA_ZONA[zona]}")

    terisolasi = [z for z in graf if z not in dikunjungi]
    if terisolasi:
        print("Zona terisolasi   :", ", ".join(terisolasi))
    else:
        print("Zona terisolasi   : TIDAK ADA (semua zona terhubung)")
