import os
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

DB_PATH = Path(__file__).parent / "arsenal.db"
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
PAKAI_PG = DATABASE_URL.startswith("postgres")

if PAKAI_PG:
    import psycopg
    from psycopg.rows import dict_row

ID_PK = "SERIAL PRIMARY KEY" if PAKAI_PG else "INTEGER PRIMARY KEY AUTOINCREMENT"

print("Database:", "PostgreSQL (Neon)" if PAKAI_PG else "SQLite lokal")

SOAL_AWAL = [
    ("Tahun berapa Arsenal didirikan?",
     ["1886", "1892", "1901", "1913"], 0,
     "Klub berdiri tahun 1886 di Woolwich, London tenggara."),
    ("Di stadion mana Arsenal bermain sejak 2006?",
     ["Highbury", "Emirates Stadium", "Wembley", "Stamford Bridge"], 1,
     "Arsenal pindah dari Highbury ke Emirates Stadium pada 2006."),
    ("Siapa top skor sepanjang masa Arsenal?",
     ["Ian Wright", "Dennis Bergkamp", "Thierry Henry", "Robin van Persie"], 2,
     "Thierry Henry mencetak 228 gol untuk Arsenal."),
    ("Pada musim apa Arsenal juara Premier League tanpa terkalahkan?",
     ["1997-98", "2001-02", "2003-04", "2005-06"], 2,
     "Musim 2003-04, 38 laga Liga tanpa kalah. Itulah The Invincibles."),
    ("Apa arti motto Victoria Concordia Crescit?",
     ["Kemenangan lahir dari keharmonisan", "Selalu maju bersama",
      "Api di dalam hati", "Satu klub satu keluarga"], 0,
     "Motto itu berarti kemenangan lahir dari keharmonisan."),
    ("Siapa manajer Arsenal dari 1996 sampai 2018?",
     ["George Graham", "Arsène Wenger", "Unai Emery", "Bruce Rioch"], 1,
     "Arsène Wenger menangani Arsenal selama 22 tahun."),
    ("Berapa nomor punggung Thierry Henry di Arsenal?",
     ["9", "10", "14", "23"], 2,
     "Henry identik dengan nomor 14."),
    ("Di kandang klub mana Arsenal menjuarai liga 1989 lewat gol menit akhir?",
     ["Old Trafford", "Anfield", "Goodison Park", "White Hart Lane"], 1,
     "Michael Thomas mencetak gol penentu di Anfield pada 1989."),
    ("Dengan klub mana Arsenal bertanding di derby North London?",
     ["Chelsea", "West Ham United", "Tottenham Hotspur", "Fulham"], 2,
     "Rival sekota Arsenal adalah Tottenham Hotspur."),
    ("Apa julukan populer Arsenal?",
     ["The Gunners", "The Blues", "The Reds", "The Magpies"], 0,
     "Julukan The Gunners berasal dari akar klub sebagai pabrik senjata Royal Arsenal."),
]


class _Koneksi:
    """Pembungkus sederhana supaya kode sama untuk SQLite dan PostgreSQL."""

    def __init__(self):
        if PAKAI_PG:
            self.conn = psycopg.connect(
                DATABASE_URL, row_factory=dict_row, connect_timeout=10)
        else:
            self.conn = sqlite3.connect(DB_PATH)
            self.conn.row_factory = sqlite3.Row

    def execute(self, sql, params=()):
        if PAKAI_PG:
            sql = sql.replace("?", "%s")
        return self.conn.execute(sql, params)

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()


def koneksi():
    return _Koneksi()


def init_db():
    """Buat tabel kuis dan isi soal awal (aman dijalankan berulang kali)."""
    with closing(koneksi()) as conn:
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS soal (
                id {ID_PK},
                pertanyaan TEXT NOT NULL,
                a TEXT NOT NULL, b TEXT NOT NULL, c TEXT NOT NULL, d TEXT NOT NULL,
                jawaban INTEGER NOT NULL,
                penjelasan TEXT
            )
        """)
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS skor (
                id {ID_PK},
                nama TEXT NOT NULL,
                skor INTEGER NOT NULL,
                waktu TEXT NOT NULL
            )
        """)
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS soal_pertanyaan_uq ON soal (pertanyaan)")
        for pertanyaan, pilihan, jawaban, penjelasan in SOAL_AWAL:
            conn.execute(
                "INSERT INTO soal (pertanyaan, a, b, c, d, jawaban, penjelasan) "
                "VALUES (?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT (pertanyaan) DO NOTHING",
                (pertanyaan, pilihan[0], pilihan[1], pilihan[2], pilihan[3],
                 jawaban, penjelasan),
            )
        conn.commit()


