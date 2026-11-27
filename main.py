import datetime

# Data alat elektronik
nama_alat = []
daya_alat = []
jam_pakai = []
jumlah_alat = []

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
    {"kode": "R-3/TR ≥ 6.600 VA", "batas_daya": 6600,
     "tarif": 1699.53, "kategori": "Non-Subsidi"},
]

# Golongan tarif aktif (default: R-1/TR 1.300 VA)
golongan_aktif = golongan_tarif[3]["kode"]
batas_daya = golongan_tarif[3]["batas_daya"]
tarif = golongan_tarif[3]["tarif"]

# Faktor emisi listrik (nilai pendekatan, dapat disesuaikan)
FAKTOR_EMISI = 0.85      # kg CO2e/kWh
SERAPAN_POHON = 21.7     # kg CO2e yang diserap 1 pohon per tahun


# Membaca angka dari input (mendukung koma desimal)
def input_angka(pesan):
    while True:
        nilai = input(pesan).strip().replace(",", ".")

        try:
            return float(nilai)
        except ValueError:
            print("Masukkan angka yang valid!")


# 1. Menambahkan alat elektronik
def tambah_alat():
    nama = input("Nama alat elektronik: ")
    daya = float(input("Daya alat (Watt): "))
    jam = float(input("Lama pemakaian per hari (jam): "))
    jumlah = int(input("Jumlah alat: "))

    if daya <= 0 or jam < 0 or jam > 24 or jumlah <= 0:
        print("Data tidak valid!")
    else:
        nama_alat.append(nama)
        daya_alat.append(daya)
        jam_pakai.append(jam)
        jumlah_alat.append(jumlah)

        print("Alat berhasil ditambahkan!")
        validasi_beban_puncak()


# 4. Menampilkan daftar alat
def lihat_alat():
    if len(nama_alat) == 0:
        print("Belum ada alat yang dimasukkan.")
    else:
        print("\n=== DAFTAR ALAT ELEKTRONIK ===")

        for i in range(len(nama_alat)):
            print(i + 1, nama_alat[i],
                  "-", daya_alat[i], "Watt",
                  "-", jam_pakai[i], "jam/hari",
                  "-", jumlah_alat[i], "unit")


# 5. Menghitung konsumsi listrik
def hitung_listrik():
    if len(nama_alat) == 0:
        print("Belum ada data alat.")
    else:
        total = 0

        print("\n=== KONSUMSI LISTRIK ===")

        for i in range(len(nama_alat)):
            energi = (daya_alat[i] * jam_pakai[i]
                      *  jumlah_alat[i] * 30) / 1000

            total += energi

            print(nama_alat[i], ":", round(energi, 2), "kWh/bulan")

        print("Total konsumsi:", round(total, 2), "kWh/bulan")
        validasi_beban_puncak()


# Validasi beban puncak terhadap kapasitas daya terpasang
def validasi_beban_puncak():
    total_daya = 0

    for i in range(len(nama_alat)):
        total_daya += daya_alat[i] * jumlah_alat[i]

    print("\n=== VALIDASI BEBAN PUNCAK ===")
    print("Total daya bersamaan:", round(total_daya, 2), "Watt")
    print("Kapasitas daya terpasang:", batas_daya, "VA")

    if total_daya > batas_daya:
        print("PERINGATAN: total daya melebihi kapasitas MCB!")
        print("Kelebihan beban:", round(total_daya - batas_daya, 2), "Watt")
        print("Sebagian alat sebaiknya tidak dinyalakan bersamaan.")
    else:
        print("Status: aman. Sisa kapasitas:",
              round(batas_daya - total_daya, 2), "Watt")


# 6. Menghitung tagihan listrik
def hitung_tagihan():
    if len(nama_alat) == 0:
        print("Belum ada data alat.")
    else:
        total = 0

        for i in range(len(nama_alat)):
            energi = (daya_alat[i] * jam_pakai[i]
                      *  jumlah_alat[i] * 30) / 1000

            total += energi

        tagihan = total * tarif

        print("\n=== ESTIMASI TAGIHAN ===")
        print("Total energi:", round(total, 2), "kWh")
        print("Tarif listrik: Rp", tarif, "/kWh")
        print("Estimasi tagihan: Rp", round(tagihan))


