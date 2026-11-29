# Program Home Energy Consumption Simulator
# Spesifikasi : Simulasi konsumsi listrik rumah tangga untuk menghitung energi,
#               estimasi tagihan, jejak karbon, dan potensi penghematan.

# KAMUS
# FILE_DATA : str
# HARI_PER_BULAN : int
# FAKTOR_EMISI : float
# SERAPAN_POHON : float
# LEBAR_BAR : int
# golongan_tarif : list of dict
# tarif_aktif : dict
# alat_list : list of dict
# riwayat : dict

# ALGORITMA
import datetime
import json

FILE_DATA = "data_energi.json"
HARI_PER_BULAN = 30
FAKTOR_EMISI = 0.85   # kg CO2e/kWh
SERAPAN_POHON = 21.7  # kg CO2e yang diserap 1 pohon per tahun
LEBAR_BAR = 20

# Data referensi golongan tarif PLN
golongan_tarif = [
    {"kode": "R-1/TR 450 VA", "batas_daya": 450,
     "tarif": 415, "kategori": "Subsidi"},
    {"kode": "R-1/TR 900 VA (Subsidi)", "batas_daya": 900,
     "tarif": 605, "kategori": "Subsidi"},
    {"kode": "R-1/TR 900 VA (RTM/Non-Subsidi)", "batas_daya": 900,
     "tarif": 1352, "kategori": "Non-Subsidi"},
    {"kode": "R-1/TR 1.300 VA", "batas_daya": 1300,
     "tarif": 1444.70, "kategori": "Non-Subsidi"},
    {"kode": "R-1/TR 2.200 VA", "batas_daya": 2200,
     "tarif": 1444.70, "kategori": "Non-Subsidi"},
    {"kode": "R-2/TR 3.500 - 5.500 VA", "batas_daya": 5500,
     "tarif": 1699.53, "kategori": "Non-Subsidi"},
    {"kode": "R-3/TR >= 6.600 VA", "batas_daya": 6600,
     "tarif": 1699.53, "kategori": "Non-Subsidi"},
]

# Golongan aktif (default: R-1/TR 1.300 VA)
tarif_aktif = {
    "kode": golongan_tarif[3]["kode"],
    "batas_daya": golongan_tarif[3]["batas_daya"],
    "tarif": golongan_tarif[3]["tarif"],
}

# Daftar alat: setiap alat berupa dictionary {nama, daya, jam, jumlah}
alat_list = []

# Catatan aktivitas pengguna selama sesi (untuk ringkasan saat keluar)
riwayat = {"ditambah": 0, "diubah": 0, "dihapus": 0, "simulasi": []}


def format_angka(nilai, desimal=2):
    """Format angka gaya Indonesia: 1.234,50"""
    teks = f"{nilai:,.{desimal}f}"
    return teks.replace(",", "#").replace(".", ",").replace("#", ".")


def format_umum(nilai):
    """Tanpa desimal jika bilangan bulat, selain itu 2 desimal."""
    if float(nilai).is_integer():
        return format_angka(nilai, 0)
    return format_angka(nilai, 2)


def format_rupiah(nilai):
    return "Rp" + format_angka(nilai, 0)


def input_angka(pesan, minimum=None, maksimum=None, boleh_kosong=False):
    """Membaca angka (koma atau titik desimal) sampai valid.
    Mengembalikan None jika boleh_kosong dan pengguna mengosongkan input."""
    while True:
        teks = input(pesan).strip().replace(",", ".")
        if teks == "" and boleh_kosong:
            return None
        try:
            nilai = float(teks)
        except ValueError:
            print("Masukkan angka yang valid!")
            continue
        if nilai in (float("inf"), float("-inf")):
            print("Masukkan angka yang valid!")
            continue
        if minimum is not None and nilai < minimum:
            if maksimum is not None:
                print(f"Nilai harus antara {format_umum(minimum)} dan {format_umum(maksimum)}!")
            else:
                print(f"Nilai minimal {format_umum(minimum)}!")
            continue
        if maksimum is not None and nilai > maksimum:
            if minimum is not None:
                print(f"Nilai harus antara {format_umum(minimum)} dan {format_umum(maksimum)}!")
            else:
                print(f"Nilai maksimal {format_umum(maksimum)}!")
            continue
        return nilai


