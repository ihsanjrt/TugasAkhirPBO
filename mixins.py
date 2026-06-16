from datetime import datetime

class LoggableMixin:
    """Mixin untuk mencatat aktivitas log operasional secara otomatis."""
    
    def log_aksi(self, pesan: str) -> None:
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{waktu}] [LOG-{self.__class__.__name__}]: {pesan}")


class DiskonableMixin:
    """Mixin untuk menangani kalkulasi persentase potongan harga berbasis kategori pelanggan."""
    def kalkulasi_potongan(self, total_harga: float, tipe_pelanggan: str) -> float:
        """
        Menghitung nilai diskon berdasarkan tipe pelanggan:
        - Reguler : 0%
        - Member  : 5%
        - VIP     : 10%
        """
        tipe_bersih = tipe_pelanggan.strip().lower()
        
        if tipe_bersih == "vip":
            persentase_diskon = 0.10  # Diskon 10%
        elif tipe_bersih == "member":
            persentase_diskon = 0.05  # Diskon 5%
        else:
            persentase_diskon = 0.00  # Pelanggan Reguler (0%)
            
        return total_harga * persentase_diskon
    