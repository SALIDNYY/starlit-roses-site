const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");
const btnRender = document.getElementById("btn-render");
const btnDownload = document.getElementById("btn-download");
const logEl = document.getElementById("log");

const CACHE_KEY = "starlit_roses_gui_gui_anim_v2";

function log(msg) {
  console.log(msg);
  logEl.textContent += msg + "\n";
  logEl.scrollTop = logEl.scrollHeight;
}
function setStatus(msg) { statusEl.textContent = msg; }

async function main() {
  const cached = localStorage.getItem(CACHE_KEY);
  if (cached) {
    try {
      const frames = JSON.parse(cached);
      if (Array.isArray(frames) && frames.length) {
        playFrames(frames);
        setStatus("Загружено из кэша ❤️");
        enableButtons(frames);
        return;
      }
    } catch (e) {}
  }

  setStatus("Загрузка Python-среды…");
  const pyodide = await loadPyodide({
    indexURL: "https://cdn.jsdelivr.net/pyodide/v0.26.2/full/",
  });

  setStatus("Установка пакетов…");
  await pyodide.loadPackage(["numpy", "pygame-ce"]);

  setStatus("Загрузка скрипта…");
  const renderCode = await (await fetch("render.py")).text();
  pyodide.FS.writeFile("/home/pyodide/render.py", renderCode);

  try {
    const fontResp = await fetch("NotoSansSC-Regular.otf");
    const fontBuf = await fontResp.arrayBuffer();
    pyodide.FS.writeFile("/home/pyodide/NotoSansSC-Regular.otf", new Uint8Array(fontBuf));
  } catch (e) {
    log("Шрифт не загружен: " + e);
  }

  setStatus("Рендер (анимация)…");
  btnRender.disabled = true;

  try {
    const json = await pyodide.runPythonAsync(`
import sys, json
sys.path.insert(0, "/home/pyodide")
import render
json.dumps(render.render_frames())
`);
    const frames = JSON.parse(json);
    try { localStorage.setItem(CACHE_KEY, json); } catch (e) {}
    playFrames(frames);
    setStatus("Готово ❤️");
    enableButtons(frames);
  } catch (err) {
    log("Ошибка: " + err);
    setStatus("Ошибка — см. лог");
  }
}

let rafId = null;
function playFrames(frames) {
  resultEl.hidden = true;
  let canvas = document.getElementById("anim");
  if (!canvas) {
    canvas = document.createElement("canvas");
    canvas.id = "anim";
    canvas.style.maxWidth = "100%";
    canvas.style.borderRadius = "10px";
    canvas.style.display = "block";
    document.querySelector(".stage").appendChild(canvas);
  }
  const W = 540, H = 960;
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext("2d");

  // Предзагрузка картинок
  const imgs = frames.map((b64) => {
    const im = new Image();
    im.src = "data:image/png;base64," + b64;
    return im;
  });

  let i = 0;
  let last = 0;
  const FPS = 24;             // скорость проигрывания — 60 кадров за 2.5 сек
  const stepMs = 1000 / FPS;

  function draw(now) {
    if (!last) last = now;
    if (now - last >= stepMs) {
      const img = imgs[i];
      if (img && img.complete) {
        ctx.clearRect(0, 0, W, H);
        ctx.drawImage(img, 0, 0, W, H);
      }
      i++;
      last = now;
      if (i >= imgs.length) {
        // финальный кадр — стоп
        ctx.clearRect(0, 0, W, H);
        ctx.drawImage(imgs[imgs.length - 1], 0, 0, W, H);
        cancelAnimationFrame(rafId);
        rafId = null;
        return;
      }
    }
    rafId = requestAnimationFrame(draw);
  }

  if (rafId) cancelAnimationFrame(rafId);
  rafId = requestAnimationFrame(draw);
}

function enableButtons(frames) {
  btnRender.disabled = false;
  btnDownload.disabled = false;
  btnRender.onclick = () => {
    localStorage.removeItem(CACHE_KEY);
    location.reload();
  };
  btnDownload.onclick = () => {
    const a = document.createElement("a");
    a.href = "data:image/png;base64," + frames[frames.length - 1];
    a.download = "Gui_gui_Starlit_Roses.png";
    a.click();
  };
}

main().catch((err) => {
  log("Фатальная ошибка: " + err);
  setStatus("Ошибка загрузки — см. лог");
});
