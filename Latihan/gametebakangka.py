import random

def game_tebak_angka():
    angka_rahasia = random.randint(1, 100)
    tebakan = 0
    percobaan = 0

    print("=== GAME TEBAK ANGKA (1 - 100) ===")

    while tebakan != angka_rahasia:
        tebakan = int(input("Masukkan tebakanmu: "))
        percobaan += 1

        if tebakan < angka_rahasia:
            print("Terlalu kecil! Coba angka yang lebih besar.")
        elif tebakan > angka_rahasia:
            print("Terlalu besar! Coba angka yang lebih kecil.")
        else:
            print(f"🎉 Selamat! Kamu berhasil menebak angka {angka_rahasia} dalam {percobaan} kali percobaan.")

if __name__ == "__main__":
    game_tebak_angka()