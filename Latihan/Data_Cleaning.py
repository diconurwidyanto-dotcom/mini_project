
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Memuat data
df = pd.read_csv('Latihan/data_kotor.csv')

# Melihat 5 baris pertama
print(f"{df.head(20)}\n")

# Ukuran Dataset
print(f"Ukuran Data: {df.shape}")

# Statistik Deskriptif Untuk KOlom
df.describe()

# Untuk Kolom Kategorial
# df.describe(include='Email')

# Lihat Semua Kolom
df.describe(include='all')

# Memeriksa tipe data dan jumlah nilai kosong
print(f"\nTipe Data dan Jumlah Nilai Kosong: \n{df.info()}\n")

# Melihat total data yang kosong di setiap kolom
print(f"Total Data Kosong: \n{df.isnull().sum()}\n")

# Visualisasi Missing Values
# sns.heatmap(df.isnull(), cbar=False)
# plt.show()

# Isi Missing Dengan Median
# df['...'] = df['...'].fillna(df['...'].median())

# Drop Baris Dengan MIssing Di kolom Tertentu
df = df.drop(columns="Umur")
print(df)

# Cek Duplikat
print(f"\nTotal Data Duplikat: {df.duplicated().sum()}")

# Menghapus Duplikat
df = df.drop_duplicates()

# Mengganti Tipe Kolom Waktu
# df['Tanggal Daftar'] = pd.to_datetime(df['Tanggal Daftar'], format='%d/%m/%Y')
# df['Tanggal Daftar'] = pd.to_datetime(df['Tanggal Daftar'], format='mixed', dayfirst=True)
# print(df)

# Mengganti Tipe Kolom Kategori
# df['Nama Pelanggan'] = df['Nama Pelanggan'].astype('category')
# print(df)