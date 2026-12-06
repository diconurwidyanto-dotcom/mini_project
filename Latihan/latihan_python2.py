try: 
    nilai = float(input("Nilai Yang Didapatkan: "))
    if 85 <= nilai <= 100:
        grade = "A"
    elif 70 <= nilai <= 85:
        grade = "B"
    elif 50 <= nilai <= 70:
        grade = "c"
    else:
        grade = "D"
    print(f"Nilai anak anda adalah {nilai:.2g} dan mendapatkan Grade: {grade}")
except ValueError:
    print("Error: Harap masukkan angka yang valid, bukan huruf!!")