def input_bulat(pesan, minimum=None, maksimum=None, boleh_kosong=False):
    """Seperti input_angka, tetapi hanya menerima bilangan bulat."""
    while True:
        nilai = input_angka(pesan, minimum, maksimum, boleh_kosong)
        if nilai is None:
            return None
        if nilai.is_integer():
            return int(nilai)
        print("Masukkan bilangan bulat!")


def input_nama(pesan):
    while True:
        nama = input(pesan).strip()
        if nama != "":
            return nama
        print("Nama tidak boleh kosong!")


def ada_alat():
    if len(alat_list) == 0:
        print("Belum ada data alat. Tambahkan alat dulu (menu 1) atau muat data contoh (menu 12).")
        return False
    return True


def hitung_energi(alat):
    """Energi satu alat dalam kWh per bulan: P x t x n x d / 1000."""
    return alat["daya"] * alat["jam"] * alat["jumlah"] * HARI_PER_BULAN / 1000


def total_energi(daftar):
    return sum(hitung_energi(alat) for alat in daftar)


def total_daya(daftar):
    """Total daya jika semua alat menyala bersamaan (Watt)."""
    return sum(alat["daya"] * alat["jumlah"] for alat in daftar)


def hitung_tagihan(energi_kwh):
    return energi_kwh * tarif_aktif["tarif"]


def hitung_emisi(energi_kwh):
    return energi_kwh * FAKTOR_EMISI


def lihat_alat(daftar=None):
    if daftar is None:
        daftar = alat_list
    if len(daftar) == 0:
        print("Belum ada alat yang dimasukkan.")
        return
    print("\n=== DAFTAR ALAT ELEKTRONIK ===")
    for no, alat in enumerate(daftar, start=1):
        print(f"{no}. {alat['nama']} - {format_umum(alat['daya'])} Watt"
              f" - {format_umum(alat['jam'])} jam/hari - {alat['jumlah']} unit")


def pilih_alat(daftar, pesan):
    """Menampilkan daftar dan meminta nomor. Mengembalikan indeks, atau None jika batal."""
    lihat_alat(daftar)
    print("0. Batal")
    nomor = input_bulat(pesan, 0, len(daftar))
    if not nomor:
        return None
    return nomor - 1


def tambah_alat():
    print("\n=== TAMBAH ALAT ===")
    nama = input_nama("Nama alat elektronik: ")
    daya = input_angka("Daya alat (Watt): ", minimum=1)
    jam = input_angka("Lama pemakaian per hari (jam, 0-24): ", 0, 24)
    jumlah = input_bulat("Jumlah alat: ", minimum=1)
    alat_list.append({"nama": nama, "daya": daya, "jam": jam, "jumlah": jumlah})
    riwayat["ditambah"] += 1
    print("Alat berhasil ditambahkan!")
    validasi_beban_puncak()


def edit_alat():
    if not ada_alat():
        return
    i = pilih_alat(alat_list, "Pilih nomor alat yang ingin diedit: ")
    if i is None:
        print("Edit dibatalkan.")
        return
    alat = alat_list[i]
    print("\nKosongkan input jika tidak ingin mengubah data.")
    nama = input(f"Nama alat elektronik ({alat['nama']}): ").strip()
    daya = input_angka(f"Daya alat (Watt) ({format_umum(alat['daya'])}): ",
                       minimum=1, boleh_kosong=True)
    jam = input_angka(f"Lama pemakaian per hari (jam) ({format_umum(alat['jam'])}): ",
                      minimum=0, maksimum=24, boleh_kosong=True)
    jumlah = input_bulat(f"Jumlah alat ({alat['jumlah']}): ",
                         minimum=1, boleh_kosong=True)
    if nama == "" and daya is None and jam is None and jumlah is None:
        print("Tidak ada perubahan.")
        return
    if nama != "":
        alat["nama"] = nama
    if daya is not None:
        alat["daya"] = daya
    if jam is not None:
        alat["jam"] = jam
    if jumlah is not None:
        alat["jumlah"] = jumlah
    riwayat["diubah"] += 1
    print("Alat berhasil diperbarui!")
    validasi_beban_puncak()


