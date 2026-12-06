from flask import Flask, render_template, request, jsonify

import db
import football

db.init_db()
db.init_prediksi()

app = Flask(__name__)


@app.context_processor
def sisipkan_data():
    return {"next_match": football.get_next_match()}


@app.route("/")
def index():
    slides = [
        {"label": "The Invincibles Era",
         "judul": "Arsenal 2003/04: Musim Bersejarah Tanpa Kekalahan.",
         "tautan": "/sejarah",
         "nomor": "2003/04", "nama": "Invincibles",
         "catatan": "Juara Premier League tanpa terkalahkan dalam 38 laga.",
         "gambar": "img/hero-1.jpg", "posisi": "center"},
        {"label": "Rumah Gooner",
         "judul": "Highbury: Rumah Bersejarah Arsenal",
         "tautan": "/stadion",
         "nomor": "1913", "nama": "Highburyy",
         "catatan": "Stadion legendaris Arsenal yang menjadi saksi kejayaan The Gunners sebelum pindah ke Emirates Stadium pada 2006.",
         "gambar": "img/hero-2.jpg", "posisi": "center"},
        {"label": "Era Wenger",
         "judul": "Kapten di Balik Double Bersejarah Arsenal 1997/98",
         "tautan": "/trofi",
         "nomor": "6", "nama": "Tony Adams",
         "catatan": "Kapten ikonik Arsenal yang membawa The Gunners meraih Premier League dan FA Cup pada 1997/98.",
         "gambar": "img/hero-3.jpg", "posisi": "center"},
    ]
    legenda_pilihan = [
        {"nama": "Thierry Henry", "nomor": 14, "posisi": "Penyerang",
         "isi": "Top skor sepanjang masa klub dan ikon era Invincibles."},
        {"nama": "Dennis Bergkamp", "nomor": 10, "posisi": "Penyerang",
         "isi": "Sentuhan pertama dan visi bermain yang sulit ditandingi."},
        {"nama": "Patrick Vieira", "nomor": 4, "posisi": "Gelandang",
         "isi": "Kapten dan jantung lini tengah era Wenger."},
    ]
    return render_template("index.html", slides=slides, legenda_pilihan=legenda_pilihan)


@app.route("/sejarah")
def sejarah():
    timeline = [
        {"tahun": "1886", "judul": "Klub Didirikan",
         "isi": "Klub berdiri di Woolwich, London tenggara, oleh para pekerja pabrik amunisi Royal Arsenal."},
        {"tahun": "1913", "judul": "Pindah ke Highbury",
         "isi": "Arsenal pindah ke London utara dan menetap di Highbury selama hampir seabad."},
        {"tahun": "1930-an", "judul": "Era Herbert Chapman",
         "isi": "Arsenal menjadi kekuatan dominan sepak bola Inggris dengan beberapa gelar liga."},
        {"tahun": "1971", "judul": "Double Pertama",
         "isi": "Arsenal memenangi Liga dan Piala FA dalam satu musim (1970-71)."},
        {"tahun": "1989", "judul": "Malam di Anfield",
         "isi": "Gol Michael Thomas di menit akhir membawa Arsenal juara liga di kandang Liverpool."},
        {"tahun": "1996", "judul": "Arsène Wenger Tiba",
         "isi": "Wenger mengubah gaya main, pola latihan, dan budaya klub."},
        {"tahun": "1998", "judul": "Double Kedua",
         "isi": "Liga dan Piala FA kembali diraih dalam satu musim (1997-98)."},
        {"tahun": "2004", "judul": "The Invincibles",
         "isi": "Arsenal juara Premier League 2003-04 tanpa terkalahkan sepanjang 38 pertandingan."},
        {"tahun": "2006", "judul": "Pindah ke Emirates",
         "isi": "Arsenal meninggalkan Highbury dan mulai bermain di Emirates Stadium."},
        {"tahun": "2019", "judul": "Era Mikel Arteta",
         "isi": "Mikel Arteta ditunjuk sebagai manajer dan membangun skuad muda yang kompetitif."},
    ]
    return render_template("sejarah.html", timeline=timeline)


@app.route("/legenda")
def legenda():
    legenda_list = [
        {"nama": "Thierry Henry", "nomor": 14, "posisi": "Penyerang",
         "periode": "1999-2007, 2012",
         "isi": "Top skor sepanjang masa klub dengan 228 gol. Ikon era Invincibles."},
        {"nama": "Dennis Bergkamp", "nomor": 10, "posisi": "Penyerang",
         "periode": "1995-2006",
         "isi": "Dikenal lewat sentuhan pertama dan visi bermain yang luar biasa."},
        {"nama": "Patrick Vieira", "nomor": 4, "posisi": "Gelandang",
         "periode": "1996-2005",
         "isi": "Kapten dan jantung lini tengah Arsenal era Wenger."},
        {"nama": "Tony Adams", "nomor": 6, "posisi": "Bek",
         "periode": "1983-2002",
         "isi": "Kapten legendaris yang menghabiskan seluruh karier seniornya di Arsenal."},
        {"nama": "Ian Wright", "nomor": 8, "posisi": "Penyerang",
         "periode": "1991-1998",
         "isi": "Pencetak gol produktif yang sangat dicintai fans."},
        {"nama": "Cliff Bastin", "nomor": 0, "posisi": "Sayap",
         "periode": "1929-1947",
         "isi": "Bintang era Herbert Chapman di tahun 1930-an."},
    ]
    return render_template("legenda.html", legenda_list=legenda_list)


