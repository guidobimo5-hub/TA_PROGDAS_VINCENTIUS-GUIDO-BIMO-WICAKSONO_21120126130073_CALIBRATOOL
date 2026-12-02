import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

FILE_DATA = "inventaris_bengkel.json"
DAFTAR_KONDISI = ["Baik", "Perlu Perawatan", "Rusak"]


class Alat:
    def __init__(self, kode_alat, nama_alat, kondisi="Baik", sedang_dipinjam=False, peminjam=None, riwayat_log=None):
        self._kode_alat = kode_alat
        self._nama_alat = nama_alat
        self._kondisi = kondisi
        self._sedang_dipinjam = sedang_dipinjam
        self._peminjam = peminjam
        self._riwayat_log = list(riwayat_log) if riwayat_log is not None else []

    def get_kode_alat(self):
        return self._kode_alat

    def get_nama_alat(self):
        return self._nama_alat

    def get_kondisi(self):
        return self._kondisi

    def set_kondisi(self, kondisi_baru):
        if kondisi_baru in DAFTAR_KONDISI:
            self._kondisi = kondisi_baru

    def get_status_pinjam(self):
        return (f"Dipinjam ({self._peminjam})"
                if self._sedang_dipinjam
                else "Tersedia")

    def get_jenis_dan_spek(self):
        return ("Umum", "-")

    # --- Dukungan fitur edit info ---
    def get_label_spek_edit(self):
        """Label field spesifikasi pada form edit. None = tidak ada spesifikasi yang bisa diedit."""
        return (None, None)

    def get_nilai_spek_edit(self):
        """Nilai spesifikasi saat ini untuk diisi ke form edit."""
        return ("", "")

    def _ubah_spek(self, spek1, spek2):
        """Ubah spesifikasi khusus tiap jenis alat. Mengembalikan daftar perubahan (list string)."""
        return []

    def edit_info(self, nama_baru, kondisi_baru, spek1=None, spek2=None):
        perubahan = []

        if nama_baru != self._nama_alat:
            perubahan.append(f"Nama: '{self._nama_alat}' -> '{nama_baru}'")
            self._nama_alat = nama_baru

        if kondisi_baru != self._kondisi and kondisi_baru in DAFTAR_KONDISI:
            perubahan.append(f"Kondisi: {self._kondisi} -> {kondisi_baru}")
            self._kondisi = kondisi_baru

        perubahan.extend(self._ubah_spek(spek1, spek2))

        if perubahan:
            self._tambah_log("Edit Info", "; ".join(perubahan))
        return perubahan

    def get_riwayat_log(self):
        return self._riwayat_log

    def _tambah_log(self, kategori, keterangan):
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M")
        self._riwayat_log.append(f"[{waktu}] [{kategori}] {keterangan}")

    def catat_peminjaman(self, nama_peminjam):
        if self._kondisi == "Rusak":
            return False, f"{self._nama_alat} sedang rusak dan tidak dapat dipinjam."
        if self._sedang_dipinjam:
            return False, f"{self._nama_alat} sedang dipinjam oleh {self._peminjam}."

        self._sedang_dipinjam = True
        self._peminjam = nama_peminjam
        self._tambah_log("Peminjaman", f"Dipinjam oleh {nama_peminjam}")
        return True, f"{self._nama_alat} ({self._kode_alat}) berhasil dipinjam oleh {nama_peminjam}."

    def catat_pengembalian(self, kondisi_kembali="Baik"):
        if not self._sedang_dipinjam:
            return False, f"{self._nama_alat} tidak sedang dalam status peminjaman."

        mantan_peminjam = self._peminjam
        self._sedang_dipinjam = False
        self._peminjam = None
        self.set_kondisi(kondisi_kembali)
        self._tambah_log("Pengembalian", f"Dikembalikan oleh {mantan_peminjam} | Kondisi akhir: {self._kondisi}")
        return True, f"Pengembalian {self._nama_alat} oleh {mantan_peminjam} tercatat (Kondisi: {self._kondisi})."

    def catat_kalibrasi(self, hasil_uji, petugas):
        self._tambah_log("Kalibrasi", f"Petugas {petugas} | Hasil: {hasil_uji}")
        return f"Kalibrasi {self._nama_alat} dicatat oleh {petugas}: {hasil_uji}"

    def catat_perawatan(self, tindakan, teknisi):
        self._tambah_log("Perawatan", f"Teknisi {teknisi}: {tindakan}")
        if self._kondisi != "Baik":
            self._kondisi = "Baik"
        return f"Perawatan {self._nama_alat} oleh {teknisi} selesai. Kondisi kini: {self._kondisi}."

    def to_dict(self):
        return {
            "tipe": "umum",
            "kode_alat": self._kode_alat,
            "nama_alat": self._nama_alat,
            "kondisi": self._kondisi,
            "sedang_dipinjam": self._sedang_dipinjam,
            "peminjam": self._peminjam,
            "riwayat_log": self._riwayat_log,
        }


