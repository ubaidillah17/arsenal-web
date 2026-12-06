# All About Arsenal

Situs penggemar Arsenal yang tidak resmi: sejarah, legenda, pertandingan, skuad,
budaya Gooner, kuis, dan prediksi skor. Dibuat sebagai proyek belajar non-komersial.

Situs online: https://arsenal-web-a09c2.containers.snapdeploy.app

## Fitur

- Beranda dengan hero slider, hitung mundur kickoff, dan panel Match Center
- Sejarah (timeline), Legenda, Trofi dan Rekor, Stadion, Budaya Gooner
- Pertandingan: jadwal, hasil, dan klasemen Premier League (data dari API)
- Skuad Arsenal (data dari API)
- Kuis Gooner dengan papan peringkat
- Prediksi skor dengan PIN sederhana dan peringkat poin
- Halaman Tentang, halaman 404, tampilan responsif untuk HP

## Teknologi

- Python dan Flask
- HTML, Jinja2, CSS dengan daisyUI dan Tailwind CSS
- JavaScript, Lucide (ikon), dan Motion (animasi)
- SQLite untuk pengembangan lokal, PostgreSQL (Neon) untuk versi online
- Data pertandingan dari football-data.org

## Menjalankan di komputer sendiri (Windows)

1. Pastikan Python 3 terpasang.
2. Buka Command Prompt, lalu:

```
git clone https://github.com/ubaidillah17/arsenal-web.git
cd arsenal-web
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

3. Buat file `.env` di folder utama dan isi:

```
FOOTBALL_DATA_TOKEN=token_dari_football-data.org
```

4. Jalankan:

```
python app.py
```

5. Buka `http://127.0.0.1:5000`.

## Variabel lingkungan

| Nama | Wajib | Keterangan |
|---|---|---|
| `FOOTBALL_DATA_TOKEN` | Ya | Token API dari football-data.org (daftar gratis) |
| `DATABASE_URL` | Tidak | String koneksi PostgreSQL. Kalau kosong, memakai SQLite lokal |
| `SECRET_KEY` | Tidak | Diminta oleh beberapa hosting untuk Flask, belum dipakai aplikasi |

Jangan pernah mengunggah file `.env` ke GitHub.

## Struktur folder

```
arsenal-web/
├── app.py            Route dan data halaman
├── db.py             Database (kuis dan prediksi)
├── football.py       Pengambil data dari API, dengan cache
├── Dockerfile        Untuk deploy dengan container
├── requirements.txt
├── templates/        Halaman HTML (Jinja2)
└── static/           CSS, JavaScript, dan gambar
```

## Catatan

- Situs ini tidak berafiliasi dengan Arsenal Football Club. Nama, logo, dan lambang klub
  adalah milik pemiliknya masing-masing.
- Data sejarah, trofi, dan rekor ditulis manual dan perlu diperiksa berkala.
- Kredit foto ada di halaman Tentang.