from typing import List, Tuple
from entities import Pelanggan, Meja, ItemMenu
from collections_menu import DaftarMenu
from orders import Pesanan, Pembayaran
from base_interfaces import NotifikasiBase

class RestoranFacade:
    def __init__(self, layanan_notifikasi: NotifikasiBase) -> None:
        self.notifikasi: NotifikasiBase = layanan_notifikasi
        self.menu_restoran: DaftarMenu = DaftarMenu()

    def daftarkan_item_menu(self, item: ItemMenu) -> None:
        """Menambahkan item ke dalam koleksi menu restoran."""
        self.menu_restoran.tambah_item(item)

    def jalankan_order_hingga_selesai(
        self, 
        pelanggan: Pelanggan, 
        nomor_meja: int, 
        kapasitas_meja: int, 
        daftar_belanja: List[Tuple[str, int]]
    ) -> Pembayaran:
        """Mengorkestrasikan seluruh alur transaksi dari pemesanan hingga pembayaran."""
        
        # 1. Siapkan Meja
        meja = Meja(nomor=nomor_meja, kapasitas=kapasitas_meja)
        meja.status = "Terisi"
        
        # 2. Buat Pesanan Baru (State: DRAFT)
        pesanan = Pesanan(pelanggan, meja)
        
        # 3. Cari Menu dan Tambahkan ke Pesanan
        for nama_item, kuantitas in daftar_belanja:
            # Cari item berdasarkan nama di dalam custom collection
            item_ditemukan = None
            for item in self.menu_restoran:
                if item.nama.lower() == nama_item.lower():
                    item_ditemukan = item
                    break
            
            if item_ditemukan:
                pesanan.tambah_item_baru(item_ditemukan, kuantitas)
        
        # 4. Jalankan Siklus Hidup State Machine hingga siap bayar
        pesanan.update_state("KONFIRMASI")
        pesanan.update_state("DIMASAK")
        pesanan.update_state("DISAJIKAN")
        pesanan.update_state("SELESAI")
        
        # 5. Proses Pembayaran Komposisi
        pembayaran = Pembayaran(pesanan)
        pembayaran.proses_bayar()
        
        # 6. Kirim Notifikasi secara Polimorfis (Memenuhi OCP)
        pesan_notif = f"Halo {pelanggan.nama}, transaksi Anda sebesar Rp{pembayaran.faktur.total_bayar:,.0f} telah lunas!"
        self.notifikasi.kirim_notifikasi(pelanggan.no_hp, pesan_notif)
        
        # Bebaskan Meja Kembali
        meja.status = "Kosong"
        
        return pembayaran