class AlatUkur(Alat):
    def __init__(self, kode_alat, nama_alat, satuan, akurasi, kondisi="Baik", sedang_dipinjam=False, peminjam=None, riwayat_log=None):
        super().__init__(kode_alat, nama_alat, kondisi, sedang_dipinjam, peminjam, riwayat_log)
        self._satuan = satuan
        self._akurasi = akurasi

    def get_jenis_dan_spek(self):
        return ("Alat Ukur", f"Satuan: {self._satuan} | Akurasi: {self._akurasi}")

    def get_label_spek_edit(self):
        return ("Satuan Ukur:", "Akurasi:")

    def get_nilai_spek_edit(self):
        return (self._satuan, self._akurasi)

    def _ubah_spek(self, spek1, spek2):
        perubahan = []
        if spek1 is not None and spek1 != self._satuan:
            perubahan.append(f"Satuan: {self._satuan} -> {spek1}")
            self._satuan = spek1
        if spek2 is not None and spek2 != self._akurasi:
            perubahan.append(f"Akurasi: {self._akurasi} -> {spek2}")
            self._akurasi = spek2
        return perubahan

    def catat_kalibrasi(self, hasil_uji, petugas):
        if hasil_uji == "Valid":
            self._kondisi = "Baik"
            status_kal = f"VALID (Satuan: {self._satuan}, Akurasi: {self._akurasi})"
        elif hasil_uji == "Perlu Penyesuaian":
            self._kondisi = "Perlu Perawatan"
            status_kal = f"PERLU PENYESUAIAN (Satuan: {self._satuan}, Akurasi: {self._akurasi})"
        else:
            self._kondisi = "Rusak"
            status_kal = f"TIDAK VALID / GAGAL (Satuan: {self._satuan})"

        self._tambah_log("Kalibrasi Alat Ukur", f"Petugas {petugas} -> {status_kal}")
        return f"Kalibrasi Alat Ukur {self._nama_alat}: {status_kal} | Kondisi: {self._kondisi}"

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "tipe": "ukur",
            "satuan": self._satuan,
            "akurasi": self._akurasi,
        })
        return data


class AlatElektronik(Alat):
    def __init__(self, kode_alat, nama_alat, daya_watt, tegangan, kondisi="Baik", sedang_dipinjam=False, peminjam=None, riwayat_log=None):
        super().__init__(kode_alat, nama_alat, kondisi, sedang_dipinjam, peminjam, riwayat_log)
        self._daya_watt = daya_watt
        self._tegangan = tegangan

    def get_jenis_dan_spek(self):
        return ("Alat Elektronik", f"Daya: {self._daya_watt}W | Tegangan: {self._tegangan}")

    def get_label_spek_edit(self):
        return ("Daya (Watt):", "Tegangan:")

    def get_nilai_spek_edit(self):
        return (self._daya_watt, self._tegangan)

    def _ubah_spek(self, spek1, spek2):
        perubahan = []
        if spek1 is not None and spek1 != self._daya_watt:
            perubahan.append(f"Daya: {self._daya_watt}W -> {spek1}W")
            self._daya_watt = spek1
        if spek2 is not None and spek2 != self._tegangan:
            perubahan.append(f"Tegangan: {self._tegangan} -> {spek2}")
            self._tegangan = spek2
        return perubahan

    def catat_kalibrasi(self, hasil_uji, petugas):
        if hasil_uji == "Valid":
            status_kal = f"Uji output & tegangan {self._tegangan} VALID"
        else:
            self._kondisi = "Perlu Perawatan"
            status_kal = f"Penyimpangan output pada {self._tegangan} (Perlu cek komponen)"

        self._tambah_log("Kalibrasi Elektronik", f"Petugas {petugas} -> {status_kal}")
        return f"Kalibrasi Elektronik {self._nama_alat} ({self._daya_watt}W): {status_kal}"

    def catat_perawatan(self, tindakan, teknisi):
        self._kondisi = "Baik"
        self._tambah_log("Perawatan Elektronik", f"Teknisi {teknisi} ({self._tegangan}): {tindakan}")
        return f"Perawatan Elektronik {self._nama_alat} ({self._daya_watt}W) oleh {teknisi}: {tindakan}"

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "tipe": "elektronik",
            "daya_watt": self._daya_watt,
            "tegangan": self._tegangan,
        })
        return data


