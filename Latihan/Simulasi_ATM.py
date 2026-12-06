
saldo = 3000000

while True:
    print("\n===== ATM SDT-D =====")
    print("1.Cek Saldo")
    print("2.Tarik Tunai")
    print("3.Setor Tunai")
    print("4.Keluar")
    print("=====================")

    pilihan = str(input("\nApa yang anda inginkan? "))

    if pilihan == 'cek saldo':
        print("Saldo Anda Sekarang")
        print("Rp.", saldo)

    elif pilihan == 'tarik tunai':
        tarik = int(input("Jumlah Yang Ingin Ditarik: "))

        if tarik <= 0:
            print("\nJumlah Tidak Valid")
            print("\nCoba Masukkan Nominal Yang Sesuai")

        elif tarik > saldo:
            print("\nSaldo Anda Tidak Cukup")
            print("\nCoba Masukkan Nominal Yang Sesuai")
        else:
            saldo -= tarik
            print("Sisa Saldo Anda Rp.", saldo)

    elif pilihan == 'setor tunai':
        setor = int(input("Jumlah Yang Ingin Disetor: "))

        if tarik <= 0:
            print("\nJumlah Tidak Valid")
            print("\nCoba Masukkan Nominal Yang Sesuai")

        else:
            saldo += setor
            print("Setor Tunai Berhasil")
            print("Saldo Anda Sekarang Adalah Rp.", saldo)

    elif pilihan == 'keluar':
        print("Terima Kasih Atas Kepercayaan Anda")
        break

    else:
        print("\nInput Tidak Valid")
