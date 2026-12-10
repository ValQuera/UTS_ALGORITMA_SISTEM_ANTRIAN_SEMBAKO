class Warga:
    def __init__(self, nik, nama, desil, nomor_antrian):
        self.nik = nik
        self.nama = nama
        self.desil = desil  # 1 (Prioritas Tertinggi) s/d 4
        self.nomor_antrian = nomor_antrian
        self.status = "Menunggu"

    def __repr__(self):
        return f"[{self.nomor_antrian}] NIK: {self.nik} | Nama: {self.nama} | Desil: {self.desil} | Status: {self.status}"


# ==========================================
# 1. STRUKTUR DATA QUEUE (PRIORITY QUEUE)
# ==========================================
class PriorityQueueSembako:
    def __init__(self):
        self.queue = []

    def is_empty(self):
        return len(self.queue) == 0

    def enqueue(self, warga):
        """Memasukkan warga ke antrian berdasarkan prioritas Desil (1 paling depan)."""
        if self.is_empty():
            self.queue.append(warga)
            return

        inserted = False
        for i in range(len(self.queue)):
            # Desil lebih kecil mendapat prioritas lebih dulu
            # Jika desil sama, yang datang lebih dulu tetap di depan (< bukan <=)
            if warga.desil < self.queue[i].desil:
                self.queue.insert(i, warga)
                inserted = True
                break
        
        if not inserted:
            self.queue.append(warga)

    def dequeue(self):
        """Memanggil warga di urutan paling depan."""
        if self.is_empty():
            return None
        warga = self.queue.pop(0)
        warga.status = "Selesai"
        return warga

    def peek(self):
        """Melihat antrian paling depan tanpa menghapusnya."""
        if self.is_empty():
            return None
        return self.queue[0]

    def get_all(self):
        return self.queue


# ==========================================
# 2. STRUKTUR DATA STACK (RIWAYAT / UNDO)
# ==========================================
class StackRiwayat:
    def __init__(self):
        self.items = []

    def is_empty(self):
        return len(self.items) == 0

    def push(self, warga):
        """Menyimpan data warga yang baru dipanggil ke dalam tumpukan riwayat."""
        self.items.append(warga)

    def pop(self):
        """Mengambil data terakhir yang dipanggil (untuk fitur Undo/Panggil Ulang)."""
        if self.is_empty():
            return None
        return self.items.pop()

    def get_all(self):
        # Mengembalikan dari yang paling baru masuk (Top of Stack)
        return self.items[::-1]


# ==========================================
# 3. ALGORITMA SORTING (MERGE SORT MANUAL)
# ==========================================
def merge_sort_warga(data_list, key="nik"):
    """Mengurutkan list objek Warga secara manual menggunakan Merge Sort."""
    if len(data_list) <= 1:
        return data_list

    mid = len(data_list) // 2
    left_half = merge_sort_warga(data_list[:mid], key)
    right_half = merge_sort_warga(data_list[mid:], key)

    return _merge(left_half, right_half, key)

def _merge(left, right, key):
    sorted_list = []
    i = j = 0

    while i < len(left) and j < len(right):
        val_left = getattr(left[i], key)
        val_right = getattr(right[j], key)

        if val_left <= val_right:
            sorted_list.append(left[i])
            i += 1
        else:
            sorted_list.append(right[j])
            j += 1

    while i < len(left):
        sorted_list.append(left[i])
        i += 1

    while j < len(right):
        sorted_list.append(right[j])
        j += 1

    return sorted_list


# ==========================================
# 4. ALGORITMA SEARCHING (BINARY & LINEAR)
# ==========================================
def binary_search_nik(data_list, target_nik):
    """Mencari warga berdasarkan NIK (Data wajib di-sort terlebih dahulu)."""
    sorted_data = merge_sort_warga(data_list, key="nik")
    low = 0
    high = len(sorted_data) - 1

    while low <= high:
        mid = (low + high) // 2
        if sorted_data[mid].nik == target_nik:
            return sorted_data[mid]
        elif sorted_data[mid].nik < target_nik:
            low = mid + 1
        else:
            high = mid - 1
    return None

def linear_search_nama(data_list, keyword_nama):
    """Mencari warga berdasarkan potongan nama (case-insensitive)."""
    hasil = []
    keyword = keyword_nama.lower()
    for warga in data_list:
        if keyword in warga.nama.lower():
            hasil.append(warga)
    return hasil


