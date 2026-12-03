(function () {
    var wadah = document.getElementById("prediksi");
    if (!wadah) { return; }

    var inputNama = document.getElementById("pr-nama");
    var inputPin = document.getElementById("pr-pin");

    wadah.querySelectorAll(".pr-laga").forEach(function (kartu) {
        var tombol = kartu.querySelector(".pr-kirim");
        var status = kartu.querySelector(".pr-status");
        var inH = kartu.querySelector(".pr-h");
        var inT = kartu.querySelector(".pr-t");

        tombol.addEventListener("click", function () {
            var h = parseInt(inH.value, 10);
            var t = parseInt(inT.value, 10);
            var valid = function (x) { return !isNaN(x) && x >= 0 && x <= 20; };

            if (!valid(h) || !valid(t)) {
                status.className = "text-sm text-error";
                status.textContent = "Isi skor dengan angka 0 sampai 20.";
                return;
            }

            tombol.disabled = true;
            status.className = "text-sm text-white/60";
            status.textContent = "Menyimpan...";

            fetch("/api/prediksi", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    nama: inputNama.value.trim(),
                    pin: inputPin.value.trim(),
                    match_id: parseInt(kartu.getAttribute("data-id"), 10),
                    gol_tuan_rumah: h,
                    gol_tamu: t
                })
            })
                .then(function (r) {
                    return r.json().then(function (d) { return { ok: r.ok, data: d }; });
                })
                .then(function (res) {
                    if (res.ok) {
                        status.className = "text-sm text-success";
                        status.textContent = "Tersimpan atas nama " + res.data.nama + ": " + h + " - " + t;
                    } else {
                        status.className = "text-sm text-error";
                        status.textContent = res.data.error || "Gagal menyimpan.";
                    }
                })
                .catch(function () {
                    status.className = "text-sm text-error";
                    status.textContent = "Gagal menyimpan. Coba lagi.";
                })
                .then(function () {
                    tombol.disabled = false;
                });
        });
    });
})();