# 7. Estimasi jejak karbon
def estimasi_jejak_karbon():
    if len(nama_alat) == 0:
        print("Belum ada data alat.")
    else:
        total_energi = 0
        total_emisi = 0

        print("\n=== ESTIMASI JEJAK KARBON ===")
        print("Faktor emisi:", FAKTOR_EMISI, "kg CO2e/kWh")

        for i in range(len(nama_alat)):
            energi = (daya_alat[i] * jam_pakai[i]
                      *  jumlah_alat[i] * 30) / 1000

            emisi = energi * FAKTOR_EMISI

            total_energi += energi
            total_emisi += emisi

            print(nama_alat[i],
                  ":", round(energi, 2), "kWh/bulan",
                  "->", round(emisi, 2), "kg CO2e/bulan")

        emisi_tahunan = total_emisi * 12
        pohon = emisi_tahunan / SERAPAN_POHON

        print("Total energi:", round(total_energi, 2), "kWh/bulan")
        print("Total emisi bulanan:", round(total_emisi, 2), "kg CO2e")
        print("Estimasi emisi tahunan:", round(emisi_tahunan, 2), "kg CO2e")
        print("Setara penyerapan:", round(pohon, 1), "pohon/tahun")


# 8. Menampilkan alat paling boros
def alat_terboros():
    if len(nama_alat) == 0:
        print("Belum ada data alat.")
    else:
        terbesar = 0
        posisi = 0

        for i in range(len(nama_alat)):
            energi = (daya_alat[i] * jam_pakai[i]
                      *  jumlah_alat[i] * 30) / 1000

            if energi > terbesar:
                terbesar = energi
                posisi = i

        print("\nAlat paling boros:", nama_alat[posisi])
        print("Konsumsi:", round(terbesar, 2), "kWh/bulan")


# 9. Simulasi penghematan
def simulasi():
    if len(nama_alat) == 0:
        print("Belum ada data alat.")
    else:
        lihat_alat()
        print("0. Batal")

        pilihan = input("Pilih nomor alat: ").strip()

        if pilihan == "0":
            print("Simulasi dibatalkan.")
        elif not pilihan.isdigit() or int(pilihan) < 1 or int(pilihan) > len(nama_alat):
            print("Pilihan tidak tersedia.")
        else:
            i = int(pilihan) - 1

            jam_baru = float(input("Masukkan jam pemakaian baru: "))

            if jam_baru < 0 or jam_baru > jam_pakai[i]:
                print("Jam baru tidak valid!")
            else:
                energi_lama = (daya_alat[i] * jam_pakai[i]
                               *  jumlah_alat[i] * 30) / 1000

                energi_baru = (daya_alat[i] * jam_baru
                               *  jumlah_alat[i] * 30) / 1000

                hemat = energi_lama - energi_baru

                print("Penghematan energi:", round(hemat, 2), "kWh/bulan")
                print("Penghematan biaya: Rp", round(hemat * tarif))
                print("Penghematan emisi:",
                      round(hemat * FAKTOR_EMISI, 2), "kg CO2e/bulan")


# 10. Membuat laporan
def laporan():
    total = 0

    for i in range(len(nama_alat)):
        energi = (daya_alat[i] * jam_pakai[i]
                  *  jumlah_alat[i] * 30) / 1000

        total += energi

    print("\n========== LAPORAN LISTRIK ==========")
    print("Tanggal:", datetime.datetime.now().strftime("%d-%m-%Y"))
    print("Jumlah jenis alat:", len(nama_alat))
    print("Golongan tarif:", golongan_aktif)
    print("Tarif listrik: Rp", tarif, "/kWh")
    print("Total konsumsi:", round(total, 2), "kWh/bulan")
    print("Emisi karbon:", round(total * FAKTOR_EMISI, 2), "kg CO2e/bulan")
    print("Estimasi emisi tahunan:",
          round(total * FAKTOR_EMISI * 12, 2), "kg CO2e")
    print("Estimasi tagihan: Rp", round(total * tarif))
    print("=====================================")


# 2. Mengedit alat elektronik
def edit_alat():
    if len(nama_alat) == 0:
        print("Belum ada data alat.")
    else:
        lihat_alat()
        print("0. Batal")

        pilihan = input("Pilih nomor alat yang ingin diedit: ").strip()

        if pilihan == "0":
            print("Edit dibatalkan.")
        elif not pilihan.isdigit() or int(pilihan) < 1 or int(pilihan) > len(nama_alat):
            print("Pilihan tidak tersedia.")
        else:
            i = int(pilihan) - 1

            print("\nKosongkan input jika tidak ingin mengubah data.")

            nama = input("Nama alat elektronik (" + nama_alat[i] + "): ")
            daya = input("Daya alat (Watt) (" + str(daya_alat[i]) + "): ")
            jam = input("Lama pemakaian per hari (jam) (" + str(jam_pakai[i]) + "): ")
            jumlah = input("Jumlah alat (" + str(jumlah_alat[i]) + "): ")

            # Gunakan data lama sebagai nilai awal
            nama_baru = nama if nama != "" else nama_alat[i]
            daya_baru = daya_alat[i]
            jam_baru = jam_pakai[i]
            jumlah_baru = jumlah_alat[i]

            if daya != "":
                daya_baru = float(daya)

            if jam != "":
                jam_baru = float(jam)

            if jumlah != "":
                jumlah_baru = int(jumlah)

            if daya_baru <= 0 or jam_baru < 0 or jam_baru > 24 or jumlah_baru <= 0:
                print("Data tidak valid, perubahan dibatalkan!")
            else:
                nama_alat[i] = nama_baru
                daya_alat[i] = daya_baru
                jam_pakai[i] = jam_baru
                jumlah_alat[i] = jumlah_baru

                print("Alat berhasil diperbarui!")
                validasi_beban_puncak()


