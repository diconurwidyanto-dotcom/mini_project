print("=" * 20)
print("SISTEM INFORMASI PENILAIAN MAHASISWA")
print("=" * 20)

nilai_tugas = 0
nilai_UTS = 0
nilai_UAS =  0
nilai_akhir = 0
jumlah_nilai = 0
rata_rata = 0

jumlah = int(input("Jumlah Mahasiswa: "))

while True:
    
    status = 0
    jumlah = 0
    rata_rata = 0
    
    while True:
        if jumlah == 3:
            break
        jumlah += 1
        print(f"\n---Mahasiswa Ke-{jumlah}\n")
        
        nilai_tugas = int(input("Nilai Tugas: "))
        if nilai_tugas < 0 or nilai_tugas > 100:
            print("Nilai tidak valid, nilai harus 0-100")
            jumlah -= 1
            continue
        
        nilai_UTS = int(input("Nilai UTS: "))
        if nilai_UTS < 0 or nilai_UTS > 100:
            print("Nilai tidak valid, nilai harus 0-100")
            jumlah -= 1
            continue
        
        nilai_UAS = int(input("Nilai UAS: "))
        if nilai_UAS < 0 or nilai_UAS > 100:
            print("Nilai tidak valid, nilai harus 0-100")
            jumlah -= 1
            continue
        
        jumlah_nilai = nilai_tugas + nilai_UTS + nilai_UAS
        rata_rata = jumlah_nilai / 3
        
        if rata_rata >= 85 and rata_rata <= 100:
            predikat = "A"  
            rata_rata += rata_rata
        elif rata_rata >= 70 and rata_rata <= 84:
            predikat = "B"
            rata_rata += rata_rata
        elif rata_rata >= 55 and  rata_rata <= 69:
            predikat = "C"
            rata_rata += rata_rata
        elif rata_rata >= 40 and rata_rata <= 54:
            predikat = "D"
            rata_rata += rata_rata
        else:
            predikat = "E"
            
        jumlah_nilai = nilai_tugas + nilai_UTS + nilai_UAS
        rata_rata = jumlah_nilai / 3    
            
        if rata_rata >= 55 and rata_rata <= 100:
            status = "Lulus"  
        elif rata_rata >= 0 and rata_rata <= 54:
            status = "Tidak Lulus" 
                    
        print(f"Rata-rata: {rata_rata:.2f} | Predikat: {predikat} | Status: {status}\n")
    rata_rata += rata_rata

    print("=" * 30)
    print("\tHasil Rekap \t")
    print("=" * 30)
    rata_rata / 3
    print(f"Rata-rata nilai akhir: {rata_rata:.2f}")
    break