def buat_alat_dari_dict(item):
    tipe = item.get("tipe")
    kode = item.get("kode_alat")
    nama = item.get("nama_alat")
    kondisi = item.get("kondisi", "Baik")
    sedang_dipinjam = item.get("sedang_dipinjam", False)
    peminjam = item.get("peminjam")
    riwayat_log = item.get("riwayat_log", [])

    if tipe == "ukur":
        return AlatUkur(kode, nama, item.get("satuan", "-"), item.get("akurasi", "-"), kondisi, sedang_dipinjam, peminjam, riwayat_log)
    if tipe == "elektronik":
        return AlatElektronik(kode, nama, item.get("daya_watt", 0), item.get("tegangan", "-"), kondisi, sedang_dipinjam, peminjam, riwayat_log)
    return Alat(kode, nama, kondisi, sedang_dipinjam, peminjam, riwayat_log)


def data_awal():
    return [
        AlatUkur("UK-01", "Jangka Sorong Digital", "mm", "±0.01 mm", "Baik"),
        AlatUkur("UK-02", "Multimeter Analog", "Volt/Ohm", "±1.5%", "Baik"),
        AlatElektronik("EL-01", "Solder Station", 60, "220V AC", "Baik"),
        AlatElektronik("EL-02", "Power Supply DC", 150, "0-30V DC", "Perlu Perawatan"),
    ]


def muat_inventaris():
    if os.path.exists(FILE_DATA):
        try:
            with open(FILE_DATA, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, list):
                return [buat_alat_dari_dict(item) for item in raw]
        except (json.JSONDecodeError, OSError):
            pass
    return data_awal()


def simpan_inventaris(daftar_alat):
    with open(FILE_DATA, "w", encoding="utf-8") as f:
        json.dump([alat.to_dict() for alat in daftar_alat], f, indent=2, ensure_ascii=False)


class AplikasiBengkelGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Pencatatan Alat Bengkel")
        self.root.geometry("950x620")
        self.root.configure(bg="#f4f6f9")

        self.daftar_alat = muat_inventaris()
        self._kode_form_edit = None  # kode alat yang sedang dimuat di form edit

        self._bangun_tampilan()
        self._refresh_tabel()

    def _bangun_tampilan(self):
        header = tk.Frame(self.root, bg="#1e3a5f", pady=12)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text="SISTEM PENCATATAN PEMINJAMAN, KALIBRASI & PERAWATAN ALAT BENGKEL",
            font=("Segoe UI", 13, "bold"),
            fg="white",
            bg="#1e3a5f"
        ).pack()

        frame_tabel = tk.LabelFrame(
            self.root, text=" Daftar Inventaris Alat Bengkel (Klik baris untuk memilih alat) ",
            font=("Segoe UI", 10, "bold"), bg="#f4f6f9", padx=10, pady=8
        )
        frame_tabel.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 5))

        kolom = ("kode", "nama", "jenis", "spesifikasi", "kondisi", "status")
        self.tree = ttk.Treeview(frame_tabel, columns=kolom, show="headings", height=8)

        self.tree.heading("kode", text="Kode")
        self.tree.heading("nama", text="Nama Alat")
        self.tree.heading("jenis", text="Kategori")
        self.tree.heading("spesifikasi", text="Spesifikasi")
        self.tree.heading("kondisi", text="Kondisi")
        self.tree.heading("status", text="Status Peminjaman")

        self.tree.column("kode", width=70, anchor=tk.CENTER)
        self.tree.column("nama", width=180)
        self.tree.column("jenis", width=110, anchor=tk.CENTER)
        self.tree.column("spesifikasi", width=220)
        self.tree.column("kondisi", width=120, anchor=tk.CENTER)
        self.tree.column("status", width=160, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(frame_tabel, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<<TreeviewSelect>>", self._on_pilih_baris)

        frame_bawah = tk.Frame(self.root, bg="#f4f6f9")
        frame_bawah.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 15))

        notebook = ttk.Notebook(frame_bawah)
        notebook.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        # Peminjaman & Pengembalian Tab
        tab_pinjam = tk.Frame(notebook, bg="white", padx=15, pady=12)
        notebook.add(tab_pinjam, text=" Peminjaman & Pengembalian ")

        tk.Label(tab_pinjam, text="Kode Alat Terpilih:", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", pady=4)
        self.lbl_kode_pinjam = tk.Label(tab_pinjam, text="(Pilih alat di tabel)", bg="white", fg="#d9534f", font=("Segoe UI", 9, "bold"))
        self.lbl_kode_pinjam.grid(row=0, column=1, sticky="w", pady=4)

        tk.Label(tab_pinjam, text="Nama Peminjam:", bg="white").grid(row=1, column=0, sticky="w", pady=4)
        self.entry_peminjam = tk.Entry(tab_pinjam, width=28)
        self.entry_peminjam.grid(row=1, column=1, sticky="w", pady=4)

        btn_pinjam = tk.Button(tab_pinjam, text="Catat Peminjaman", bg="#28a745", fg="white", width=20, command=self._aksi_pinjam)
        btn_pinjam.grid(row=2, column=1, sticky="w", pady=(4, 12))

        tk.Label(tab_pinjam, text="Kondisi Saat Kembali:", bg="white").grid(row=3, column=0, sticky="w", pady=4)
        self.combo_kondisi_kembali = ttk.Combobox(tab_pinjam, values=DAFTAR_KONDISI, state="readonly", width=25)
        self.combo_kondisi_kembali.current(0)
        self.combo_kondisi_kembali.grid(row=3, column=1, sticky="w", pady=4)

        btn_kembali = tk.Button(tab_pinjam, text="Catat Pengembalian", bg="#007bff", fg="white", width=20, command=self._aksi_kembali)
        btn_kembali.grid(row=4, column=1, sticky="w", pady=4)

        # Kalibrasi Tab
        tab_kalibrasi = tk.Frame(notebook, bg="white", padx=15, pady=12)
        notebook.add(tab_kalibrasi, text=" Kalibrasi Alat ")

        tk.Label(tab_kalibrasi, text="Kode Alat Terpilih:", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", pady=4)
        self.lbl_kode_kalibrasi = tk.Label(tab_kalibrasi, text="(Pilih alat di tabel)", bg="white", fg="#d9534f", font=("Segoe UI", 9, "bold"))
        self.lbl_kode_kalibrasi.grid(row=0, column=1, sticky="w", pady=4)

        tk.Label(tab_kalibrasi, text="Nama Petugas:", bg="white").grid(row=1, column=0, sticky="w", pady=4)
        self.entry_petugas_kal = tk.Entry(tab_kalibrasi, width=28)
        self.entry_petugas_kal.grid(row=1, column=1, sticky="w", pady=4)

        tk.Label(tab_kalibrasi, text="Hasil Uji Kalibrasi:", bg="white").grid(row=2, column=0, sticky="w", pady=4)
        self.combo_hasil_kal = ttk.Combobox(tab_kalibrasi, values=["Valid", "Perlu Penyesuaian", "Tidak Valid"], state="readonly", width=25)
        self.combo_hasil_kal.current(0)
        self.combo_hasil_kal.grid(row=2, column=1, sticky="w", pady=4)

        btn_kalibrasi = tk.Button(tab_kalibrasi, text="Simpan Hasil Kalibrasi", bg="#17a2b8", fg="white", width=22, command=self._aksi_kalibrasi)
        btn_kalibrasi.grid(row=3, column=1, sticky="w", pady=8)

        # Perawatan Tab
        tab_perawatan = tk.Frame(notebook, bg="white", padx=15, pady=12)
        notebook.add(tab_perawatan, text=" Perawatan Alat ")

        tk.Label(tab_perawatan, text="Kode Alat Terpilih:", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", pady=4)
        self.lbl_kode_rawat = tk.Label(tab_perawatan, text="(Pilih alat di tabel)", bg="white", fg="#d9534f", font=("Segoe UI", 9, "bold"))
        self.lbl_kode_rawat.grid(row=0, column=1, sticky="w", pady=4)

        tk.Label(tab_perawatan, text="Nama Teknisi:", bg="white").grid(row=1, column=0, sticky="w", pady=4)
        self.entry_teknisi = tk.Entry(tab_perawatan, width=28)
        self.entry_teknisi.grid(row=1, column=1, sticky="w", pady=4)

        tk.Label(tab_perawatan, text="Tindakan Perawatan:", bg="white").grid(row=2, column=0, sticky="w", pady=4)
        self.entry_tindakan = tk.Entry(tab_perawatan, width=28)
        self.entry_tindakan.grid(row=2, column=1, sticky="w", pady=4)

        btn_rawat = tk.Button(tab_perawatan, text="Catat Perawatan", bg="#fd7e14", fg="white", width=22, command=self._aksi_perawatan)
        btn_rawat.grid(row=3, column=1, sticky="w", pady=8)

        # Edit Info Alat Tab
        tab_edit = tk.Frame(notebook, bg="white", padx=15, pady=10)
        notebook.add(tab_edit, text=" Edit Info Alat ")

        tk.Label(tab_edit, text="Kode Alat Terpilih:", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", pady=3)
        self.lbl_kode_edit = tk.Label(tab_edit, text="(Pilih alat di tabel)", bg="white", fg="#d9534f", font=("Segoe UI", 9, "bold"))
        self.lbl_kode_edit.grid(row=0, column=1, sticky="w", pady=3)

        tk.Label(tab_edit, text="Nama Alat:", bg="white").grid(row=1, column=0, sticky="w", pady=3)
        self.entry_nama_edit = tk.Entry(tab_edit, width=28)
        self.entry_nama_edit.grid(row=1, column=1, sticky="w", pady=3)

        self.lbl_spek1_edit = tk.Label(tab_edit, text="Spesifikasi 1:", bg="white")
        self.lbl_spek1_edit.grid(row=2, column=0, sticky="w", pady=3)
        self.entry_spek1_edit = tk.Entry(tab_edit, width=28)
        self.entry_spek1_edit.grid(row=2, column=1, sticky="w", pady=3)

        self.lbl_spek2_edit = tk.Label(tab_edit, text="Spesifikasi 2:", bg="white")
        self.lbl_spek2_edit.grid(row=3, column=0, sticky="w", pady=3)
        self.entry_spek2_edit = tk.Entry(tab_edit, width=28)
        self.entry_spek2_edit.grid(row=3, column=1, sticky="w", pady=3)

        tk.Label(tab_edit, text="Kondisi:", bg="white").grid(row=4, column=0, sticky="w", pady=3)
        self.combo_kondisi_edit = ttk.Combobox(tab_edit, values=DAFTAR_KONDISI, state="readonly", width=25)
        self.combo_kondisi_edit.current(0)
        self.combo_kondisi_edit.grid(row=4, column=1, sticky="w", pady=3)

        btn_edit = tk.Button(tab_edit, text="Simpan Perubahan", bg="#6f42c1", fg="white", width=22, command=self._aksi_edit_alat)
        btn_edit.grid(row=5, column=1, sticky="w", pady=6)

        self._set_form_edit_aktif(False)

        # Tambah Alat Tab
        tab_tambah = tk.Frame(notebook, bg="white", padx=15, pady=10)
        notebook.add(tab_tambah, text=" + Tambah Alat ")

        tk.Label(tab_tambah, text="Jenis Alat:", bg="white").grid(row=0, column=0, sticky="w", pady=3)
        self.combo_jenis_baru = ttk.Combobox(tab_tambah, values=["Alat Ukur", "Alat Elektronik"], state="readonly", width=25)
        self.combo_jenis_baru.current(0)
        self.combo_jenis_baru.grid(row=0, column=1, sticky="w", pady=3)
        self.combo_jenis_baru.bind("<<ComboboxSelected>>", self._ubah_label_spek)

        tk.Label(tab_tambah, text="Kode Alat:", bg="white").grid(row=1, column=0, sticky="w", pady=3)
        self.entry_kode_baru = tk.Entry(tab_tambah, width=28)
        self.entry_kode_baru.grid(row=1, column=1, sticky="w", pady=3)

        tk.Label(tab_tambah, text="Nama Alat:", bg="white").grid(row=2, column=0, sticky="w", pady=3)
        self.entry_nama_baru = tk.Entry(tab_tambah, width=28)
        self.entry_nama_baru.grid(row=2, column=1, sticky="w", pady=3)

        self.lbl_spek1 = tk.Label(tab_tambah, text="Satuan Ukur:", bg="white")
        self.lbl_spek1.grid(row=3, column=0, sticky="w", pady=3)
        self.entry_spek1 = tk.Entry(tab_tambah, width=28)
        self.entry_spek1.grid(row=3, column=1, sticky="w", pady=3)

        self.lbl_spek2 = tk.Label(tab_tambah, text="Akurasi:", bg="white")
        self.lbl_spek2.grid(row=4, column=0, sticky="w", pady=3)
        self.entry_spek2 = tk.Entry(tab_tambah, width=28)
        self.entry_spek2.grid(row=4, column=1, sticky="w", pady=3)

        btn_tambah = tk.Button(tab_tambah, text="Tambahkan ke Inventaris", bg="#343a40", fg="white", width=22, command=self._aksi_tambah_alat)
        btn_tambah.grid(row=5, column=1, sticky="w", pady=6)

        # Log Aktivitas Frame
        frame_log = tk.LabelFrame(
            frame_bawah, text=" Riwayat Log Aktivitas Alat Terpilih ",
            font=("Segoe UI", 10, "bold"), bg="#f4f6f9", padx=8, pady=8
        )
        frame_log.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.text_log = tk.Text(frame_log, width=42, height=13, state=tk.DISABLED, font=("Consolas", 9), bg="#ffffff")
        self.text_log.pack(fill=tk.BOTH, expand=True)

    def _refresh_tabel(self):
        selected = self.tree.selection()
        kode_lama = self.tree.item(selected[0])["values"][0] if selected else None

        for item in self.tree.get_children():
            self.tree.delete(item)

        for alat in self.daftar_alat:
            jenis, spek = alat.get_jenis_dan_spek()
            item_id = self.tree.insert(
                "", tk.END,
                values=(
                    alat.get_kode_alat(),
                    alat.get_nama_alat(),
                    jenis,
                    spek,
                    alat.get_kondisi(),
                    alat.get_status_pinjam()
                )
            )
            if kode_lama and str(alat.get_kode_alat()) == str(kode_lama):
                self.tree.selection_set(item_id)

    def _get_alat_terpilih(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Silakan pilih salah satu alat pada tabel terlebih dahulu!")
            return None
        kode = self.tree.item(selected[0])["values"][0]
        for alat in self.daftar_alat:
            if str(alat.get_kode_alat()) == str(kode):
                return alat
        return None

    def _on_pilih_baris(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        kode = self.tree.item(selected[0])["values"][0]
        for alat in self.daftar_alat:
            if str(alat.get_kode_alat()) == str(kode):
                teks_label = f"{alat.get_kode_alat()} - {alat.get_nama_alat()}"
                self.lbl_kode_pinjam.config(text=teks_label, fg="#1e3a5f")
                self.lbl_kode_kalibrasi.config(text=teks_label, fg="#1e3a5f")
                self.lbl_kode_rawat.config(text=teks_label, fg="#1e3a5f")
                self.lbl_kode_edit.config(text=teks_label, fg="#1e3a5f")
                self._tampilkan_log(alat)
                # Isi form edit hanya saat alat yang dipilih berganti,
                # supaya ketikan yang belum disimpan tidak tertimpa saat tabel di-refresh.
                if self._kode_form_edit != alat.get_kode_alat():
                    self._isi_form_edit(alat)
                break

    # ------------------------------------------------------------------
    # Fitur Edit Info Alat
    # ------------------------------------------------------------------
    def _set_form_edit_aktif(self, aktif, spek_aktif=True):
        state_umum = tk.NORMAL if aktif else tk.DISABLED
        state_spek = tk.NORMAL if (aktif and spek_aktif) else tk.DISABLED
        self.entry_nama_edit.config(state=state_umum)
        self.entry_spek1_edit.config(state=state_spek)
        self.entry_spek2_edit.config(state=state_spek)
        self.combo_kondisi_edit.config(state="readonly" if aktif else tk.DISABLED)

    def _isi_form_edit(self, alat):
        label1, label2 = alat.get_label_spek_edit()
        spek_aktif = label1 is not None
        nilai1, nilai2 = alat.get_nilai_spek_edit()

        self._set_form_edit_aktif(True, spek_aktif)

        self.entry_nama_edit.delete(0, tk.END)
        self.entry_nama_edit.insert(0, alat.get_nama_alat())

        self.lbl_spek1_edit.config(text=label1 or "Spesifikasi 1:")
        self.lbl_spek2_edit.config(text=label2 or "Spesifikasi 2:")

        # Entry harus NORMAL dulu supaya bisa diisi/dikosongkan
        for entry, nilai in ((self.entry_spek1_edit, nilai1), (self.entry_spek2_edit, nilai2)):
            entry.config(state=tk.NORMAL)
            entry.delete(0, tk.END)
            entry.insert(0, str(nilai))
            if not spek_aktif:
                entry.config(state=tk.DISABLED)

        self.combo_kondisi_edit.set(alat.get_kondisi())
        self._kode_form_edit = alat.get_kode_alat()

    def _aksi_edit_alat(self):
        alat = self._get_alat_terpilih()
        if not alat:
            return

        nama_baru = self.entry_nama_edit.get().strip()
        if not nama_baru:
            messagebox.showerror("Error", "Nama alat tidak boleh kosong.")
            return

        kondisi_baru = self.combo_kondisi_edit.get()
        spek1 = spek2 = None

        label1, _ = alat.get_label_spek_edit()
        if label1 is not None:
            spek1 = self.entry_spek1_edit.get().strip()
            spek2 = self.entry_spek2_edit.get().strip()
            if not spek1 or not spek2:
                messagebox.showerror("Error", "Kolom spesifikasi tidak boleh kosong.")
                return
            if isinstance(alat, AlatElektronik):
                try:
                    spek1 = int(spek1)
                except ValueError:
                    messagebox.showerror("Error", "Daya (Watt) harus berupa angka bulat!")
                    return

        perubahan = alat.edit_info(nama_baru, kondisi_baru, spek1, spek2)
        if not perubahan:
            messagebox.showinfo("Info", "Tidak ada perubahan yang perlu disimpan.")
            return

        simpan_inventaris(self.daftar_alat)
        self._refresh_tabel()
        self._tampilkan_log(alat)
        self._isi_form_edit(alat)
        self.lbl_kode_edit.config(text=f"{alat.get_kode_alat()} - {alat.get_nama_alat()}", fg="#1e3a5f")
        messagebox.showinfo("Berhasil", "Info alat berhasil diperbarui:\n- " + "\n- ".join(perubahan))

    # ------------------------------------------------------------------

    def _tampilkan_log(self, alat):
        self.text_log.config(state=tk.NORMAL)
        self.text_log.delete("1.0", tk.END)
        riwayat = alat.get_riwayat_log()
        if not riwayat:
            self.text_log.insert(tk.END, f"Belum ada catatan log untuk {alat.get_nama_alat()}.")
        else:
            for baris in riwayat:
                self.text_log.insert(tk.END, baris + "\n" + "-" * 42 + "\n")
        self.text_log.config(state=tk.DISABLED)

    def _aksi_pinjam(self):
        alat = self._get_alat_terpilih()
        if not alat:
            return
        peminjam = self.entry_peminjam.get().strip()
        if not peminjam:
            messagebox.showerror("Error", "Nama peminjam tidak boleh kosong.")
            return

        sukses, pesan = alat.catat_peminjaman(peminjam)
        if sukses:
            simpan_inventaris(self.daftar_alat)
            self.entry_peminjam.delete(0, tk.END)
            messagebox.showinfo("Sukses", pesan)
        else:
            messagebox.showerror("Gagal", pesan)
        self._refresh_tabel()
        self._tampilkan_log(alat)

    def _aksi_kembali(self):
        alat = self._get_alat_terpilih()
        if not alat:
            return
        kondisi = self.combo_kondisi_kembali.get()
        sukses, pesan = alat.catat_pengembalian(kondisi)
        if sukses:
            simpan_inventaris(self.daftar_alat)
            messagebox.showinfo("Sukses", pesan)
        else:
            messagebox.showwarning("Info", pesan)
        self._refresh_tabel()
        self._tampilkan_log(alat)

    def _aksi_kalibrasi(self):
        alat = self._get_alat_terpilih()
        if not alat:
            return
        petugas = self.entry_petugas_kal.get().strip()
        if not petugas:
            messagebox.showerror("Error", "Nama petugas kalibrasi wajib diisi.")
            return
        hasil = self.combo_hasil_kal.get()
        pesan = alat.catat_kalibrasi(hasil, petugas)
        simpan_inventaris(self.daftar_alat)
        self.entry_petugas_kal.delete(0, tk.END)
        messagebox.showinfo("Kalibrasi Tercatat", pesan)
        self._refresh_tabel()
        self._tampilkan_log(alat)
        self._isi_form_edit(alat)  # sinkronkan kondisi di form edit

    def _aksi_perawatan(self):
        alat = self._get_alat_terpilih()
        if not alat:
            return
        teknisi = self.entry_teknisi.get().strip()
        tindakan = self.entry_tindakan.get().strip()
        if not teknisi or not tindakan:
            messagebox.showerror("Error", "Nama teknisi dan tindakan perawatan wajib diisi.")
            return
        pesan = alat.catat_perawatan(tindakan, teknisi)
        simpan_inventaris(self.daftar_alat)
        self.entry_teknisi.delete(0, tk.END)
        self.entry_tindakan.delete(0, tk.END)
        messagebox.showinfo("Perawatan Tercatat", pesan)
        self._refresh_tabel()
        self._tampilkan_log(alat)
        self._isi_form_edit(alat)  # sinkronkan kondisi di form edit

    def _ubah_label_spek(self, event):
        if self.combo_jenis_baru.get() == "Alat Ukur":
            self.lbl_spek1.config(text="Satuan Ukur:")
            self.lbl_spek2.config(text="Akurasi:")
        else:
            self.lbl_spek1.config(text="Daya (Watt):")
            self.lbl_spek2.config(text="Tegangan:")

    def _aksi_tambah_alat(self):
        jenis = self.combo_jenis_baru.get()
        kode = self.entry_kode_baru.get().strip()
        nama = self.entry_nama_baru.get().strip()
        spek1 = self.entry_spek1.get().strip()
        spek2 = self.entry_spek2.get().strip()

        if not all([kode, nama, spek1, spek2]):
            messagebox.showerror("Error", "Semua kolom tambah alat wajib diisi!")
            return

        if any(str(a.get_kode_alat()).lower() == kode.lower() for a in self.daftar_alat):
            messagebox.showerror("Error", f"Kode alat '{kode}' sudah terdaftar!")
            return

        if jenis == "Alat Ukur":
            alat_baru = AlatUkur(kode, nama, spek1, spek2)
        else:
            try:
                daya = int(spek1)
            except ValueError:
                messagebox.showerror("Error", "Daya (Watt) harus berupa angka bulat!")
                return
            alat_baru = AlatElektronik(kode, nama, daya, spek2)

        self.daftar_alat.append(alat_baru)
        simpan_inventaris(self.daftar_alat)
        for entry in (self.entry_kode_baru, self.entry_nama_baru, self.entry_spek1, self.entry_spek2):
            entry.delete(0, tk.END)

        self._refresh_tabel()
        messagebox.showinfo("Berhasil", f"{nama} ({kode}) berhasil ditambahkan ke daftar alat.")


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiBengkelGUI(root)
    root.mainloop()