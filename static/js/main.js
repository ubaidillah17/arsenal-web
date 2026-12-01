document.addEventListener("DOMContentLoaded", function () {
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var hasMotion = !!window.Motion && !reduce;

    // 1. Ikon Lucide
    if (window.lucide) {
        lucide.createIcons();
    }

    // 2. Sorotan kursor pada kartu
    document.querySelectorAll(".spot").forEach(function (el) {
        el.addEventListener("mousemove", function (e) {
            var r = el.getBoundingClientRect();
            el.style.setProperty("--mx", (e.clientX - r.left) + "px");
            el.style.setProperty("--my", (e.clientY - r.top) + "px");
        });
    });

    // 3. Section muncul saat scroll + angka menghitung naik
    if (hasMotion) {
        var animate = Motion.animate;
        var inView = Motion.inView;

        document.querySelectorAll(".reveal").forEach(function (el) {
            el.style.opacity = 0;
            inView(el, function () {
                animate(
                    el,
                    { opacity: 1, transform: ["translateY(30px)", "translateY(0px)"] },
                    { duration: 0.7 }
                );
            });
        });

        document.querySelectorAll("[data-count]").forEach(function (el) {
            var target = parseInt(el.getAttribute("data-count"), 10);
            inView(el, function () {
                animate(0, target, {
                    duration: 1.6,
                    ease: "easeOut",
                    onUpdate: function (v) { el.textContent = Math.round(v); }
                });
            });
        });
    }

        // 3b. Hitung mundur kickoff
    var cd = document.getElementById("hs-count");
    if (cd) {
        var kickoff = new Date(cd.getAttribute("data-kickoff")).getTime();
        var cdTimer = null;
        var pad = function (n) { return (n < 10 ? "0" : "") + n; };

        var tick = function () {
            if (isNaN(kickoff)) {
                cd.style.display = "none";
                clearInterval(cdTimer);
                return;
            }
            var diff = kickoff - Date.now();
            if (diff <= 0) {
                cd.querySelector(".hs-count-boxes").innerHTML =
                    '<div class="hs-count-live">Pertandingan dimulai</div>';
                clearInterval(cdTimer);
                return;
            }
            var s = Math.floor(diff / 1000);
            document.getElementById("cd-d").textContent = pad(Math.floor(s / 86400));
            document.getElementById("cd-h").textContent = pad(Math.floor((s % 86400) / 3600));
            document.getElementById("cd-m").textContent = pad(Math.floor((s % 3600) / 60));
            document.getElementById("cd-s").textContent = pad(s % 60);
        };

        tick();
        cdTimer = setInterval(tick, 1000);
    }
    
    // 4. Hero slider dengan transisi shutter
    var root = document.getElementById("hs");
    var dataEl = document.getElementById("slides-data");
    if (!root || !dataEl) { return; }

    var slides = JSON.parse(dataEl.textContent);
    var base = root.getAttribute("data-static") || "/static/";
    var bg = document.getElementById("hs-bg");
    var strips = document.getElementById("hs-strips");
    var dotsBox = document.getElementById("hs-dots");

    var t = {
        eyebrow: document.getElementById("hc-eyebrow"),
        title: document.getElementById("hc-title"),
        link: document.getElementById("hc-link"),
        num: document.getElementById("hl-num"),
        name: document.getElementById("hl-name"),
        note: document.getElementById("hl-note")
    };

    var STRIPS = 8;
    var current = 0;
    var busy = false;
    var timer = null;

    function applyBg(node, s) {
        node.style.backgroundImage = "url(" + base + s.gambar + ")";
        node.style.backgroundPosition = s.posisi || "center";
    }

    function setText(s) {
        t.eyebrow.textContent = s.label;
        t.title.textContent = s.judul;
        t.link.setAttribute("href", s.tautan);
        t.num.textContent = s.nomor;
        t.name.textContent = s.nama;
        t.note.textContent = s.catatan;
        if (hasMotion) {
            Motion.animate(
                [t.eyebrow, t.title, t.num, t.name, t.note],
                { opacity: [0, 1], transform: ["translateY(16px)", "translateY(0px)"] },
                { duration: 0.6, delay: Motion.stagger(0.07) }
            );
        }
    }

    // Titik penanda
    var dots = [];
    slides.forEach(function (s, i) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "hs-dot";
        b.setAttribute("aria-label", "Slide " + (i + 1));
        b.addEventListener("click", function () { go(i); restart(); });
        dotsBox.appendChild(b);
        dots.push(b);
    });
    function markDot(i) {
        dots.forEach(function (d) { d.classList.remove("active"); });
        dots[i].classList.add("active");
    }

    function go(i) {
        i = (i + slides.length) % slides.length;
        if (busy || i === current) { return; }
        busy = true;
        var s = slides[i];
        markDot(i);

        if (!hasMotion) {
            applyBg(bg, s);
            setText(s);
            current = i;
            busy = false;
            return;
        }

        strips.innerHTML = "";
        for (var k = 0; k < STRIPS; k++) {
            var d = document.createElement("div");
            d.className = "hs-strip";
            applyBg(d, s);
            var left = (k * 100 / STRIPS).toFixed(3);
            var right = (100 - (k + 1) * 100 / STRIPS).toFixed(3);
            d.style.clipPath = "inset(0 " + right + "% 0 " + left + "%)";
            var from = (k % 2 ? "translateY(-100%)" : "translateY(100%)");
            d.style.transform = from;
            strips.appendChild(d);
            Motion.animate(
                d,
                { transform: [from, "translateY(0%)"] },
                { duration: 0.8, delay: k * 0.07, ease: [0.22, 0.8, 0.2, 1] }
            );
        }

        setTimeout(function () { setText(s); }, 450);
        setTimeout(function () {
            applyBg(bg, s);
            strips.innerHTML = "";
            current = i;
            busy = false;
        }, 1400);
    }

    function start() {
        if (reduce) { return; }
        timer = setInterval(function () { go(current + 1); }, 6000);
    }
    function restart() {
        clearInterval(timer);
        start();
    }

    document.getElementById("hs-prev").addEventListener("click", function () { go(current - 1); restart(); });
    document.getElementById("hs-next").addEventListener("click", function () { go(current + 1); restart(); });

    // Awal
    applyBg(bg, slides[0]);
    markDot(0);
    start();

    // 5. Panel Match Center
    var mc = document.getElementById("mc");
    function openMc() {
        mc.classList.add("open");
        root.classList.add("mc-open");
        if (hasMotion) {
            Motion.animate(mc,
                { opacity: [0, 1], transform: ["translateY(-12px)", "translateY(0px)"] },
                { duration: 0.4 });
        }
    }
    function closeMc() {
        mc.classList.remove("open");
        root.classList.remove("mc-open");
    }
    document.getElementById("mc-open").addEventListener("click", openMc);
    document.getElementById("mc-close").addEventListener("click", closeMc);
    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { closeMc(); }
    });
});