# ==========================================
# 5. CONTROLLER / CORE ENGINE SISTEM
# ==========================================
class SistemAntrianSembako:
    def __init__(self):
        self.antrian = PriorityQueueSembako()
        self.riwayat_panggilan = StackRiwayat()
        self.database_warga = []  # Menyimpan seluruh pendaftar hari ini
        self.counter_antrian = 1

    def daftar_warga(self, nik, nama, desil):
        # Cek duplikasi NIK menggunakan Binary Search
        if binary_search_nik(self.database_warga, nik) is not None:
            return False, f"Gagal: NIK {nik} sudah terdaftar!"

        if desil not in [1, 2, 3, 4]:
            return False, "Gagal: Kategori Desil harus antara 1 sampai 4!"

        no_antrian = f"D{desil}-{self.counter_antrian:03d}"
        self.counter_antrian += 1

        warga_baru = Warga(nik, nama, desil, no_antrian)
        self.database_warga.append(warga_baru)
        self.antrian.enqueue(warga_baru)
        return True, f"Berhasil mendaftar! Nomor Antrian: {no_antrian}"

    def panggil_berikutnya(self):
        warga = self.antrian.dequeue()
        if warga is None:
            return None, "Antrian kosong."
        
        self.riwayat_panggilan.push(warga)
        return warga, f"Memanggil: {warga.nama} ({warga.nomor_antrian}) - Desil {warga.desil}"

    def undo_panggilan(self):
        """Mengembalikan warga terakhir yang dipanggil ke dalam antrian prioritas."""
        warga = self.riwayat_panggilan.pop()
        if warga is None:
            return False, "Tidak ada riwayat panggilan untuk dibatalkan."
        
        warga.status = "Menunggu (Dipanggil Ulang)"
        self.antrian.enqueue(warga)
        return True, f"Undo berhasil: {warga.nama} ({warga.nomor_antrian}) dikembalikan ke antrian."


# ==========================================
# SIMULASI PENGUJIAN BACKEND (CLI)
# ==========================================
if __name__ == "__main__":
    sistem = SistemAntrianSembako()

    # Seed data awal untuk simulasi
    sistem.daftar_warga("747101001", "Budi Santoso", 3)
    sistem.daftar_warga("747101002", "Siti Aminah", 1)   # Desil 1 (Harus maju paling depan)
    sistem.daftar_warga("747101003", "Ahmad Dahlan", 2)
    sistem.daftar_warga("747101004", "Dewi Lestari", 1)  # Desil 1 (Di belakang Siti Aminah)

    while True:
        print("\n=== BACKEND ANTRIAN SEMBAKO (BERBASIS DESIL) ===")
        print("1. Daftar Antrian Baru")
        print("2. Lihat Antrian Aktif (Priority Queue)")
        print("3. Panggil Antrian Berikutnya (Dequeue -> Push Stack)")
        print("4. Undo Panggilan Terakhir (Pop Stack -> Enqueue)")
        print("5. Cari Warga (Binary Search NIK / Linear Search Nama)")
        print("6. Lihat Semua Data Terurut (Merge Sort)")
        print("7. Lihat Riwayat Panggilan (Stack)")
        print("0. Keluar")

        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            nik = input("Masukkan NIK: ")
            nama = input("Masukkan Nama: ")
            try:
                desil = int(input("Masukkan Desil (1-4): "))
                sukses, pesan = sistem.daftar_warga(nik, nama, desil)
                print(pesan)
            except ValueError:
                print("Desil harus berupa angka!")

        elif pilihan == "2":
            print("\n--- DAFTAR ANTRIAN SAAT INI ---")
            daftar = sistem.antrian.get_all()
            if not daftar:
                print("Antrian kosong.")
            for idx, w in enumerate(daftar, 1):
                print(f"{idx}. {w}")

        elif pilihan == "3":
            warga, pesan = sistem.panggil_berikutnya()
            print(f"\n>> {pesan}")

        elif pilihan == "4":
            sukses, pesan = sistem.undo_panggilan()
            print(f"\n>> {pesan}")

        elif pilihan == "5":
            metode = input("Cari berdasarkan (1) NIK [Binary Search] atau (2) Nama [Linear Search]: ")
            if metode == "1":
                target = input("Masukkan NIK yang dicari: ")
                hasil = binary_search_nik(sistem.database_warga, target)
                print("Hasil:", hasil if hasil else "Data tidak ditemukan.")
            elif metode == "2":
                target = input("Masukkan Nama yang dicari: ")
                hasil = linear_search_nama(sistem.database_warga, target)
                if hasil:
                    for h in hasil:
                        print("Hasil:", h)
                else:
                    print("Data tidak ditemukan.")

        elif pilihan == "6":
            kriteria = input("Urutkan berdasarkan (1) NIK, (2) Nama, (3) Desil: ")
            key_map = {"1": "nik", "2": "nama", "3": "desil"}
            if kriteria in key_map:
                terurut = merge_sort_warga(sistem.database_warga, key=key_map[kriteria])
                print(f"\n--- DATA TERURUT BERDASARKAN {key_map[kriteria].upper()} ---")
                for w in terurut:
                    print(w)

        elif pilihan == "7":
            print("\n--- RIWAYAT PANGGILAN (TOP TO BOTTOM) ---")
            riwayat = sistem.riwayat_panggilan.get_all()
            if not riwayat:
                print("Belum ada warga yang dipanggil.")
            for w in riwayat:
                print(w)

        elif pilihan == "0":
            break
        else:
            print("Pilihan tidak valid.")