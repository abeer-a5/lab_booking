// Takvimde boş alana tıklayınca rezervasyon formunu doldurur.
document.querySelectorAll(".track").forEach(function(track) {
    track.addEventListener("click", function(event) {
        if (track.dataset.active !== "1" || event.target.closest(".seg")) return;
        const rect = track.getBoundingClientRect();
        const fraction = Math.max(0, Math.min(0.999, (event.clientX - rect.left) / rect.width));
        const start = 8 + Math.floor(fraction * 24) / 2;
        const end = Math.min(start + 1, 20);
        function hour(value) {
            return String(Math.floor(value)).padStart(2, "0") + (value % 1 ? ":30" : ":00");
        }
        document.getElementById("f-eq").value = track.dataset.equipment;
        document.getElementById("f-start").value = hour(start);
        document.getElementById("f-end").value = hour(end);
        document.querySelectorAll(".device-row").forEach(row => row.classList.remove("picked"));
        track.closest(".device-row").classList.add("picked");
        document.getElementById("f-start").focus();
    });
});
