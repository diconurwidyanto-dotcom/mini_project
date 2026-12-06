print("="*31)
print("Total Belanja Dan Status Member")
print("="*31)
print()
print("SISTEM PENJUALAN KOPERASI MERAH PUTIH")
print("Silahkan inputkan total belanja dan status member")
print()

total_belanjaan = int(input(f"Total Belanjaan Anda: Rp."))
status_pelanggan = str(input("Apakah Anda Memiliki Kartu Member: "))

if status_pelanggan.lower() == "ya":
    if (total_belanjaan >= 500000):
        diskon = 0.5
        total_diskon = total_belanjaan * 50 // 100
        total_akhir = total_belanjaan - total_diskon
        print(f"\nTotal Awal: {total_belanjaan:,} | Diskon: {diskon:.1%}")
        print(f"Total Akhir: Rp.{total_belanjaan:,}-    Rp.{total_diskon:,}") 
        print(f"Total yang harus anda bayar Rp.{total_akhir:,}")

    elif (total_belanjaan >= 250000):
        diskon = 0.25
        total_diskon = total_belanjaan * 25 // 100
        total_akhir = total_belanjaan - total_diskon
        print(f"\nTotal Awal: {total_belanjaan:,} | Diskon: {diskon:.1%}")
        print(f"Total Akhir: Rp.{total_belanjaan:,}-Rp.{total_diskon:,}") 
        print(f"Total yang harus anda bayar Rp.{total_akhir:,}")

    elif (total_belanjaan >= 100000):
        diskon = 0.05
        total_diskon = total_belanjaan * 5 // 100
        total_akhir = total_belanjaan - total_diskon
        print(f"\nTotal Awal: {total_belanjaan:,} | Diskon: {diskon:.1%}")
        print(f"Total Akhir: Rp.{total_belanjaan:,}-Rp.{total_diskon:,}") 
        print(f"Total yang harus anda bayar Rp.{total_akhir:,}")
             
    else:   
        print("\nMohon Maaf, Anda Belum Memenuhi Syarat Untuk Mendapatkan Diskon")     
        print(f"Total yang harus anda bayar Rp.{total_belanjaan:,}") 

else:
     print(f"\nTotal yang harus anda bayar Rp.{total_belanjaan:,}")     
