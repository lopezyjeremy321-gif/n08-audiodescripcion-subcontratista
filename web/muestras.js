// Selector de muestras: clip × idioma en un solo reproductor, con las pistas de subtítulos y de descripciones en texto,
// y los enlaces de descarga del clip elegido. Conserva el segundo si solo cambia el idioma.
"use strict";
(function () {
  const v = document.getElementById("muestra");
  if (!v) return;
  const caja = v.closest(".reproductor");
  const textos = JSON.parse(caja.dataset.textos);
  const estado = document.getElementById("muestra-estado");
  let clip = "clip1";
  let lang = (caja.querySelector('[data-lang][aria-pressed="true"]') || {}).dataset?.lang || "en";
  function cargar(conservar) {
    const t = v.currentTime, sonando = !v.paused;
    const base = `/muestras/${clip}-${lang}`;
    [...v.querySelectorAll("track")].forEach((x) => x.remove());
    v.src = base + ".mp4";
    v.poster = base + ".jpg";
    [["subtitulos", textos.subtitulos, true], ["descripciones", textos.descripciones, false]].forEach(([k, label, def]) => {
      const tr = document.createElement("track");
      tr.kind = "captions"; tr.src = `${base}-${k}.vtt`; tr.srclang = lang; tr.label = label; tr.default = def;
      v.appendChild(tr);
    });
    caja.querySelectorAll("[data-ext]").forEach((a) => {
      const k = a.dataset.ext;
      a.href = k === "mp4" ? base + ".mp4" : `${base}-${k}${k === "guion" ? ".txt" : ".vtt"}`;
    });
    v.addEventListener("loadedmetadata", function una() {
      v.removeEventListener("loadedmetadata", una);
      if (conservar) v.currentTime = Math.min(t, v.duration || t);
      if (v.textTracks[0]) v.textTracks[0].mode = "showing";
      if (sonando) v.play().catch(() => {});
    });
    v.load();
    estado.textContent = `${clip} · ${lang.toUpperCase()}`;
  }
  caja.querySelectorAll("[data-clip]").forEach((b) => b.addEventListener("click", () => {
    clip = b.dataset.clip;
    caja.querySelectorAll("[data-clip]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    cargar(false);
  }));
  caja.querySelectorAll("[data-lang]").forEach((b) => b.addEventListener("click", () => {
    lang = b.dataset.lang;
    caja.querySelectorAll("[data-lang]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    cargar(true);
  }));
})();
