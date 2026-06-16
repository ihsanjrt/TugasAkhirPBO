from abc import ABC, abstractmethod

class NotifikasiBase(ABC):
    """Abstract Base Class untuk sistem notifikasi (Penerapan OCP)."""
    @abstractmethod
    def kirim_notifikasi(self, penerima: str, pesan: str) -> bool:
        """Mengirimkan notifikasi ke penerima tertentu."""
        pass


class NotifikasiWhatsApp(NotifikasiBase):
    """Implementasi konkrit pengiriman notifikasi via WhatsApp."""
    
    def kirim_notifikasi(self, penerima: str, pesan: str) -> bool:
        print(f"[NOTIF-WA] Dikirim ke {penerima}: {pesan}")  # Simulasi kirim WA
        return True
    
class NotifikasiEmail(NotifikasiBase):
    def kirim_notifikasi(self, penerima: str, pesan: str) -> bool:
        print(f"[NOTIF-EMAIL] Dikirim ke {penerima}: {pesan}")
        return True
    
class NotifikasiSMS(NotifikasiBase):
    def kirim_notifikasi(self, penerima: str, pesan: str) -> bool:
        print(f"[NOTIF-SMS] Dikirim ke {penerima}: {pesan}")
        return True
    