const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");
const btnRender = document.getElementById("btn-render");
const btnDownload = document.getElementById("btn-download");
const logEl = document.getElementById("log");

const CACHE_KEY = "starlit_roses_gui_gui_frames_v1";

function log(msg) {
  console.log(msg);
  logEl.textContent += msg + "\n";
  logEl.scrollTop = logEl.scrollHeight;
}
function setStatus(msg) { statusEl.textContent = msg; }

async function main() {
  const cached = localStorage.getItem(CACHE_KEY);
  if (cached) {
    const frames = JSON.parse(cached);
    playFrames(frames);
    setStatus("Загружено из кэша ❤️");
    enableButtons(frames);
    log("Кэш найден — рендер не нужен.");
    return;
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

  // шрифт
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
    document.querySelector(".stage").appendChild(canvas);
  }
  canvas.width = 540;
  canvas.height = 960;
  const ctx = canvas.getContext("2d");
  let i = 0;
  let last = performance.now();
  const fps = 18;

  function draw(now) {
    if (now - last >= 1000 / fps) {
      const img = new Image();
      img.src = "data:image/png;base64," + frames[i];
      img.onload = () => ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
      i++;
      last = now;
      if (i >= frames.length) {
        // цикл — либо один раз: замени на `return;`
        i = 0;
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
