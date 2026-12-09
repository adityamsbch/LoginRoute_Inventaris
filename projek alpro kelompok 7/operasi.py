"""Kompatibilitas nama operasi lama dengan implementasi modul yang aktif."""
from modul1_registrasi import (
    buat_resi_unik as generate_resi,
    hitung_rak as tentukan_rak,
    registrasi_paket,
    tanggal_valid,
)
from modul2_hash_table import CustomHashTable, hash_function
from modul5_graf import zona_dari_rak as rak_ke_zona
from modul6_analisis import ukur_waktu_ms, uji_kinerja


def waktu(fungsi, *arg):
    """Mengukur fungsi dalam milidetik, kompatibel dengan pemanggil lama."""
    return ukur_waktu_ms(lambda: fungsi(*arg))


def benchmark():
    """Menjalankan benchmark resmi yang dipakai oleh menu utama."""
    return uji_kinerja()
