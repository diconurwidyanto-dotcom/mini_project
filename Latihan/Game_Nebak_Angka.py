import random
angka_rahasia = random.randint(1, 50)
percobaan = 0
tebakan = 11

print("="*21)
print("Permainan Tebak Angka")
print("="*21)
print('Rentang Angka 1-50')

while True:
    tebakan = int(input("Masukkan Tebakan: "))
    percobaan += 1

    if tebakan > 50:
        percobaan -= 1
        print("Input Tidak Valid")

    elif tebakan > angka_rahasia:
        print("Percobaan: ", percobaan)
        print("Tebakan Anda Terlalu Besar, coba lagi!")

    elif tebakan < angka_rahasia:
        print("Percobaan: ", percobaan)
        print("Tebakan Anda Terlalu Kecil, coba lagi!")

    elif tebakan > 50:
        percobaan -= 1
        print("Input Tidak Valid")

    elif tebakan == angka_rahasia:
        print("Percobaan: ", percobaan)
        print("Selamat!! Tebakan Anda Benar")
        break