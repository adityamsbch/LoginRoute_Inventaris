"""
MODUL 2: STRUKTUR DATA CUSTOM HASH TABLE (Separate Chaining)
-------------------------------------------------------------
Menyimpan dan mencari data paket berdasarkan kode barang (contoh: PKG-01)
dalam waktu rata-rata konstan O(1). Tabrakan data (kolisi) ditangani
dengan metode Separate Chaining, yaitu setiap slot menyimpan sebuah list.
"""

UKURAN_TABEL_DEFAULT = 13  # Bilangan prima agar penyebaran slot lebih merata


def hash_function(key, ukuran=UKURAN_TABEL_DEFAULT):
    """
    Menghitung nomor slot (indeks array) dari sebuah teks key.
    Rumus Polynomial Rolling Hash: h = (h * 31 + kode_ASCII) % ukuran.
    """
    h = 0
    for karakter in str(key):
        h = (h * 31 + ord(karakter)) % ukuran
    return h


class CustomHashTable:
    """Struktur data Hash Table mandiri dengan penanganan kolisi Separate Chaining."""

    def __init__(self, ukuran=UKURAN_TABEL_DEFAULT):
        self.ukuran = ukuran
        # Membuat list kosong di setiap slot (bucket) sebanyak 'ukuran'
        self.tabel = []
        for _ in range(ukuran):
            self.tabel.append([])
        self.count = 0

    def insert(self, key, data):
        """Menyimpan pasangan [key, data] ke slot hash. Jika key sudah ada, data diperbarui."""
        indeks = hash_function(key, self.ukuran)
        slot = self.tabel[indeks]

        for pasangan in slot:
            if pasangan[0] == key:
                pasangan[1] = data  # Perbarui data jika key sama
                return

        slot.append([key, data])
        self.count += 1

    def search(self, key):
        """Mencari data paket berdasarkan key. Mengembalikan data jika ketemu, atau None."""
        indeks = hash_function(key, self.ukuran)
        slot = self.tabel[indeks]

        for k, data in slot:
            if k == key:
                return data
        return None

    def delete(self, key):
        """Menghapus item berdasarkan key. Mengembalikan True jika berhasil, False jika tidak ada."""
        indeks = hash_function(key, self.ukuran)
        slot = self.tabel[indeks]

        for i in range(len(slot)):
            if slot[i][0] == key:
                slot.pop(i)
                self.count -= 1
                return True
        return False

    def display_table(self):
        """Menampilkan isi seluruh slot (bucket), statistik kolisi, dan rantai terpanjang."""
        print(f"\n{'Slot':<6}{'Isi':<5}Daftar Key (Rantai)")
        print("-" * 70)

        slot_terpakai = 0
        rantai_terpanjang = 0

        for i, slot in enumerate(self.tabel):
            jumlah_isi = len(slot)
            if jumlah_isi > 0:
                slot_terpakai += 1
                daftar_key = " -> ".join(k for k, _ in slot)
            else:
                daftar_key = "(kosong)"

            if jumlah_isi > rantai_terpanjang:
                rantai_terpanjang = jumlah_isi

            tanda_kolisi = "  <== KOLISI" if jumlah_isi > 1 else ""
            print(f"[{i:2}]  {jumlah_isi:<5}{daftar_key}{tanda_kolisi}")

        jumlah_kolisi = self.count - slot_terpakai
        print("-" * 70)
        print(
            f"Total item: {self.count} | "
            f"Slot terpakai: {slot_terpakai}/{self.ukuran} | "
            f"Kolisi: {jumlah_kolisi} | "
            f"Rantai terpanjang: {rantai_terpanjang}"
        )


def menu_hash(tabel, inventaris, simpan_csv_fn):
    """Menu interaktif untuk melihat bucket, mencari, dan menghapus paket di Hash Table."""
    print("\n--- MENU CUSTOM HASH TABLE ---")
    print("1. Tampilkan seluruh isi bucket (tabel hash)")
    print("2. Cari paket berdasarkan kode barang")
    print("3. Hapus paket berdasarkan kode barang")
    pilih = input("Pilih [1-3]: ").strip()

    if pilih == "1":
        tabel.display_table()

    elif pilih == "2":
        kode = input("Masukkan kode barang (mis. PKG-05): ").strip().upper()
        paket = tabel.search(kode)
        if paket is not None:
            indeks = hash_function(kode, tabel.ukuran)
            print(f"Ditemukan di slot [{indeks}] -> {paket['nama_barang']} | Rak: {paket['rak_tujuan']}")
        else:
            print("Kode barang tidak ditemukan.")

    elif pilih == "3":
        kode = input("Masukkan kode barang yang ingin dihapus: ").strip().upper()
        paket = tabel.search(kode)
        if paket is not None and tabel.delete(kode):
            inventaris.remove(paket)
            try:
                simpan_csv_fn(inventaris)
                print(f"Paket {kode} berhasil dihapus dari sistem dan CSV. Sisa item: {tabel.count}")
            except OSError as error:
                print(f"[!] Gagal memperbarui file CSV: {error}")
        else:
            print("Kode barang tidak ditemukan.")

    else:
        print("[!] Pilihan tidak valid.")
