(function () {
    var box = document.getElementById("kuis");
    if (!box) { return; }

    var el = {
        mulai: document.getElementById("kuis-mulai"),
        tanya: document.getElementById("kuis-tanya"),
        hasil: document.getElementById("kuis-hasil"),
        nama: document.getElementById("kuis-nama"),
        btnMulai: document.getElementById("kuis-btn-mulai"),
        error: document.getElementById("kuis-error"),
        progress: document.getElementById("kuis-progress"),
        nomor: document.getElementById("kuis-nomor"),
        teks: document.getElementById("kuis-teks"),
        pilihan: document.getElementById("kuis-pilihan"),
        info: document.getElementById("kuis-info"),
        lanjut: document.getElementById("kuis-lanjut"),
        skor: document.getElementById("kuis-skor"),
        pesan: document.getElementById("kuis-pesan"),
        ulang: document.getElementById("kuis-ulang"),
        papan: document.getElementById("papan-body")
    };

    var soal = [];
    var idx = 0;
    var jawaban = [];
    var terkunci = false;
    var namaPemain = "";

    function tampil(layar) {
        ["mulai", "tanya", "hasil"].forEach(function (k) {
            el[k].classList.toggle("hidden", k !== layar);
        });
    }

    function tampilSoal() {
        var s = soal[idx];
        terkunci = false;
        el.progress.value = idx;
        el.nomor.textContent = "Soal " + (idx + 1) + " dari " + soal.length;
        el.teks.textContent = s.pertanyaan;
        el.info.textContent = "";
        el.info.classList.add("hidden");
        el.lanjut.classList.add("hidden");
        el.lanjut.textContent = (idx === soal.length - 1) ? "Lihat Hasil" : "Soal Berikutnya";
        el.pilihan.innerHTML = "";

        s.pilihan.forEach(function (teks, i) {
            var b = document.createElement("button");
            b.type = "button";
            b.className = "btn btn-outline justify-start w-full h-auto py-3 text-left normal-case";
            b.textContent = teks;
            b.addEventListener("click", function () { jawab(i, b); });
            el.pilihan.appendChild(b);
        });
    }

    function jawab(i, tombol) {
        if (terkunci) { return; }
        terkunci = true;
        var s = soal[idx];
        jawaban.push({ id: s.id, pilihan: i });

        el.pilihan.children[s.jawaban].classList.add("btn-success");
        if (i !== s.jawaban) {
            tombol.classList.add("btn-error");
        }
        el.info.textContent = (i === s.jawaban ? "Benar! " : "Kurang tepat. ") + (s.penjelasan || "");
        el.info.classList.remove("hidden");
        el.lanjut.classList.remove("hidden");
    }

    function hitungLokal() {
        var benar = 0;
        jawaban.forEach(function (j, n) {
            if (soal[n] && j.pilihan === soal[n].jawaban) { benar += 1; }
        });
        return benar * 10;
    }

    function komentar(skor, maks) {
        var persen = skor / maks;
        if (persen >= 0.9) { return "Gooner sejati! Pengetahuanmu luar biasa."; }
        if (persen >= 0.6) { return "Mantap, kamu tahu banyak soal Arsenal."; }
        return "Masih bisa lebih baik. Baca halaman Sejarah lalu coba lagi!";
    }

    function isiPapan(rows) {
        el.papan.innerHTML = "";
        rows.forEach(function (r, i) {
            var tr = document.createElement("tr");
            [i + 1, r.nama, r.skor].forEach(function (v) {
                var td = document.createElement("td");
                td.textContent = v;
                tr.appendChild(td);
            });
            el.papan.appendChild(tr);
        });
    }

    function selesai() {
        el.progress.value = soal.length;
        tampil("hasil");
        el.skor.textContent = "...";
        el.pesan.textContent = "Menyimpan skor...";

        fetch("/api/kuis/skor", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ nama: namaPemain, jawaban: jawaban })
        })
            .then(function (r) {
                if (!r.ok) { throw new Error("gagal"); }
                return r.json();
            })
            .then(function (data) {
                el.skor.textContent = data.skor;
                el.pesan.textContent = komentar(data.skor, soal.length * 10);
                isiPapan(data.papan);
            })
            .catch(function () {
                el.skor.textContent = hitungLokal();
                el.pesan.textContent = "Skormu belum tersimpan ke papan peringkat.";
            });
    }

    el.btnMulai.addEventListener("click", function () {
        namaPemain = el.nama.value.trim();
        el.error.textContent = "";
        el.btnMulai.disabled = true;

        fetch("/api/kuis")
            .then(function (r) {
                if (!r.ok) { throw new Error("gagal"); }
                return r.json();
            })
            .then(function (data) {
                if (!data.length) { throw new Error("kosong"); }
                soal = data;
                idx = 0;
                jawaban = [];
                el.progress.max = soal.length;
                tampil("tanya");
                tampilSoal();
            })
            .catch(function () {
                el.error.textContent = "Soal gagal dimuat. Coba lagi.";
            })
            .then(function () {
                el.btnMulai.disabled = false;
            });
    });

    el.nama.addEventListener("keydown", function (e) {
        if (e.key === "Enter") { el.btnMulai.click(); }
    });

    el.lanjut.addEventListener("click", function () {
        idx += 1;
        if (idx < soal.length) {
            tampilSoal();
        } else {
            selesai();
        }
    });

    el.ulang.addEventListener("click", function () {
        tampil("mulai");
    });
})();