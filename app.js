const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");
const btnRender = document.getElementById("btn-render");
const btnDownload = document.getElementById("btn-download");
const logEl = document.getElementById("log");

const CACHE_KEY = "starlit_roses_gui_gui_v1";

function log(msg) {
  console.log(msg);
  logEl.textContent += msg + "\n";
  logEl.scrollTop = logEl.scrollHeight;
}
function setStatus(msg) { statusEl.textContent = msg; }

async function main() {
  const cached = localStorage.getItem(CACHE_KEY);
  if (cached) {
    showImage(cached);
    setStatus("Загружено из кэша ❤️");
    enableButtons();
    log("Кэш найден — рендер не нужен.");
    return;
  }

  setStatus("Загрузка Python-среды…");
  log("Загрузка Pyodide…");
  const pyodide = await loadPyodide({
    indexURL: "https://cdn.jsdelivr.net/pyodide/v0.26.2/full/",
  });

  log("Установка пакетов…");
  setStatus("Установка пакетов…");
  await pyodide.loadPackage(["numpy", "pygame-ce"]);

  log("Загрузка starlit_roses.py…");
  setStatus("Загрузка скрипта…");
  const srCode = await (await fetch("starlit_roses.py")).text();
  const renderCode = await (await fetch("render.py")).text();

  pyodide.FS.writeFile("/home/pyodide/starlit_roses.py", srCode);
  pyodide.FS.writeFile("/home/pyodide/render.py", renderCode);

  // Шрифт для китайской надписи
  log("Загрузка шрифта…");
  try {
    const fontResp = await fetch("NotoSansSC-Regular.otf");
    const fontBuf = await fontResp.arrayBuffer();
    pyodide.FS.writeFile("/home/pyodide/NotoSansSC-Regular.otf", new Uint8Array(fontBuf));
    log("Шрифт загружен.");
  } catch (e) {
    log("Шрифт не загружен, будет fallback: " + e);
  }

  log("Рендер…");
  setStatus("Рендер (может занять до минуты)…");
  btnRender.disabled = true;

  try {
    const b64 = await pyodide.runPythonAsync(`
import sys
sys.path.insert(0, "/home/pyodide")
import render
render.render_png()
`);
    localStorage.setItem(CACHE_KEY, b64);
    showImage(b64);
    setStatus("Готово ❤️");
    enableButtons();
    log("Рендер завершён.");
  } catch (err) {
    log("Ошибка: " + err);
    setStatus("Ошибка — см. лог");
  }
}

function showImage(b64) {
  resultEl.src = "data:image/png;base64," + b64;
  resultEl.hidden = false;
  statusEl.hidden = true;
}

function enableButtons() {
  btnRender.disabled = false;
  btnDownload.disabled = false;
  btnRender.onclick = () => {
    localStorage.removeItem(CACHE_KEY);
    location.reload();
  };
  btnDownload.onclick = () => {
    const a = document.createElement("a");
    a.href = resultEl.src;
    a.download = "Gui_gui_Starlit_Roses.png";
    a.click();
  };
}

main().catch((err) => {
  log("Фатальная ошибка: " + err);
  setStatus("Ошибка загрузки — см. лог");
});
