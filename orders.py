from functools import total_ordering
from typing import List
from entities import ItemMenu, Pelanggan, Meja
from mixins import LoggableMixin, DiskonableMixin
from exceptions import StateError

class DetailPesanan:
    """Komposisi dari Pesanan: Menyimpan item beserta kuantitas kuantitatifnya."""
    def __init__(self, item: ItemMenu, kuantitas: int) -> None:
        self.item: ItemMenu = item
        self.kuantitas: int = kuantitas

    @property
    def subtotal(self) -> float:
        return self.item.harga * self.kuantitas

class Faktur:
    """Komposisi dari Pembayaran: Berisi record resmi cetak tagihan."""
    def __init__(self, total_bayar: float) -> None:
        self.total_bayar: float = total_bayar
        self.kode_faktur: str = f"INV-{id(self)}"

@total_ordering
class Pesanan(LoggableMixin):
    """Main Object yang bertindak sebagai State Machine untuk siklus hidup pesanan."""
    
    # 5 State Siklus Hidup sesuai kriteria
    STATES = ["DRAFT", "KONFIRMASI", "DIMASAK", "DISAJIKAN", "SELESAI"]

    def __init__(self, pelanggan: Pelanggan, meja: Meja) -> None:
        self.pelanggan: Pelanggan = pelanggan  # Agregasi
        self.meja: Meja = meja                  # Agregasi
        self._status: str = "DRAFT"
        self._daftar_detail: List[DetailPesanan] = [] # Komposisi (Mati hidup bersama owner)

    def tambah_item_baru(self, item: ItemMenu, kuantitas: int) -> None:
        """Penerapan Komposisi: Objek DetailPesanan di-instansiasi di dalam Owner."""
        if self._status != "DRAFT":
            raise StateError("Tidak bisa menambah item jika pesanan sudah dikonfirmasi.")
        detail = DetailPesanan(item, kuantitas)
        self._daftar_detail.append(detail)
        self.log_aksi(f"Menambahkan {kuantitas}x {item.nama}")

    @property
    def total_harga(self) -> float:
        return sum(detail.subtotal for detail in self._daftar_detail)

    def update_state(self, state_baru: str) -> None:
        """Mekanisme State Machine sederhana."""
        if state_baru not in self.STATES:
            raise StateError(f"State {state_baru} tidak terdaftar.")
        
        # Validasi urutan transisi state (simulasi)
        indeks_sekarang = self.STATES.index(self._status)
        indeks_baru = self.STATES.index(state_baru)
        
        if indeks_baru != indeks_sekarang + 1:
            raise StateError(f"Transisi tidak valid dari {self._status} ke {state_baru}")
            
        self._status = state_baru
        self.log_aksi(f"Status pesanan berubah menjadi: {self._status}")

    # Operator Overloading (@total_ordering) berdasarkan total harga pesanan
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Pesanan):
            return NotImplemented
        return self.total_harga == other.total_harga

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Pesanan):
            return NotImplemented
        return self.total_harga < other.total_harga


class Pembayaran(DiskonableMixin): # <-- DIPERBAIKI: Warisi DiskonableMixin di sini
    """Mengurus finalisasi transaksi dan kalkulasi tagihan akhir."""
    def __init__(self, pesanan: Pesanan) -> None:
        self.pesanan: Pesanan = pesanan
        self.is_lunas: bool = False
        # Inisialisasi awal faktur menggunakan harga bersih setelah kalkulasi diskon
        self.faktur: Faktur = Faktur(self.hitung_total_bersih())

    def hitung_total_bersih(self) -> float:
        """Kalkulasi internal memotong total harga berdasarkan tipe objek pelanggan."""
        total_awal = self.pesanan.total_harga
        
        # Deteksi tipe kelas anak secara dinamis ("vip", "member", atau "reguler")
        tipe_str = type(self.pesanan.pelanggan).__name__.replace("Pelanggan", "").lower()
        if tipe_str == "": 
            tipe_str = "reguler"
            
        # Panggil fungsi mixin untuk mendapatkan nilai potongan harga
        potongan = self.kalkulasi_potongan(total_awal, tipe_str)
        return total_awal - potongan

    def proses_bayar(self) -> float:
        # Update nilai faktur terbaru untuk menjamin sinkronisasi data tagihan kasir
        self.faktur.total_bayar = self.hitung_total_bersih()
        self.is_lunas = True
        return self.faktur.total_bayar
    