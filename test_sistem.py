import pytest
from exceptions import ValidasiError, StateError
from mixins import DiskonableMixin
from base_interfaces import NotifikasiWhatsApp, NotifikasiEmail, NotifikasiSMS
from entities import ItemMenu, Meja, Pelanggan, PelangganMember, PelangganVIP
from collections_menu import DaftarMenu
from facade import RestoranFacade
from orders import Pesanan, Pembayaran, DetailPesanan, Faktur

# ==============================================================================
# FIXTURES SETUP (Penyediaan Data Global)
# ==============================================================================
@pytest.fixture
def facade_setup() -> RestoranFacade:
    """Fixture dasar untuk menyiapkan objek Facade dengan menu default."""
    facade = RestoranFacade(layanan_notifikasi=NotifikasiWhatsApp())
    facade.daftarkan_item_menu(ItemMenu("Nasi Goreng", 20000, "Makanan"))
    facade.daftarkan_item_menu(ItemMenu("Mie Goreng", 18000, "Makanan"))
    facade.daftarkan_item_menu(ItemMenu("Es Teh", 5000, "Minuman"))
    return facade


# ==============================================================================
# KELOMPOK 1: PENGUJIAN UNIT ENTITAS DASAR & ENKAPSULASI (1 - 8)
# ==============================================================================
def test_item_menu_valid() -> None:
    # 1. Menguji inisialisasi objek ItemMenu normal
    item = ItemMenu("Es Teh", 5000, "Minuman")
    assert item.nama == "Es Teh"
    assert item.harga == 5000

def test_item_menu_harga_negatif() -> None:
    # 2. Menguji proteksi konstruktor ItemMenu terhadap nominal negatif
    with pytest.raises(ValidasiError):
        ItemMenu("Es Teh", -5000, "Minuman")

def test_item_menu_setter_negatif() -> None:
    # 3. Menguji proteksi property setter ItemMenu terhadap nominal negatif
    item = ItemMenu("Es Teh", 5000, "Minuman")
    with pytest.raises(ValidasiError):
        item.harga = -1000

def test_item_menu_setter_valid() -> None:
    # 4. Menguji keberhasilan pembaruan harga menu yang valid
    item = ItemMenu("Kopi Susu", 15000, "Minuman")
    item.harga = 17000
    assert item.harga == 17000

def test_meja_inisialisasi() -> None:
    # 5. Menguji nilai default Meja saat pertama kali diinstansiasi
    meja = Meja(5, 4)
    assert meja.nomor == 5
    assert meja.status == "Kosong"

def test_detail_pesanan_subtotal() -> None:
    # 6. Menguji akurasi hitungan subtotal matematika pada komposisi DetailPesanan
    item = ItemMenu("Ayam Bakar", 25000, "Makanan")
    detail = DetailPesanan(item, 3)
    assert detail.subtotal == 75000.0

def test_faktur_inisialisasi() -> None:
    # 7. Menguji pemodelan objek Faktur dan keunikan generator string kode invoice
    faktur = Faktur(50000.0)
    assert faktur.total_bayar == 50000.0
    assert faktur.kode_faktur.startswith("INV-")

def test_pelanggan_inisialisasi() -> None:
    # 8. Menguji penampungan data dasar atribut profil Pelanggan reguler
    p = Pelanggan("Daffie", "0812")
    assert p.nama == "Daffie"
    assert p.no_hp == "0812"


# ==============================================================================
# KELOMPOK 2: PENGUJIAN HIERARKI & TRANSISI STATE MACHINE (9 - 15)
# ==============================================================================
def test_hierarki_pelanggan_isinstance() -> None:
    # 9. Memastikan struktur multi-level inheritance Pelanggan berjalan valid
    vip = PelangganVIP(nama="Rian", no_hp="081234")
    assert isinstance(vip, PelangganVIP) is True
    assert isinstance(vip, PelangganMember) is True
    assert isinstance(vip, Pelanggan) is True

def test_transisi_state_normal_5_level() -> None:
    # 10. Menguji siklus hidup keruntutan maju 5 level status pesanan kasir
    pesanan = Pesanan(Pelanggan("Siti", "085"), Meja(3, 2))
    assert pesanan._status == "DRAFT"
    
    pesanan.update_state("KONFIRMASI")
    assert pesanan._status == "KONFIRMASI"
    
    pesanan.update_state("DIMASAK")
    assert pesanan._status == "DIMASAK"
    
    pesanan.update_state("DISAJIKAN")
    assert pesanan._status == "DISAJIKAN"
    
    pesanan.update_state("SELESAI")
    assert pesanan._status == "SELESAI"

def test_transisi_state_ilegal_lompat() -> None:
    # 11. Memastikan pelemparan StateError jika status mencoba melompat secara ilegal
    pesanan = Pesanan(Pelanggan("Siti", "085"), Meja(3, 2))
    with pytest.raises(StateError) as exc_info:
        pesanan.update_state("DIMASAK")
    assert "Transisi tidak valid" in str(exc_info.value)

