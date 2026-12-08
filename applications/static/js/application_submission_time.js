(function () {
    function updateTimestamp(timestamp) {
        var text = timestamp.querySelector(".application-submitted-text");
        if (!text) {
            return;
        }

        timestamp.classList.remove("is-overflowing");
        timestamp.style.removeProperty("--application-submitted-distance");
        timestamp.style.removeProperty("--application-submitted-duration");

        var overflow = text.scrollWidth - timestamp.clientWidth;
        if (overflow > 1) {
            timestamp.style.setProperty(
                "--application-submitted-distance",
                "-" + overflow + "px"
            );
            timestamp.style.setProperty(
                "--application-submitted-duration",
                Math.max(7, Math.min(14, overflow / 20 + 4)) + "s"
            );
            timestamp.classList.add("is-overflowing");
        }
    }

    function initialize() {
        var timestamps = document.querySelectorAll(".application-submitted-at");
        if (!timestamps.length) {
            return;
        }

        if ("ResizeObserver" in window) {
            var observer = new ResizeObserver(function (entries) {
                entries.forEach(function (entry) {
                    updateTimestamp(entry.target);
                });
            });
            timestamps.forEach(function (timestamp) {
                updateTimestamp(timestamp);
                observer.observe(timestamp);
            });
        } else {
            timestamps.forEach(updateTimestamp);
            window.addEventListener("resize", function () {
                timestamps.forEach(updateTimestamp);
            });
        }

        if (document.fonts && document.fonts.ready) {
            document.fonts.ready.then(function () {
                timestamps.forEach(updateTimestamp);
            });
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", initialize);
    } else {
        initialize();
    }
})();