def hapus_alat():
    if not ada_alat():
        return
    i = pilih_alat(alat_list, "Pilih nomor alat yang ingin dihapus: ")
    if i is None:
        print("Penghapusan dibatalkan.")
        return
    konfirmasi = input(f"Yakin ingin menghapus {alat_list[i]['nama']}? (y/n): ").strip().lower()
    if konfirmasi == "y":
        del alat_list[i]
        riwayat["dihapus"] += 1
        print("Alat berhasil dihapus!")
    else:
        print("Penghapusan dibatalkan.")


def muat_data_contoh():
    if len(alat_list) > 0:
        konfirmasi = input("Data alat saat ini akan DITIMPA. Lanjutkan? (y/n): ").strip().lower()
        if konfirmasi != "y":
            print("Dibatalkan.")
            return
    alat_list.clear()
    alat_list.extend([
        {"nama": "AC", "daya": 500, "jam": 8, "jumlah": 1},
        {"nama": "Kulkas", "daya": 60, "jam": 24, "jumlah": 1},
        {"nama": "Mesin cuci", "daya": 350, "jam": 1, "jumlah": 1},
        {"nama": "TV", "daya": 100, "jam": 5, "jumlah": 1},
        {"nama": "Lampu LED", "daya": 10, "jam": 6, "jumlah": 8},
    ])
    print("Data contoh dimuat (5 alat).")


def validasi_beban_puncak():
    kapasitas = tarif_aktif["batas_daya"]
    daya_total = total_daya(alat_list)
    print("\n=== VALIDASI BEBAN PUNCAK ===")
    print("(Asumsi: semua alat menyala bersamaan, faktor daya = 1)")
    print("Total daya bersamaan:", format_umum(daya_total), "Watt")
    print("Kapasitas daya terpasang:", format_umum(kapasitas), "VA")
    if daya_total > kapasitas:
        print("PERINGATAN: total daya melebihi kapasitas MCB!")
        print("Kelebihan beban:", format_umum(daya_total - kapasitas), "Watt")
        print("Sebagian alat sebaiknya tidak dinyalakan bersamaan.")
    else:
        print("Status: aman. Sisa kapasitas:", format_umum(kapasitas - daya_total), "Watt")


def tampilkan_konsumsi():
    if not ada_alat():
        return
    print("\n=== KONSUMSI LISTRIK ===")
    for alat in alat_list:
        print(f"{alat['nama']} : {format_angka(hitung_energi(alat))} kWh/bulan")
    print("Total konsumsi:", format_angka(total_energi(alat_list)), "kWh/bulan")
    validasi_beban_puncak()


def tampilkan_tagihan():
    if not ada_alat():
        return
    energi = total_energi(alat_list)
    print("\n=== ESTIMASI TAGIHAN ===")
    print("Total energi:", format_angka(energi), "kWh")
    print(f"Tarif listrik: Rp{format_umum(tarif_aktif['tarif'])}/kWh")
    print("Estimasi tagihan:", format_rupiah(hitung_tagihan(energi)))
    print("(Belum termasuk pajak penerangan jalan dan komponen lain.)")