# 3. Menghapus alat elektronik
def hapus_alat():
    if len(nama_alat) == 0:
        print("Belum ada data alat.")
    else:
        lihat_alat()
        print("0. Batal")

        pilihan = input("Pilih nomor alat yang ingin dihapus: ").strip()

        if pilihan == "0":
            print("Penghapusan dibatalkan.")
        elif not pilihan.isdigit() or int(pilihan) < 1 or int(pilihan) > len(nama_alat):
            print("Pilihan tidak tersedia.")
        else:
            i = int(pilihan) - 1
            konfirmasi = input("Yakin ingin menghapus " + nama_alat[i] + "? (y/n): ")

            if konfirmasi.lower() == "y":
                del nama_alat[i]
                del daya_alat[i]
                del jam_pakai[i]
                del jumlah_alat[i]

                print("Alat berhasil dihapus!")
            else:
                print("Penghapusan dibatalkan.")


# 11. Pengaturan golongan tarif PLN
def pengaturan_tarif():
    global golongan_aktif, batas_daya, tarif

    print("\n=== PILIH GOLONGAN TARIF PLN ===")
    print("Golongan aktif saat ini:", golongan_aktif)

    for i in range(len(golongan_tarif)):
        g = golongan_tarif[i]
        print(i + 1, g["kode"],
              "|", g["kategori"],
              "| Rp", g["tarif"], "/kWh")

    print("8. Tarif Kustom")
    print("0. Batal")

    pilihan = input("Pilih golongan tarif: ").strip()

    if pilihan == "0":
        print("Pengaturan tarif dibatalkan.")
    elif pilihan.isdigit() and 1 <= int(pilihan) <= len(golongan_tarif):
        g = golongan_tarif[int(pilihan) - 1]

        golongan_aktif = g["kode"]
        batas_daya = g["batas_daya"]
        tarif = g["tarif"]

        print("Tarif berhasil diubah!")
        print("Golongan aktif:", golongan_aktif)
        print("Batas daya:", batas_daya, "VA")
        print("Tarif: Rp", tarif, "/kWh")
    elif pilihan == "8":
        print("\nMasukkan tarif kustom:")
        batas_baru = input_angka("Batas daya (VA): ")
        tarif_baru = input_angka("Tarif per kWh (Rp): ")

        if batas_baru <= 0 or tarif_baru <= 0:
            print("Data tidak valid!")
        else:
            golongan_aktif = "Tarif Kustom"
            batas_daya = batas_baru
            tarif = tarif_baru

            print("Tarif kustom berhasil diterapkan!")
            print("Batas daya:", batas_daya, "VA")
            print("Tarif: Rp", tarif, "/kWh")
    else:
        print("Pilihan tidak tersedia.")


# PROGRAM UTAMA
def main():
    while True:
        print("\n===== HOME ENERGY SIMULATOR =====")
        print("Golongan aktif:", golongan_aktif)
        print("Batas daya:", batas_daya, "VA | Tarif: Rp", tarif, "/kWh")
        print("1. Tambah alat elektronik")
        print("2. Edit alat elektronik")
        print("3. Hapus alat elektronik")
        print("4. Lihat daftar alat")
        print("5. Hitung konsumsi listrik")
        print("6. Hitung estimasi tagihan")
        print("7. Estimasi jejak karbon")
        print("8. Lihat alat paling boros")
        print("9. Simulasi penghematan")
        print("10. Buat laporan")
        print("11. Pengaturan tarif PLN")
        print("12. Keluar")

        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            tambah_alat()
        elif pilihan == "2":
            edit_alat()
        elif pilihan == "3":
            hapus_alat()
        elif pilihan == "4":
            lihat_alat()
        elif pilihan == "5":
            hitung_listrik()
        elif pilihan == "6":
            hitung_tagihan()
        elif pilihan == "7":
            estimasi_jejak_karbon()
        elif pilihan == "8":
            alat_terboros()
        elif pilihan == "9":
            simulasi()
        elif pilihan == "10":
            laporan()
        elif pilihan == "11":
            pengaturan_tarif()
        elif pilihan == "12":
            print("Terima kasih telah menggunakan program!")
            break
        else:
            print("Pilihan tidak valid!")


main()
