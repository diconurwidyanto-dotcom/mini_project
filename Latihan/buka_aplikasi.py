import subprocess

print("=== PROGRAM PEMBUKA APLIKASI ===")
print("Ketik 'keluar' untuk berhenti.")

while True:
    key = input("Masukkan kata kunci aplikasi: ").lower().strip()
    
    if key == 'keluar':
        print("Program dihentikan.")
        break
        
    try:
        if key == "chrome":
            subprocess.Popen("start chrome", shell=True)
        elif key == "notepad":
            subprocess.Popen("notepad", shell=True)
        elif key == "calculator":
            subprocess.Popen("calculator", shell=True)
        elif key == "msedge":
            subprocess.Popen("msedge", shell=True)
        elif key == "cmd":
            subprocess.Popen("start cmd", shell=True)
        elif key == "winword":
            subprocess.Popen("start winword", shell=True)
        elif key == "excel":
            subprocess.Popen("start excel", shell=True)
        elif key == "explorer":
            subprocess.Popen("start explorer", shell=True)
        else:
            print(f"Kata kunci '{key}' tidak ada dalam daftar.")
            continue
        print(f"Berhasil membuka: {key.capitalize()}")
    except Exception as e:
        print(f"Gagal membuka aplikasi. Error: {e}")