import os
import time
from datetime import datetime, timedelta, timezone

import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE = "https://api.football-data.org/v4"
TOKEN = os.getenv("FOOTBALL_DATA_TOKEN", "")
ARSENAL_ID = 57
WIB = timezone(timedelta(hours=7))

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
         "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

_cache = {}
_gagal = {}


def _get(path, ttl):
    """Ambil data dari API. Hasil disimpan sementara (cache) selama ttl detik."""
    sekarang = time.time()
    tersimpan = _cache.get(path)

    if tersimpan and sekarang - tersimpan["waktu"] < ttl:
        return tersimpan["data"]

    # Kalau token kosong, atau baru saja gagal, jangan panggil API lagi dulu
    if not TOKEN or sekarang - _gagal.get(path, 0) < 60:
        return tersimpan["data"] if tersimpan else None

    try:
        resp = requests.get(API_BASE + path,
                            headers={"X-Auth-Token": TOKEN},
                            timeout=8)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError):
        _gagal[path] = sekarang
        return tersimpan["data"] if tersimpan else None

    _cache[path] = {"waktu": sekarang, "data": data}
    return data


def _waktu(utc_str):
    dt = datetime.strptime(utc_str, "%Y-%m-%dT%H:%M:%SZ")
    dt = dt.replace(tzinfo=timezone.utc).astimezone(WIB)
    return {
        "tanggal": "%s, %d %s %d" % (HARI[dt.weekday()], dt.day, BULAN[dt.month - 1], dt.year),
        "jam": dt.strftime("%H:%M") + " WIB",
    }


def _rapikan(m):
    skor = m.get("score", {}).get("fullTime", {})
    home = m.get("homeTeam", {})
    away = m.get("awayTeam", {})
    w = _waktu(m["utcDate"])

    hasil = ""
    if m.get("status") == "FINISHED" and skor.get("home") is not None:
        arsenal_home = home.get("id") == ARSENAL_ID
        gol_kita = skor["home"] if arsenal_home else skor["away"]
        gol_lawan = skor["away"] if arsenal_home else skor["home"]
        if gol_kita > gol_lawan:
            hasil = "M"
        elif gol_kita == gol_lawan:
            hasil = "S"
        else:
            hasil = "K"

    return {
        "kompetisi": m.get("competition", {}).get("name", ""),
        "tanggal": w["tanggal"],
        "jam": w["jam"],
        "status": m.get("status", ""),
        "utc" : m["utcDate"],
        "id": m.get("id"),
        "tuan_rumah": home.get("shortName") or home.get("name", ""),
        "tamu": away.get("shortName") or away.get("name", ""),
        "logo_tuan_rumah": home.get("crest", ""),
        "logo_tamu": away.get("crest", ""),
        "skor_tuan_rumah": skor.get("home"),
        "skor_tamu": skor.get("away"),
        "hasil": hasil,
    }


def get_pertandingan():
    """Lima laga mendatang dan lima hasil terakhir Arsenal."""
    data = _get("/teams/%d/matches" % ARSENAL_ID, 300)
    if not data:
        return None

    semua = data.get("matches", [])
    mendatang = [m for m in semua
                 if m.get("status") in ("SCHEDULED", "TIMED", "IN_PLAY", "PAUSED")]
    selesai = [m for m in semua if m.get("status") == "FINISHED"]

    mendatang.sort(key=lambda m: m["utcDate"])
    selesai.sort(key=lambda m: m["utcDate"], reverse=True)

    return {
        "mendatang": [_rapikan(m) for m in mendatang[:5]],
        "selesai": [_rapikan(m) for m in selesai[:5]],
    }


def get_next_match():
    data = get_pertandingan()
    if data and data["mendatang"]:
        return data["mendatang"][0]
    return None


def get_klasemen():
    """Tabel klasemen Premier League."""
    data = _get("/competitions/PL/standings", 600)
    if not data:
        return None

    tabel = data["standings"][0]["table"]
    return [{
        "posisi": r["position"],
        "klub": r["team"].get("shortName") or r["team"].get("name", ""),
        "logo": r["team"].get("crest", ""),
        "main": r["playedGames"],
        "menang": r["won"],
        "seri": r["draw"],
        "kalah": r["lost"],
        "selisih": r["goalDifference"],
        "poin": r["points"],
        "arsenal": r["team"].get("id") == ARSENAL_ID,
    } for r in tabel]

def _umur(tanggal_lahir):
    try:
        lahir = datetime.strptime(tanggal_lahir, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None
    hari_ini = datetime.now(WIB).date()
    belum_ulang_tahun = (hari_ini.month, hari_ini.day) < (lahir.month, lahir.day)
    return hari_ini.year - lahir.year - (1 if belum_ulang_tahun else 0)


def _kelompok(posisi):
    p = (posisi or "").lower()
    if not p:
        return "Lainnya"
    if "goalkeeper" in p:
        return "Kiper"
    if "midfield" in p:
        return "Gelandang"
    if "back" in p or "defen" in p:
        return "Bek"
    return "Penyerang"


def get_skuad():
    """Skuad Arsenal, dikelompokkan per posisi."""
    data = _get("/teams/%d" % ARSENAL_ID, 3600)
    if not data:
        return None

    urutan = ["Kiper", "Bek", "Gelandang", "Penyerang", "Lainnya"]
    kelompok = {nama: [] for nama in urutan}

    for p in data.get("squad", []):
        kelompok[_kelompok(p.get("position"))].append({
            "nama": p.get("name", ""),
            "nomor": p.get("shirtNumber"),
            "posisi_detail": p.get("position") or "-",
            "negara": p.get("nationality") or "-",
            "umur": _umur(p.get("dateOfBirth")),
        })

    hasil = []
    for nama in urutan:
        pemain = sorted(
            kelompok[nama],
            key=lambda x: (x["nomor"] is None, x["nomor"] or 0, x["nama"])
        )
        if pemain:
            hasil.append({"nama": nama, "pemain": pemain})

    pelatih = (data.get("coach") or {}).get("name")
    return {"pelatih": pelatih, "kelompok": hasil}

def get_dapat_diprediksi():
    """Maksimal 3 laga mendatang yang belum dimulai."""
    data = get_pertandingan()
    if not data:
        return []

    sekarang = datetime.now(timezone.utc)
    hasil = []
    for m in data["mendatang"]:
        if m["status"] not in ("SCHEDULED", "TIMED") or not m.get("id"):
            continue
        kickoff = datetime.strptime(m["utc"], "%Y-%m-%dT%H:%M:%SZ")
        kickoff = kickoff.replace(tzinfo=timezone.utc)
        if kickoff > sekarang:
            hasil.append(m)
    return hasil[:3]


def get_hasil_akhir():
    """Peta id pertandingan -> skor akhir (untuk menghitung poin prediksi)."""
    data = _get("/teams/%d/matches" % ARSENAL_ID, 300)
    if not data:
        return {}

    hasil = {}
    for m in data.get("matches", []):
        skor = m.get("score", {}).get("fullTime", {})
        if (m.get("status") == "FINISHED"
                and skor.get("home") is not None
                and skor.get("away") is not None):
            hasil[m["id"]] = (skor["home"], skor["away"])
    return hasil

if __name__ == "__main__":
    print("Token terbaca:", "ya" if TOKEN else "TIDAK")
    k = get_klasemen()
    print("Klasemen:", k[:3] if k else "gagal")
    p = get_pertandingan()
    if p:
        print("Laga berikutnya:", p["mendatang"][:1])
        print("Hasil terakhir:", p["selesai"][:1])
    else:
        print("Pertandingan: gagal")