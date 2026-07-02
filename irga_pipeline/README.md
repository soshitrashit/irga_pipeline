# IRGA Work Order Pipeline

ETL pipeline untuk data work order operasi ladang kelapa sawit (harvesting) — dari CSV mentah ke table Postgres yang bersih dan boleh dipercayai untuk analisis produktiviti dan operasi harian.

## Objective project 

Data work order mentah (`work_order_raw.csv`) datang dari sistem estate, mengandungi rekod setiap kerja yang dibuat oleh pekerja/gang — termasuk tarikh kerja, kod pekerja, unit yang dihasilkan, dan payload JSON dengan maklumat kualiti tuaian (bilangan buah matang/mentah/rosak), koordinat GPS, dan maklumat pekerja. Pipeline ini membersihkan dan menstruktur data tersebut supaya boleh dianalisis — contohnya, produktiviti per gang, taburan kerja mengikut bulan/suku tahun, atau kualiti tuaian per blok.

## Structure Project

```
irga_pipeline/
├── data/
│   ├── raw/                    # CSV asal, tidak diubah
│   └── processed/              # (opsyenal) output pertengahan
├── script/
│   ├── extract.py              # Baca dan validate CSV sumber
│   ├── transform.py            # Bersihkan dan struktur data
│   ├── load.py                 # Upsert ke Postgres
│   └── EDA.py                  # Analisis kesihatan data (exploratory)
├── sql/
│   └── create_table.sql        # Schema table work_order (dengan Primary Key)
├── .env                        # Kredential database
├── .gitignore
└── README.md
```

## Cara Pipeline Berfungsi

Pipeline ini terdiri daripada tiga peringkat berasingan, setiap satu dengan tanggungjawab yang jelas:

**1. Extract** (`extract.py`)
Membaca CSV sumber, mengesahkan fail wujud dan tidak kosong sebelum diteruskan. Extract **tidak** membersihkan data — kerja dia hanya memastikan data mentah berjaya dan selamat dibawa masuk ke pipeline.

**2. Transform** (`transform.py`)
Membersihkan dan menstruktur data berdasarkan evidence dari EDA, bukan andaian:
- Membuang column `uuid` (99.8% kosong dalam dataset — `work_order_id` sudah cukup sebagai identifier unik)
- Menukar `date_work_order` dari string ke datetime
- Memecahkan tarikh kepada `year`, `month`, `day`, `quarter`, `hour` — supaya query dan agregasi (contoh: "jumlah kerja per bulan") boleh dibuat terus tanpa compute tarikh setiap kali

**3. Load** (`load.py`)
Memasukkan data ke table Postgres `work_order` menggunakan **upsert** (`INSERT ... ON CONFLICT DO UPDATE`) berdasarkan `work_order_id` sebagai Primary Key — bukan `replace` (yang memadam seluruh table setiap kali) atau `append` (yang boleh menyebabkan duplicate bila data sumber dikemaskini). Ini bermakna:
- Row baru → dimasukkan
- Row yang `work_order_id` sudah wujud (contoh: data dikoreksi di sumber) → dikemaskini, bukan diduplikasi

Data dihantar dalam **batch** (500 baris setiap kali) untuk mengelakkan had bilangan parameter yang dibenarkan Postgres dalam satu statement.

## Setup

### 1. Install dependencies
```bash
pip install pandas sqlalchemy psycopg2-binary python-dotenv
```

### 2. Buat table di Postgres (sekali sahaja)
Jalankan `sql/create_table.sql` melalui pgAdmin atau psql. Ini mencipta table `work_order` dengan `work_order_id` sebagai Primary Key — diperlukan untuk logic upsert berfungsi.

### 3. Konfigurasi `.env`
Cipta fail `.env` di root project (guna `touch .env` dalam terminal — Finder menyekat fail bermula titik):
```
DB_USER=postgres
DB_PASSWORD=Bnana
DB_HOST=localhost
DB_PORT=5432
DB_NAME=irga
```
Fail ini **tidak** di-commit ke git (lihat `.gitignore`) — setiap orang yang run pipeline ini perlu `.env` sendiri.

### 4. Letak CSV sumber
Letak `work_order_raw.csv` dalam `data/raw/`.

## Cara Run

```bash
cd script
python load.py
```

Ini akan menjalankan keseluruhan pipeline (extract → transform → load) secara automatik, dan mencetak progress setiap batch:
```
[EXTRACT] 10024 baris, 19 kolum dari work_order_raw.csv
[LOAD] Batch 1: 500 baris di-upsert
...
[LOAD] Selesai — 10024 baris keseluruhan di-upsert ke 'work_order'
```

Pipeline ini **selamat dijalankan berulang kali** — kalau jalankan semula takkan duplicate data, hanya kemaskini row yang berubah dan menambah row baru.

## Query Analisis

```sql
-- Jumlah kerja dan unit per bulan
SELECT year, month, COUNT(*) AS jumlah_kerja, SUM(total_unit) AS jumlah_unit
FROM work_order
GROUP BY year, month
ORDER BY year, month;
```

## Kerja seterusnya

- Column `payload` (JSON) belum diurai (`json_normalize`) — data kualiti tuaian (bilangan buah matang/rosak, GPS, nama pekerja) masih tersimpan sebagai satu blob JSON, belum berbentuk column berasingan yang boleh dianalisis terus
- Belum ada automated testing
- Logging masih menggunakan `print()`, belum menggunakan module `logging` standard
