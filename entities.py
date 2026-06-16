from exceptions import ValidasiError
from mixins import DiskonableMixin

class Pelanggan:
    """Level 1: Representasi pelanggan umum."""
    def __init__(self, nama: str, no_hp: str, **kwargs) -> None:
        super().__init__(**kwargs)
        self.nama: str = nama
        self.no_hp: str = no_hp


class PelangganMember(Pelanggan):
    """Level 2: Pelanggan yang memiliki kartu member dan poin."""
    def __init__(self, nama: str, no_hp: str, poin: int = 0, **kwargs) -> None:
        super().__init__(nama=nama, no_hp=no_hp, **kwargs)
        self.poin: int = poin


class PelangganVIP(PelangganMember, DiskonableMixin):
    """Level 3: Pelanggan VIP dengan hak akses diskon khusus (Multiple Inheritance)."""
    def __init__(self, nama: str, no_hp: str, poin: int = 0, level_diskon: float = 10.0, **kwargs) -> None:
        super().__init__(nama=nama, no_hp=no_hp, poin=poin, **kwargs)
        self.level_diskon: float = level_diskon

    def hitung_total_setelah_diskon(self, total_awal: float) -> float:
        """Memanfaatkan fungsi dari DiskonableMixin."""
        potongan = self.kalkulasi_potongan(total_awal, self.level_diskon)
        return total_awal - potongan

class Meja:
    """Representasi meja makan di restoran."""
    def __init__(self, nomor: int, kapasitas: int) -> None:
        self.nomor: int = nomor
        self.kapasitas: int = kapasitas
        self.status: str = "Kosong"  # Kosong / Terisi


class ItemMenu:
    """Representasi satu jenis makanan atau minuman dengan enkapsulasi properti."""
    def __init__(self, nama: str, harga: float, kategori: str) -> None:
        self.nama: str = nama
        self.__harga: float = harga
        self.kategori: str = kategori
        if harga < 0:
            raise ValidasiError("Harga awal tidak boleh bernilai negatif.")
        self._harga: float = harga

    @property
    def harga(self) -> float:
        """Getter untuk harga."""
        return self._harga

    @harga.setter
    def harga(self, nilai_baru: float) -> None:
        """Setter dengan validasi enkapsulasi bisnis."""
        if nilai_baru < 0:
            raise ValidasiError("Harga item menu tidak boleh bernilai negatif.")
        self._harga = nilai_baru

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ItemMenu):
            return NotImplemented
        return self.nama.lower() == other.nama.lower() and self._harga == other._harga

    def __hash__(self) -> int:
        return hash((self.nama.lower(), self._harga))

    def __format__(self, format_spec: str) -> str:
        if format_spec == "rupiah":
            return f"Rp{self._harga:,.0f}"
        elif format_spec == "usd":
            return f"${self._harga / 15000:.2f}"
        elif format_spec == "ringkas":
            return f"{self.nama} ({f'Rp{self._harga:,.0f}'})"
        return str(self._harga)

class Meja:
    
    def __init__(self, nomor: int, kapasitas: int) -> None:
        self.nomor: int = nomor
        self.kapasitas: int = kapasitas
        self.status: str = "Kosong"
