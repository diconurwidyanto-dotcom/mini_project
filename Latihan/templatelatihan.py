try:                                            #   kode input ketika user memasukkan suatu kata kunci
    nama = (input("Masukkan Nama: "))           #   suatu input yang menjadi variabel
    jurusan = (input("Masukkan Jurusan: "))     
    kelas = (input("Masukkan Kelas: "))
    nilai = float(input("Masukkan Nilai: "))

    if 85 <= nilai <= 100:                      #   opsi kata kunci yang akan diinput user
        grade = "A"                             #   output dari kata kunci yang yang dimasukkan
    elif 70 <= nilai <= 85:                     #   opsi kata kunci lain ketika user memasukan kata kunci diluar opsi pertama
        grade = "B"
    elif 60 <= nilai <= 70:
        grade = "C"
    else:                                       #   opsi diluar opsi sebelumnya 
        grade = "D"
    print()                                     #   memberikan jarak antar baris (spasi)
    print("Hasil: ")                            #   menghasilkan output sebuah tulisan di layar
    print(f"-> Nama: {nama}")
    print(f"-> Jurusan: {jurusan} {kelas}")
    print(f"-> Nilai: {nilai:.2g}\n")
    print(f"Akumulasi dari semua nilai adalah {nilai:.2g} dengan Passing Grade {grade}")
except ValueError:                              #   ketika user tidak memasukkan kata kunci sesuai dengan apa yang diminta
    print("Error: Harap Masukkan Apa Yang Diinginkan")