@app.route("/trofi")
def trofi():
    trofi_list = [
        {"nama": "Liga Utama Inggris (Divisi Satu)", "jumlah": 13},
        {"nama": "Piala FA", "jumlah": 14},
        {"nama": "Piala Liga (League Cup)", "jumlah": 2},
        {"nama": "Community Shield", "jumlah": 17},
        {"nama": "Piala Winners Eropa", "jumlah": 1},
        {"nama": "Inter-Cities Fairs Cup", "jumlah": 1},
    ]
    rekor_list = [
        {"judul": "Top skor sepanjang masa", "isi": "Thierry Henry, 228 gol"},
        {"judul": "Penampilan terbanyak", "isi": "David O'Leary, sekitar 722 laga"},
        {"judul": "Musim tak terkalahkan", "isi": "2003-04, 38 laga Liga tanpa kalah"},
    ]
    return render_template("trofi.html", trofi_list=trofi_list, rekor_list=rekor_list)


@app.route("/stadion")
def stadion():
    return render_template("stadion.html")

@app.route("/pertandingan")
def pertandingan():
    data = football.get_pertandingan()
    klasemen = football.get_klasemen()
    return render_template("pertandingan.html", data=data, klasemen=klasemen)

@app.route("/skuad")
def skuad():
    data = football.get_skuad()
    return render_template("skuad.html", skuad=data)

@app.route("/komunitas")
def komunitas():
    return render_template("komunitas.html", papan=db.papan_skor())


@app.route("/api/kuis")
def api_kuis():
    return jsonify(db.get_soal())


@app.route("/api/kuis/skor", methods=["POST"])
def api_kuis_skor():
    data = request.get_json(silent=True) or {}
    jawaban = data.get("jawaban", [])
    if not isinstance(jawaban, list):
        return jsonify({"error": "format salah"}), 400
    skor = db.simpan_skor(data.get("nama", ""), jawaban)
    return jsonify({"skor": skor, "papan": db.papan_skor()})

@app.route("/prediksi")
def prediksi():
    laga = football.get_dapat_diprediksi()
    papan = db.papan_prediksi(football.get_hasil_akhir())
    return render_template("prediksi.html", laga=laga, papan=papan)


@app.route("/api/prediksi", methods=["POST"])
def api_prediksi():
    data = request.get_json(silent=True) or {}
    match_id = data.get("match_id")
    gh = data.get("gol_tuan_rumah")
    gt = data.get("gol_tamu")

    def valid_gol(x):
        return isinstance(x, int) and not isinstance(x, bool) and 0 <= x <= 20

    if not isinstance(match_id, int) or not valid_gol(gh) or not valid_gol(gt):
        return jsonify({"error": "Data tidak valid."}), 400

    boleh = {m["id"] for m in football.get_dapat_diprediksi()}
    if match_id not in boleh:
        return jsonify({"error": "Pertandingan ini sudah tidak bisa diprediksi."}), 400

    berhasil, hasil = db.simpan_prediksi_aman(
        str(data.get("nama", "")), str(data.get("pin", "")), match_id, gh, gt)
    if not berhasil:
        return jsonify({"error": hasil}), 400
    return jsonify({"ok": True, "nama": hasil})

@app.route("/tentang")
def tentang():
    return render_template("tentang.html")


@app.errorhandler(404)
def tidak_ditemukan(e):
    return render_template("404.html"), 404

@app.route("/budaya")
def budaya():
    budaya_list = [
        {"judul": "Gooner", "ikon": "users",
         "isi": "Sebutan untuk penggemar Arsenal, berasal dari julukan klub, The Gunners. Gooner ada di seluruh dunia, termasuk Indonesia, lewat komunitas nonton bareng dan fan club."},
        {"judul": "North London Derby", "ikon": "swords",
         "isi": "Rivalitas dengan Tottenham Hotspur, sesama klub London utara. Laga ini salah satu derbi yang paling ditunggu di Inggris."},
        {"judul": "Merah dengan lengan putih", "ikon": "shirt",
         "isi": "Seragam merah berlengan putih menjadi ciri khas Arsenal. Gaya itu mulai dikenal di era Herbert Chapman pada 1930-an."},
        {"judul": "Lambang meriam", "ikon": "shield",
         "isi": "Meriam di lambang klub mengingatkan pada asal-usul Arsenal dari para pekerja pabrik amunisi Royal Arsenal di Woolwich."},
        {"judul": "Victoria Concordia Crescit", "ikon": "quote",
         "isi": "Motto klub yang berarti kemenangan lahir dari keharmonisan. Tulisannya terlihat di dinding Emirates Stadium."},
        {"judul": "North Bank dan Clock End", "ikon": "building-2",
         "isi": "Dua tribun terkenal di Highbury. Namanya masih hidup dalam obrolan dan kenangan para fans lama."},
        {"judul": "Arsenal Women", "ikon": "trophy",
         "isi": "Tim putri Arsenal adalah bagian dari keluarga klub dan punya sejarah prestasinya sendiri di sepak bola Eropa."},
    ]
    return render_template("budaya.html", budaya_list=budaya_list)

if __name__ == "__main__":
    app.run(debug=True)