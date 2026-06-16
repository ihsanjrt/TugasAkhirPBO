import tkinter as tk
from tkinter import ttk, messagebox
import time
from facade import RestoranFacade
from base_interfaces import NotifikasiWhatsApp
from entities import ItemMenu, Pelanggan, PelangganMember, PelangganVIP
from mixins import DiskonableMixin


class AplikasiKasirRestoran:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Sistem Kasir Restoran Digital v2.0 - by Salman Ihsan dan MHD. DAFFIE AL KADRI")
        self.root.geometry("850x670")
        self.root.resizable(False, False)
        self.root.configure(bg="#ecf0f1")

        # --- Styling Global ---
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#bdc3c7", foreground="#2c3e50")
        self.style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        self.style.configure("TLabel", background="#ecf0f1", font=("Segoe UI", 10))
        self.style.configure("TLabelframe", background="#ecf0f1")
        self.style.configure("TLabelframe.Label", font=("Segoe UI", 11, "bold"), background="#ecf0f1", foreground="#34495e")

        # 1. Inisialisasi Backend Engine (Facade)
        self.engine = RestoranFacade(layanan_notifikasi=NotifikasiWhatsApp())
        self.siapkan_menu_default()

        # Data Keranjang Belanja Sementara
        self.keranjang_belanja = []

        # 2. Rancang Komponen Tampilan (Layout)
        self.buat_komponen_antarmuka()

        # 3. Jalankan Fitur Waktu Real-Time
        self.jalankan_jam_digital()

    def siapkan_menu_default(self) -> None:
        """Mendaftarkan item menu ke sistem facade."""
        self.engine.daftarkan_item_menu(ItemMenu("Nasi Goreng", 20000, "Makanan"))
        self.engine.daftarkan_item_menu(ItemMenu("Mie Goreng", 18000, "Makanan"))
        self.engine.daftarkan_item_menu(ItemMenu("Ayam Bakar", 25000, "Makanan"))
        self.engine.daftarkan_item_menu(ItemMenu("Es Teh", 5000, "Minuman"))
        self.engine.daftarkan_item_menu(ItemMenu("Kopi Susu", 15000, "Minuman"))
        self.engine.daftarkan_item_menu(ItemMenu("Mie Tektek", 20000, "Makanan"))

    def buat_komponen_antarmuka(self) -> None:
        # --- Header Utama ---
        frame_header = tk.Frame(self.root, bg="#2c3e50", pady=15)
        frame_header.pack(fill="x")

        # Label Waktu Real-Time (Pojok Kanan Atas)
        self.label_waktu = tk.Label(frame_header, font=("Segoe UI", 10, "bold"), fg="#f1c40f", bg="#2c3e50")
        self.label_waktu.pack(side="right", padx=20, anchor="n")

        # Judul Utama
        judul = tk.Label(frame_header, text="🍽️ RESTORAN DIGITAL KASIR", font=("Segoe UI", 18, "bold"), fg="white", bg="#2c3e50")
        judul.pack()

        # Label Credit Pembuat
        label_credit = tk.Label(frame_header, text="by Salman Ihsan dan MHD. DAFFIE AL KADRI", font=("Segoe UI", 10, "italic"), fg="#bdc3c7", bg="#2c3e50")
        label_credit.pack(pady=(2, 0))

        # --- Container Utama ---
        main_container = tk.Frame(self.root, bg="#ecf0f1", padx=20, pady=15)
        main_container.pack(fill="both", expand=True)

        # --- Frame Atas: Data Pelanggan ---
        frame_pelanggan = ttk.LabelFrame(main_container, text=" Data Pelanggan & Meja ", padding=(15, 10))
        frame_pelanggan.pack(fill="x", pady=(0, 15))

        ttk.Label(frame_pelanggan, text="Nama:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.entry_nama = ttk.Entry(frame_pelanggan, width=18, font=("Segoe UI", 10))
        self.entry_nama.grid(row=0, column=1, padx=(0, 15))

        ttk.Label(frame_pelanggan, text="No. HP:").grid(row=0, column=2, sticky="w", padx=(0, 5))
        self.entry_hp = ttk.Entry(frame_pelanggan, width=15, font=("Segoe UI", 10))
        self.entry_hp.grid(row=0, column=3, padx=(0, 15))

        ttk.Label(frame_pelanggan, text="No. Meja:").grid(row=0, column=4, sticky="w", padx=(0, 5))
        self.entry_meja = ttk.Entry(frame_pelanggan, width=6, font=("Segoe UI", 10))
        self.entry_meja.grid(row=0, column=5, padx=(0, 15))

        ttk.Label(frame_pelanggan, text="Tipe:").grid(row=0, column=6, sticky="w", padx=(0, 5))
        self.combo_tipe_pelanggan = ttk.Combobox(frame_pelanggan, values=["Reguler", "Member", "VIP"], state="readonly", width=10, font=("Segoe UI", 10))
        self.combo_tipe_pelanggan.grid(row=0, column=7)
        self.combo_tipe_pelanggan.current(0)

        # Event Binding untuk kalkulasi diskon real-time saat dropdown berubah
        self.combo_tipe_pelanggan.bind("<<ComboboxSelected>>", lambda event: self.hitung_total_visual())

        # --- Frame Tengah: Pemilihan Menu ---
        frame_order = tk.Frame(main_container, bg="#ecf0f1")
        frame_order.pack(fill="both", expand=True)

        # Bagian Kiri Tengah: Daftar Menu Pilih
        frame_pilih = ttk.LabelFrame(frame_order, text=" Pilih Menu ", padding=(15, 10))
        frame_pilih.pack(side="left", fill="both", expand=True, padx=(0, 10))

        ttk.Label(frame_pilih, text="Silakan Pilih Item:").pack(anchor="w", pady=(0, 5))

        nama_menu_list = [item.nama for item in self.engine.menu_restoran]
        self.combo_menu = ttk.Combobox(frame_pilih, values=nama_menu_list, state="readonly", width=25, font=("Segoe UI", 10))
        self.combo_menu.pack(fill="x", pady=(0, 15))
        if nama_menu_list:
            self.combo_menu.current(0)

        ttk.Label(frame_pilih, text="Jumlah Qty:").pack(anchor="w", pady=(0, 5))
        self.entry_qty = ttk.Entry(frame_pilih, width=10, font=("Segoe UI", 10))
        self.entry_qty.insert(0, "1")
        self.entry_qty.pack(anchor="w", pady=(0, 25))

        btn_tambah = tk.Button(frame_pilih, text="➕ Tambah ke Keranjang", bg="#27ae60", fg="white", activebackground="#2ecc71", activeforeground="white", font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", command=self.aksi_tambah_keranjang)
        btn_tambah.pack(fill="x", ipady=8)

        # Bagian Kanan Tengah: Tabel Keranjang Belanja
        frame_keranjang = ttk.LabelFrame(frame_order, text=" Keranjang Belanja ", padding=(10, 10))
        frame_keranjang.pack(side="right", fill="both", expand=True)

        kolom = ("nama", "qty")
        self.tabel = ttk.Treeview(frame_keranjang, columns=kolom, show="headings", height=8)
        self.tabel.heading("nama", text="Nama Menu")
        self.tabel.heading("qty", text="Qty")
        self.tabel.column("nama", width=200)
        self.tabel.column("qty", width=60, anchor="center")
        self.tabel.pack(fill="both", expand=True)

        # --- Frame Bawah: Aksi Bayar & Nota ---
        frame_bawah = tk.Frame(main_container, bg="#ecf0f1")
        frame_bawah.pack(fill="x", pady=(15, 0))

        # Card View Informasi Finansial
        frame_total = tk.Frame(frame_bawah, bg="#ffffff", highlightbackground="#bdc3c7", highlightthickness=1, padx=20, pady=10)
        frame_total.pack(side="left")

        self.lbl_total = tk.Label(frame_total, text="Total Tagihan: Rp0", font=("Segoe UI", 10), fg="#7f8c8d", bg="#ffffff")
        self.lbl_total.pack(anchor="w")

        self.lbl_potongan = tk.Label(frame_total, text="Diskon (0%): -Rp0", font=("Segoe UI", 10), fg="#27ae60", bg="#ffffff")
        self.lbl_potongan.pack(anchor="w", pady=(1, 3))

        self.lbl_total_akhir = tk.Label(frame_total, text="Total Bayar: Rp0", font=("Segoe UI", 14, "bold"), fg="#e74c3c", bg="#ffffff")
        self.lbl_total_akhir.pack(anchor="w")

        btn_proses = tk.Button(frame_bawah, text="💳 Proses Bayar & Cetak Faktur", bg="#2980b9", fg="white", activebackground="#3498db", activeforeground="white", font=("Segoe UI", 11, "bold"), relief="flat", cursor="hand2", padx=20, command=self.aksi_proses_transaksi)
        btn_proses.pack(side="right", fill="y")

    def jalankan_jam_digital(self) -> None:
        """Memperbarui label waktu secara real-time setiap 1 detik."""
        waktu_sekarang = time.strftime("%H:%M:%S | %d-%m-%Y")
        self.label_waktu.config(text=waktu_sekarang)
        self.root.after(1000, self.jalankan_jam_digital)

    def aksi_tambah_keranjang(self) -> None:
        """Menambahkan item terpilih dari GUI ke dalam list keranjang."""
        menu_pilihan = self.combo_menu.get()
        qty_teks = self.entry_qty.get().strip()

        if not menu_pilihan:
            messagebox.showwarning("Pilih Menu", "Silakan pilih item menu terlebih dahulu!")
            return

        try:
            qty = int(qty_teks)
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error Input", "Jumlah kuantitas harus berupa angka positif murni!")
            return

        self.keranjang_belanja.append((menu_pilihan, qty))
        self.tabel.insert("", "end", values=(menu_pilihan, qty))
        self.hitung_total_visual()

    def hitung_total_visual(self) -> None:
        """Mendapatkan harga total sementara, menghitung diskon real-time, dan update ke layar GUI."""
        total_kotor = 0
        for nama, qty in self.keranjang_belanja:
            for item in self.engine.menu_restoran:
                if item.nama == nama:
                    total_kotor += item.harga * qty

        tipe_cust = self.combo_tipe_pelanggan.get().strip()

        # Gunakan Mixin untuk menghitung nominal potongan harga
        pembantu_diskon = DiskonableMixin()
        nominal_diskon = pembantu_diskon.kalkulasi_potongan(total_kotor, tipe_cust)
        total_akhir = total_kotor - nominal_diskon

        # Tentukan persentase untuk ditampilkan di label
        tipe_bersih = tipe_cust.lower()
        if tipe_bersih == "vip":
            persen_diskon = 10
        elif tipe_bersih == "member":
            persen_diskon = 5
        else:
            persen_diskon = 0

        # Update label-label tampilan
        self.lbl_total.config(text=f"Total Tagihan: Rp{total_kotor:,.0f}".replace(",", "."))
        self.lbl_potongan.config(text=f"Diskon ({persen_diskon}%): -Rp{nominal_diskon:,.0f}".replace(",", "."))
        self.lbl_total_akhir.config(text=f"Total Bayar: Rp{total_akhir:,.0f}".replace(",", "."))

    def aksi_proses_transaksi(self) -> None:
        """Memvalidasi data, memproses transaksi melalui facade, dan menampilkan hasil."""
        nama = self.entry_nama.get().strip()
        hp = self.entry_hp.get().strip()
        meja_teks = self.entry_meja.get().strip()
        tipe_cust = self.combo_tipe_pelanggan.get().strip().lower()

        if not nama or not hp or not meja_teks:
            messagebox.showwarning("Data Belum Lengkap", "Nama, No. HP, dan No. Meja wajib diisi!")
            return

        try:
            nomor_meja = int(meja_teks)
            if nomor_meja <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error Input", "No. Meja harus berupa angka positif!")
            return

        if not self.keranjang_belanja:
            messagebox.showwarning("Keranjang Kosong", "Silakan tambahkan minimal satu item ke keranjang!")
            return

        if tipe_cust == "member":
            pelanggan = PelangganMember(nama, hp)
        elif tipe_cust == "vip":
            pelanggan = PelangganVIP(nama, hp)
        else:
            pelanggan = Pelanggan(nama, hp)

        try:
            pembayaran = self.engine.jalankan_order_hingga_selesai(
                pelanggan=pelanggan,
                nomor_meja=nomor_meja,
                kapasitas_meja=4,
                daftar_belanja=self.keranjang_belanja
            )

            faktur = pembayaran.faktur
            status_teks = "LUNAS" if pembayaran.is_lunas else "BELUM LUNAS"

            pesan = (
                "=== FAKTUR RESTORAN DIGITAL ===\n"
                f"Kode Invoice : {faktur.kode_faktur}\n"
                f"Nama Cust    : {pelanggan.nama}\n"
                f"Total Bayar  : Rp{faktur.total_bayar:,.0f}\n\n"
                f"Status: {status_teks}\n"
                f"Notifikasi WhatsApp tiruan berhasil dikirim ke {pelanggan.no_hp}!"
            )

            messagebox.showinfo("Transaksi Berhasil!", pesan)
            self.reset_keranjang()
        except Exception as e:
            messagebox.showerror("Gagal Memproses", f"Terjadi kesalahan: {e}")
            
    def reset_keranjang(self) -> None:
        """Mengosongkan keranjang belanja dan reset tampilan setelah transaksi."""
        self.keranjang_belanja.clear()
        for row in self.tabel.get_children():
            self.tabel.delete(row)
        self.entry_nama.delete(0, tk.END)
        self.entry_hp.delete(0, tk.END)
        self.entry_meja.delete(0, tk.END)
        self.combo_tipe_pelanggan.current(0)
        self.hitung_total_visual()


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiKasirRestoran(root)
    root.mainloop()