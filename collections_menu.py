from typing import List, Iterator
from entities import ItemMenu

class DaftarMenu:
    """Custom Collection pembungkus list ItemMenu (Memenuhi Dunder Methods)."""
    def __init__(self) -> None:
        self._items: List[ItemMenu] = []

    def tambah_item(self, item: ItemMenu) -> None:
        self._items.append(item)

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[ItemMenu]:
        return iter(self._items)

    def __contains__(self, nama_item: str) -> bool:
        return any(item.nama.lower() == nama_item.lower() for item in self._items)

    def __getitem__(self, indeks: int) -> ItemMenu:
        return self._items[indeks]
    
    def __add__(self, other: 'DaftarMenu') -> 'DaftarMenu':
        if not isinstance(other, DaftarMenu):
            raise TypeError("Hanya bisa menggabungkan dengan sesama DaftarMenu.")
        koleksi_baru = DaftarMenu()
        for item in self._items:
            koleksi_baru.tambah_item(item)
        for item in other._items:
            koleksi_baru.tambah_item(item)
        return koleksi_baru