def ranking_konsumsi():
    if not ada_alat():
        return
    total = total_energi(alat_list)
    if total == 0:
        print("Total konsumsi 0 kWh, tidak ada yang bisa di-ranking.")
        return
    urut = sorted(alat_list, key=hitung_energi, reverse=True)
    print("\n=== RANKING KONSUMSI LISTRIK (boros -> hemat) ===")
    for no, alat in enumerate(urut, start=1):
        energi = hitung_energi(alat)
        persen = energi / total * 100
        bar = "█" * round(persen / 100 * LEBAR_BAR)
        print(f"{no}. {alat['nama']:<18} {format_angka(energi):>9} kWh "
              f"{format_angka(persen, 1):>6}%  {bar}")
    teratas = urut[0]
    persen_teratas = hitung_energi(teratas) / total * 100
    print(f"\n{teratas['nama']} menyumbang {format_angka(persen_teratas, 1)}% "
          "dari total konsumsi.")
    if persen_teratas >= 40:
        print("Perlu perhatian: alat ini prioritas utama untuk penghematan.")


def estimasi_jejak_karbon():
    if not ada_alat():
        return
    print("\n=== ESTIMASI JEJAK KARBON ===")
    print("Faktor emisi:", format_umum(FAKTOR_EMISI), "kg CO2e/kWh")
    for alat in alat_list:
        energi = hitung_energi(alat)
        print(f"{alat['nama']} : {format_angka(energi)} kWh/bulan"
              f" -> {format_angka(hitung_emisi(energi))} kg CO2e/bulan")
    energi_total = total_energi(alat_list)
    emisi_bulanan = hitung_emisi(energi_total)
    emisi_tahunan = emisi_bulanan * 12
    print("Total energi:", format_angka(energi_total), "kWh/bulan")
    print("Total emisi bulanan:", format_angka(emisi_bulanan), "kg CO2e")
    print("Estimasi emisi tahunan:", format_angka(emisi_tahunan), "kg CO2e")
    print("Setara penyerapan:", format_angka(emisi_tahunan / SERAPAN_POHON, 1), "pohon/tahun")


def tampilkan_hasil_simulasi(skenario, perubahan):
    energi_lama = total_energi(alat_list)
    energi_baru = total_energi(skenario)
    tagihan_lama = hitung_tagihan(energi_lama)
    tagihan_baru = hitung_tagihan(energi_baru)
    selisih_kwh = energi_lama - energi_baru
    selisih_rp = tagihan_lama - tagihan_baru
    persen = selisih_kwh / energi_lama * 100 if energi_lama > 0 else 0

    print("\n=== HASIL SIMULASI WHAT-IF ===")
    print("Perubahan yang disimulasikan:")
    for teks in perubahan:
        print(" -", teks)
    print(f"\n{'':<18}{'Sebelum':>14}{'Sesudah':>14}")
    print(f"{'Konsumsi (kWh)':<18}{format_angka(energi_lama):>14}{format_angka(energi_baru):>14}")
    print(f"{'Tagihan':<18}{format_rupiah(tagihan_lama):>14}{format_rupiah(tagihan_baru):>14}")
    print(f"{'Emisi (kg CO2e)':<18}{format_angka(hitung_emisi(energi_lama)):>14}"
          f"{format_angka(hitung_emisi(energi_baru)):>14}")
    if selisih_kwh >= 0:
        print(f"\nPotensi penghematan: {format_angka(selisih_kwh)} kWh"
              f" = {format_rupiah(selisih_rp)}/bulan ({format_angka(persen, 1)}%)")
    else:
        print(f"\nPerhatian: skenario ini MENAIKKAN konsumsi {format_angka(-selisih_kwh)} kWh"
              f" (+{format_rupiah(-selisih_rp)}/bulan).")
    print("(Data asli tidak diubah oleh simulasi.)")

    riwayat["simulasi"].append(
        f"{len(perubahan)} perubahan -> selisih {format_angka(selisih_kwh)} kWh"
        f" / {format_rupiah(selisih_rp)} per bulan")