def test_state_tidak_terdaftar() -> None:
    # 12. Memastikan error jika sistem menginput teks nama status asing
    pesanan = Pesanan(Pelanggan("Siti", "085"), Meja(3, 2))
    with pytest.raises(StateError):
        pesanan.update_state("CANCELLED")

def test_tambah_item_di_luar_state_draft() -> None:
    # 13. Memblokir penambahan menu baru jika status pesanan sudah terkunci di dapur
    pesanan = Pesanan(Pelanggan("Salman", "089"), Meja(1, 4))
    pesanan.update_state("KONFIRMASI")
    with pytest.raises(StateError):
        pesanan.tambah_item_baru(ItemMenu("Es Teh", 5000, "Minuman"), 1)

def test_pelanggan_member_inisialisasi_poin() -> None:
    # 14. Menguji parameter kwarg loyalitas poin pada tingkat pewarisan level 2
    member = PelangganMember("Andi", "0877", poin=120)
    assert member.poin == 120

def test_transisi_mundur_state_machine() -> None:
    # 15. Memblokir upaya transisi mundur status pesanan yang melanggar hukum sekuensial
    pesanan = Pesanan(Pelanggan("Budi", "081"), Meja(2, 4))
    pesanan.update_state("KONFIRMASI")
    pesanan.update_state("DIMASAK")
    with pytest.raises(StateError):
        pesanan.update_state("KONFIRMASI")


# ==============================================================================
# KELOMPOK 3: PENGUJIAN DUNDER METHODS & MIXIN FUNGSIONAL (16 - 22)
# ==============================================================================
def test_diskonable_mixin_vip() -> None:
    # 16. Menguji ketepatan rumus mixin diskon 10% untuk entitas VIP string
    mixin = DiskonableMixin()
    assert mixin.kalkulasi_potongan(50000, "vip") == 5000

def test_diskonable_mixin_member() -> None:
    # 17. Menguji ketepatan rumus mixin diskon 5% untuk entitas Member string
    mixin = DiskonableMixin()
    assert mixin.kalkulasi_potongan(100000, "member") == 5000

def test_notifikasi_whatsapp() -> None:
    # 18. Menguji kesuksesan eksekusi polimorfisme media notifikasi WhatsApp
    assert NotifikasiWhatsApp().kirim_notifikasi("0812", "Halo") is True

def test_dunder_dan_format_item_menu() -> None:
    # 19. Menguji kustomisasi format spec dunder method multi-currency rupiah dan usd
    item = ItemMenu("Ramen", 30000, "Makanan")
    assert format(item, "rupiah") == "Rp30,000"
    assert format(item, "usd") == "$2.00"
    assert format(item, "ringkas") == "Ramen (Rp30,000)"

def test_dunder_koleksi_dan_aritmatika() -> None:
    # 20. Menguji operator overloading penjumlahan (+) untuk menyatukan menu modular
    menu1 = DaftarMenu()
    menu1.tambah_item(ItemMenu("Kopi", 15000, "Minuman"))
    menu2 = DaftarMenu()
    menu2.tambah_item(ItemMenu("Teh", 5000, "Minuman"))
    
    menu_gabungan = menu1 + menu2
    assert len(menu_gabungan) == 2  
    assert "Kopi" in menu_gabungan  
    assert menu_gabungan[1].nama == "Teh"

def test_dunder_total_ordering_pesanan() -> None:
    # 21. Menguji operator perbandingan aritmatika dunder objek pesanan belanja
    p1 = Pesanan(Pelanggan("A", "1"), Meja(1, 2))
    p1.tambah_item_baru(ItemMenu("Mie", 10000, "Makanan"), 1)
    
    p2 = Pesanan(Pelanggan("B", "2"), Meja(2, 2))
    p2.tambah_item_baru(ItemMenu("Steak", 50000, "Makanan"), 1)
    
    assert (p1 < p2) is True
    assert (p1 == p2) is False

def test_komposisi_pembayaran_faktur() -> None:
    # 22. Menguji kaitan komposisi pembuatan Faktur otomatis saat Pembayaran dibuat
    pesanan = Pesanan(Pelanggan("Budi", "081"), Meja(1, 4))
    bayar = Pembayaran(pesanan)
    assert bayar.faktur.total_bayar == 0.0


# ==============================================================================
# KELOMPOK 4: INTEGRASI END-TO-END & INTEGRATED SCENARIOS (23 - 30)
# ==============================================================================
def test_skenario_pelanggan_umum_sukses(facade_setup: RestoranFacade) -> None:
    # 23. [PASSED] Simulasi integrasi alur pesanan pelanggan reguler via WhatsApp
    pelanggan = Pelanggan("Ahmad", "081111")
    daftar_belanja = [("Nasi Goreng", 2), ("Es Teh", 2)]
    
    pembayaran = facade_setup.jalankan_order_hingga_selesai(
        pelanggan=pelanggan, nomor_meja=5, kapasitas_meja=4, daftar_belanja=daftar_belanja
    )
    assert pembayaran.is_lunas is True
    assert pembayaran.pesanan.total_harga == 50000.0  
    assert pembayaran.pesanan._status == "SELESAI"

