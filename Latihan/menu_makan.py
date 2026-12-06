print("===== Menu Makan Siang =====")
print("1.nasi")
print("2.minuman")
print("3.cemilan")

while True:
    user_input = input("Menu Yang Ingin Dipesan: ")

    if user_input == 'nasi':
        print("1.nasi padang")
        print("2.nasi goreng")

    elif user_input == 'nasi padang':
        print("Pesanan Segera Diantar")
        break
    elif user_input == 'nasi Goreng':
        print("Pesanan Segera Diantar")
        break

    if user_input == 'minuman':
        print("1.soda")
        print("2.susu")

    elif user_input == 'soda':
        print("Pesanan Segera Diantar")
        break
    elif user_input == 'susu':
        print("Pesanan Segera Diantar")
        break

    if user_input == 'cemilan':
        print("1.udang keju")
        print("2.udang rambut")

    elif user_input == 'udang keju':
        print("Pesanan Segera Diantar")
        break
    elif user_input == 'udang rambut':
        print("Pesanan Segera Diantar")
        break
    else:
        print("Input Tidak Valid")