def simulasi():
    if not ada_alat():
        return
    skenario = [dict(alat) for alat in alat_list]  # salinan, data asli aman
    perubahan = []
    while True:
        print("\n=== SIMULASI WHAT-IF ===")
        print("Perubahan dalam skenario saat ini:", len(perubahan))
        print("1. Ubah jam pemakaian suatu alat (mis. AC 8 jam -> 6 jam)")
        print("2. Ubah daya suatu alat (mis. lampu 18 W -> LED 9 W)")
        print("3. Lihat hasil simulasi")
        print("0. Batalkan simulasi")
        pilihan = input("Pilih: ").strip()
        if pilihan == "0":
            print("Simulasi dibatalkan.")
            return
        elif pilihan == "1":
            i = pilih_alat(skenario, "Pilih nomor alat: ")
            if i is not None:
                jam_baru = input_angka(
                    f"Jam pemakaian baru untuk {skenario[i]['nama']} (0-24): ", 0, 24)
                perubahan.append(f"{skenario[i]['nama']}: {format_umum(skenario[i]['jam'])}"
                                 f" -> {format_umum(jam_baru)} jam/hari")
                skenario[i]["jam"] = jam_baru
        elif pilihan == "2":
            i = pilih_alat(skenario, "Pilih nomor alat: ")
            if i is not None:
                daya_baru = input_angka(
                    f"Daya baru untuk {skenario[i]['nama']} (Watt): ", minimum=1)
                perubahan.append(f"{skenario[i]['nama']}: {format_umum(skenario[i]['daya'])}"
                                 f" -> {format_umum(daya_baru)} Watt")
                skenario[i]["daya"] = daya_baru
        elif pilihan == "3":
            if len(perubahan) == 0:
                print("Belum ada perubahan. Lakukan minimal satu perubahan dulu.")
            else:
                tampilkan_hasil_simulasi(skenario, perubahan)
                return
        else:
            print("Pilihan tidak valid!")


def laporan():
    if not ada_alat():
        return
    energi = total_energi(alat_list)
    emisi = hitung_emisi(energi)
    boros = max(alat_list, key=hitung_energi)
    print("\n========== LAPORAN LISTRIK ==========")
    print("Tanggal:", datetime.datetime.now().strftime("%d-%m-%Y"))
    print("Jumlah jenis alat:", len(alat_list))
    print("Golongan tarif:", tarif_aktif["kode"])
    print(f"Tarif listrik: Rp{format_umum(tarif_aktif['tarif'])}/kWh")
    print("Total konsumsi:", format_angka(energi), "kWh/bulan")
    print("Estimasi tagihan:", format_rupiah(hitung_tagihan(energi)))
    print("Emisi karbon:", format_angka(emisi), "kg CO2e/bulan")
    print("Estimasi emisi tahunan:", format_angka(emisi * 12), "kg CO2e")
    print("Alat paling boros:", boros["nama"],
          f"({format_angka(hitung_energi(boros))} kWh/bulan)")
    print("=====================================")


def ringkasan_sesi():
    print("\n========== RINGKASAN SESI ==========")
    print("Alat ditambahkan :", riwayat["ditambah"])
    print("Alat diubah      :", riwayat["diubah"])
    print("Alat dihapus     :", riwayat["dihapus"])
    print("Simulasi dijalankan:", len(riwayat["simulasi"]))
    for no, teks in enumerate(riwayat["simulasi"], start=1):
        print(f"  {no}. {teks}")
    if len(alat_list) > 0:
        laporan()
    else:
        print("Tidak ada data alat pada sesi ini.")