def init_prediksi():
    """Buat tabel prediksi dan pemain (PIN)."""
    with closing(koneksi()) as conn:
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS prediksi (
                id {ID_PK},
                nama TEXT NOT NULL,
                match_id INTEGER NOT NULL,
                gol_tuan_rumah INTEGER NOT NULL,
                gol_tamu INTEGER NOT NULL,
                waktu TEXT NOT NULL,
                UNIQUE (nama, match_id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS pemain (
                nama TEXT PRIMARY KEY,
                pin_hash TEXT NOT NULL
            )
        """)
        conn.commit()


def get_soal():
    with closing(koneksi()) as conn:
        baris = conn.execute("SELECT * FROM soal ORDER BY id").fetchall()
    return [{
        "id": r["id"],
        "pertanyaan": r["pertanyaan"],
        "pilihan": [r["a"], r["b"], r["c"], r["d"]],
        "jawaban": r["jawaban"],
        "penjelasan": r["penjelasan"],
    } for r in baris]


def simpan_skor(nama, jawaban):
    """Hitung skor di server dari daftar jawaban, lalu simpan."""
    nama = (nama or "").strip()[:20] or "Gooner"
    kunci = {s["id"]: s["jawaban"] for s in get_soal()}

    benar = 0
    sudah = set()
    for j in jawaban:
        if not isinstance(j, dict):
            continue
        sid = j.get("id")
        if not isinstance(sid, int) or sid in sudah or sid not in kunci:
            continue
        sudah.add(sid)
        if j.get("pilihan") == kunci[sid]:
            benar += 1

    skor = benar * 10
    with closing(koneksi()) as conn:
        conn.execute(
            "INSERT INTO skor (nama, skor, waktu) VALUES (?, ?, ?)",
            (nama, skor, datetime.now().isoformat(timespec="seconds")),
        )
        conn.commit()
    return skor


def papan_skor(batas=10):
    with closing(koneksi()) as conn:
        baris = conn.execute(
            "SELECT nama, skor, waktu FROM skor ORDER BY skor DESC, waktu ASC LIMIT ?",
            (batas,),
        ).fetchall()
    return [{"nama": r["nama"], "skor": r["skor"], "waktu": r["waktu"]} for r in baris]


def simpan_prediksi_aman(nama, pin, match_id, gol_tuan_rumah, gol_tamu):
    """Simpan prediksi. PIN pertama yang dipakai jadi PIN untuk nama itu.
    Mengembalikan (berhasil, pesan_atau_nama)."""
    nama = (nama or "").strip()[:20]
    pin = (pin or "").strip()

    if not nama:
        return False, "Isi nama panggilan dulu."
    if not (pin.isdigit() and 4 <= len(pin) <= 6):
        return False, "PIN harus 4 sampai 6 angka."

    with closing(koneksi()) as conn:
        baris = conn.execute(
            "SELECT pin_hash FROM pemain WHERE nama = ?", (nama,)
        ).fetchone()

        if baris is None:
            conn.execute(
                "INSERT INTO pemain (nama, pin_hash) VALUES (?, ?)",
                (nama, generate_password_hash(pin)),
            )
        elif not check_password_hash(baris["pin_hash"], pin):
            return False, "PIN salah untuk nama ini."

        conn.execute(
            "INSERT INTO prediksi (nama, match_id, gol_tuan_rumah, gol_tamu, waktu) "
            "VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT (nama, match_id) DO UPDATE SET "
            "gol_tuan_rumah = excluded.gol_tuan_rumah, "
            "gol_tamu = excluded.gol_tamu, waktu = excluded.waktu",
            (nama, match_id, gol_tuan_rumah, gol_tamu,
             datetime.now().isoformat(timespec="seconds")),
        )
        conn.commit()
    return True, nama


def _arah(a, b):
    return (a > b) - (a < b)


def _poin(tebakan, hasil):
    if tebakan == hasil:
        return 3
    return 1 if _arah(*tebakan) == _arah(*hasil) else 0


def papan_prediksi(hasil_akhir, batas=10):
    with closing(koneksi()) as conn:
        baris = conn.execute(
            "SELECT nama, match_id, gol_tuan_rumah, gol_tamu FROM prediksi"
        ).fetchall()

    total = {}
    for r in baris:
        e = total.setdefault(r["nama"], {"nama": r["nama"], "poin": 0, "dinilai": 0})
        if r["match_id"] in hasil_akhir:
            e["poin"] += _poin((r["gol_tuan_rumah"], r["gol_tamu"]),
                               hasil_akhir[r["match_id"]])
            e["dinilai"] += 1

    urut = sorted(total.values(), key=lambda e: (-e["poin"], -e["dinilai"], e["nama"]))
    return urut[:batas]