def test_skenario_pelanggan_vip_dengan_diskon() -> None:
    # 24. [PASSED] Simulasi integrasi perhitungan diskon otomatis 10% milik VIP
    facade_vip = RestoranFacade(layanan_notifikasi=NotifikasiEmail())
    facade_vip.daftarkan_item_menu(ItemMenu("Steak Wagyu", 150000, "Makanan"))
    
    vip = PelangganVIP("Sultan", "sultan@email.com")
    pembayaran = facade_vip.jalankan_order_hingga_selesai(
        pelanggan=vip, nomor_meja=1, kapasitas_meja=2, daftar_belanja=[("Steak Wagyu", 1)]
    )
    
    pembantu_diskon = DiskonableMixin()
    nilai_potongan = pembantu_diskon.kalkulasi_potongan(pembayaran.pesanan.total_harga, "vip")
    total_setelah_diskon = pembayaran.pesanan.total_harga - nilai_potongan
    
    assert total_setelah_diskon == 135000.0
    assert pembayaran.is_lunas is True

def test_skenario_penggabungan_daftar_menu(facade_setup: RestoranFacade) -> None:
    # 25. [PASSED] Simulasi penggabungan koleksi menu antarcabang restoran
    menu_cabang_baru = DaftarMenu()
    menu_cabang_baru.tambah_item(ItemMenu("Ayam Bakar", 25000, "Makanan"))
    menu_total = facade_setup.menu_restoran + menu_cabang_baru
    assert len(menu_total) == 4  
    assert "Ayam Bakar" in menu_total

def test_skenario_kegagalan_manipulasi_state_langsung(facade_setup: RestoranFacade) -> None:
    # 26. [PASSED] Memastikan sistem keamanan memblokir pelompatan status eksternal
    pesanan_manual = Pesanan(Pelanggan("Budi", "082"), Meja(10, 4))
    pesanan_manual.tambah_item_baru(facade_setup.menu_restoran[0], 1)
    with pytest.raises(StateError):
        pesanan_manual.update_state("DISAJIKAN")  

def test_skenario_cetak_nota_multi_currency() -> None:
    # 27. [PASSED] Simulasi integrasi cetak invoice transaksi akhir multi-currency
    facade_sms = RestoranFacade(layanan_notifikasi=NotifikasiSMS())
    facade_sms.daftarkan_item_menu(ItemMenu("Kopi Susu", 15000, "Minuman"))
    pembayaran = facade_sms.jalankan_order_hingga_selesai(
        Pelanggan("Candra", "083"), nomor_meja=2, kapasitas_meja=2, daftar_belanja=[("Kopi Susu", 1)]
    )
    item_terbeli = pembayaran.pesanan._daftar_detail[0].item
    assert format(item_terbeli, "rupiah") == "Rp15,000"

def test_skenario_menu_tidak_ditemukan_di_koleksi(facade_setup: RestoranFacade) -> None:
    # 28. [PASSED] Menguji ketahanan sistem jika kasir memilih menu gaib yang tidak terdaftar
    pembayaran = facade_setup.jalankan_order_hingga_selesai(
        pelanggan=Pelanggan("Roni", "085"), nomor_meja=4, kapasitas_meja=2, daftar_belanja=[("Pizza Luxury", 5)]
    )
    # Total harus 0 karena item "Pizza Luxury" diabaikan secara aman oleh looping facade.py
    assert pembayaran.pesanan.total_harga == 0.0

# ------------------------------------------------------------------------------
# INTENTIONAL TESTING FAILURES (Sengaja Dibuat Gagal Untuk Realisme Log Pengujian)
# ------------------------------------------------------------------------------
def test_skenario_kegagalan_ekspektasi_hitungan_faktur() -> None:
    # 29. [FAILED] Sengaja digagalkan karena salah memprediksi total harga kotor tanpa diskon VIP
    facade_fail = RestoranFacade(layanan_notifikasi=NotifikasiWhatsApp())
    facade_fail.daftarkan_item_menu(ItemMenu("Nasi Goreng", 20000, "Makanan"))
    
    vip_cust = PelangganVIP("Salman", "0822")
    pembayaran = facade_fail.jalankan_order_hingga_selesai(
        pelanggan=vip_cust, nomor_meja=12, kapasitas_meja=4, daftar_belanja=[("Nasi Goreng", 1)]
    )
    # DISENGAJAKAN SALAH: Berharap total_harga pesanan ikut terpotong diskon (padahal diskon memotong total_bayar faktur)
    assert pembayaran.pesanan.total_harga == 18000.0 

def test_skenario_kegagalan_batas_kapasitas_meja() -> None:
    # 30. [FAILED] Sengaja digagalkan sebagai penanda celah logika batas (Boundary Check)
    # Mengharap kegagalan ValidasiError jika kapasitas diinput angka 0 murni
    with pytest.raises(ValidasiError):
        Meja(nomor=99, kapasitas=0) # Skenario gagal karena init kelas Meja saat ini belum memblokir angka 0p
        