def pengaturan_tarif():
    print("\n=== PILIH GOLONGAN TARIF PLN ===")
    print("Golongan aktif saat ini:", tarif_aktif["kode"])
    for no, g in enumerate(golongan_tarif, start=1):
        print(f"{no}. {g['kode']} | {g['kategori']} | Rp{format_umum(g['tarif'])}/kWh")
    nomor_kustom = len(golongan_tarif) + 1
    print(f"{nomor_kustom}. Tarif Kustom")
    print("0. Batal")
    pilihan = input_bulat("Pilih golongan tarif: ", 0, nomor_kustom)
    if not pilihan:
        print("Pengaturan tarif dibatalkan.")
    elif pilihan == nomor_kustom:
        print("\nMasukkan tarif kustom:")
        batas_baru = input_angka("Batas daya (VA): ", minimum=1)
        tarif_baru = input_angka("Tarif per kWh (Rp): ", minimum=1)
        tarif_aktif.update({"kode": "Tarif Kustom", "batas_daya": batas_baru, "tarif": tarif_baru})
        print("Tarif kustom berhasil diterapkan!")
    else:
        g = golongan_tarif[pilihan - 1]
        tarif_aktif.update({"kode": g["kode"], "batas_daya": g["batas_daya"], "tarif": g["tarif"]})
        print("Tarif berhasil diubah!")
    print("Golongan aktif:", tarif_aktif["kode"])
    print("Batas daya:", format_umum(tarif_aktif["batas_daya"]), "VA")
    print(f"Tarif: Rp{format_umum(tarif_aktif['tarif'])}/kWh")


def alat_valid(alat):
    """Cek apakah data alat dari file bentuknya benar."""
    try:
        return (isinstance(alat["nama"], str) and alat["nama"] != ""
                and alat["daya"] >= 1
                and 0 <= alat["jam"] <= 24
                and int(alat["jumlah"]) == alat["jumlah"] and alat["jumlah"] >= 1)
    except (KeyError, TypeError):
        return False


def simpan_data():
    data = {"alat": alat_list, "tarif": tarif_aktif}
    try:
        with open(FILE_DATA, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Data tersimpan di {FILE_DATA}.")
    except OSError:
        print("Gagal menyimpan data ke file.")


def muat_data():
    try:
        with open(FILE_DATA, "r", encoding="utf-8") as f:
            data = json.load(f)
        alat_baru = [a for a in data["alat"] if alat_valid(a)]
        tarif = data["tarif"]
        if not (tarif["batas_daya"] > 0 and tarif["tarif"] > 0):
            raise ValueError
        tarif_aktif.update({"kode": str(tarif["kode"]),
                            "batas_daya": tarif["batas_daya"],
                            "tarif": tarif["tarif"]})
        alat_list.clear()
        alat_list.extend(alat_baru)
        print(f"Data sebelumnya dimuat: {len(alat_list)} alat.")
    except FileNotFoundError:
        pass  # pertama kali dijalankan, belum ada file
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        print("File data rusak atau tidak terbaca. Memulai dengan data kosong.")


def tampilkan_menu():
    print("\n===== HOME ENERGY SIMULATOR =====")
    print("Golongan aktif:", tarif_aktif["kode"])
    print(f"Batas daya: {format_umum(tarif_aktif['batas_daya'])} VA"
          f" | Tarif: Rp{format_umum(tarif_aktif['tarif'])}/kWh")
    print("1.  Tambah alat elektronik")
    print("2.  Edit alat elektronik")
    print("3.  Hapus alat elektronik")
    print("4.  Lihat daftar alat")
    print("5.  Hitung konsumsi listrik")
    print("6.  Hitung estimasi tagihan")
    print("7.  Ranking konsumsi alat")
    print("8.  Estimasi jejak karbon")
    print("9.  Simulasi What-If")
    print("10. Buat laporan")
    print("11. Pengaturan tarif PLN")
    print("12. Muat data contoh")
    print("13. Keluar")


def main():
    menu = {
        "1": tambah_alat,
        "2": edit_alat,
        "3": hapus_alat,
        "4": lihat_alat,
        "5": tampilkan_konsumsi,
        "6": tampilkan_tagihan,
        "7": ranking_konsumsi,
        "8": estimasi_jejak_karbon,
        "9": simulasi,
        "10": laporan,
        "11": pengaturan_tarif,
        "12": muat_data_contoh,
    }
    muat_data()
    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "13":
            ringkasan_sesi()
            simpan_data()
            print("Terima kasih telah menggunakan program!")
            break
        elif pilihan in menu:
            menu[pilihan]()
        else:
            print("Pilihan tidak valid! Masukkan angka 1-13.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan. Menyimpan data...")
        simpan_data()
