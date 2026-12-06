# 1. Inisialisasi header dan variabel awal
print("Warung Makan FoodLab PENS")
print("============================================================")

total_bayar = 0
jenis_makanan = 0

# 2. Perulangan utama untuk input pesanan
while True:
  jenis_makanan += 1

  # Perulangan validasi input harga dan jumlah
  while True:
    harga = int(input(f"Harga makanan ke-{jenis_makanan}: "))
    jumlah = int(input(f"Jumlah makanan ke-{jenis_makanan}: "))

    if harga > 0 and jumlah > 0:
      break
    else:
      print("Harga dan jumlah harus lebih besar dari 0.")

  # Akumulasi subtotal ke total bayar
  total_bayar += harga * jumlah

  # Konfirmasi lanjut pesan
  lanjut = input("Apakah masih ada makanan yang ingin dipesan? (y/t): ")
  if lanjut.lower() != "y":
    break

# 3. Cek status member dan kalkulasi diskon
is_member = input("Apakah Anda memiliki kartu member? (y/t): ")

if is_member.lower() == "y":
  diskon_persen = 10
  diskon = total_bayar * 0.10
  total_bayar -= diskon
else:
  diskon_persen = 0

# 4. Menampilkan ringkasan akhir
print("============================================================")
print(f"Jumlah jenis makanan yang dipesan: {jenis_makanan}")
print(f"Diskon member: {diskon_persen}%")
print(f"Total yang harus dibayar: Rp{int(total_bayar)}")