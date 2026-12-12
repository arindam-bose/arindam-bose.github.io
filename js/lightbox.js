/* Lightbox for .gallery grids: clicking a tile opens it in a modal instead of a new page.
   Arrow keys / buttons / swipe step through the gallery; Esc, × or the backdrop close it.
   Without JavaScript the tiles stay plain links to the full image. */
(function () {
	var box, stage, caption, counter, tiles = [], index = 0, touchX = null;

	function build() {
		box = document.createElement("div");
		box.className = "lightbox";
		box.setAttribute("role", "dialog");
		box.setAttribute("aria-modal", "true");
		box.innerHTML =
			'<button class="lb-close" aria-label="Close">&times;</button>' +
			'<button class="lb-prev" aria-label="Previous">&#8249;</button>' +
			'<div class="lb-stage"></div>' +
			'<button class="lb-next" aria-label="Next">&#8250;</button>' +
			'<div class="lb-bar"><span class="lb-caption"></span><span class="lb-counter"></span></div>';
		document.body.appendChild(box);
		stage = box.querySelector(".lb-stage");
		caption = box.querySelector(".lb-caption");
		counter = box.querySelector(".lb-counter");

		box.querySelector(".lb-close").onclick = close;
		box.querySelector(".lb-prev").onclick = function () { step(-1); };
		box.querySelector(".lb-next").onclick = function () { step(1); };
		box.addEventListener("click", function (e) {
			if (e.target === box || e.target === stage) close();
		});
		box.addEventListener("touchstart", function (e) {
			touchX = e.touches[0].clientX;
		}, { passive: true });
		box.addEventListener("touchend", function (e) {
			if (touchX === null) return;
			var dx = e.changedTouches[0].clientX - touchX;
			touchX = null;
			if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1);
		});
	}

	function show(i) {
		index = (i + tiles.length) % tiles.length;
		var a = tiles[index], src = a.getAttribute("href"), el;
		if (/\.mp4$/i.test(src)) {
			el = document.createElement("video");
			el.controls = true;
			el.autoplay = true;
			el.playsInline = true;
		} else {
			el = document.createElement("img");
			var thumb = tiles.filter(function (t) { return t.title === a.title && t.querySelector("img"); })[0];
			el.alt = thumb ? thumb.querySelector("img").alt : "";
		}
		el.src = src;
		stage.innerHTML = "";
		stage.appendChild(el);
		caption.textContent = (a.title || "") +
			(a.dataset.part ? "  \u00b7  photo " + a.dataset.part.replace(" / ", " of ") : "");
		counter.textContent = (index + 1) + " / " + tiles.length;
		// Warm the cache for the neighbours so stepping feels instant.
		[index - 1, index + 1].forEach(function (j) {
			var n = tiles[(j + tiles.length) % tiles.length].getAttribute("href");
			if (!/\.mp4$/i.test(n)) new Image().src = n;
		});
	}

	function step(d) { show(index + d); }

	function open(grid, a) {
		if (!box) build();
		tiles = Array.prototype.slice.call(grid.querySelectorAll("a.photo"));
		show(tiles.indexOf(a));
		box.classList.add("open");
		document.body.classList.add("lb-lock");
		document.addEventListener("keydown", onKey);
	}

	function close() {
		box.classList.remove("open");
		document.body.classList.remove("lb-lock");
		stage.innerHTML = "";
		document.removeEventListener("keydown", onKey);
	}

	function onKey(e) {
		if (e.key === "Escape") close();
		else if (e.key === "ArrowLeft") step(-1);
		else if (e.key === "ArrowRight") step(1);
	}

	document.addEventListener("click", function (e) {
		if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey) return;
		var a = e.target.closest && e.target.closest(".gallery a.photo");
		if (!a) return;
		e.preventDefault();
		open(a.closest(".gallery"), a);
	});
})();
