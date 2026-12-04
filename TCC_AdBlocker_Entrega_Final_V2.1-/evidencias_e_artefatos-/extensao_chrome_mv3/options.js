// extension/src/options.js
var DEFAULT_META = {
  model_type: "logistic_regression",
  feature_mode: "M3",
  threshold: 0.9,
  vocab_size: 0
};
var cachedMeta = null;
async function loadModelMeta() {
  if (cachedMeta) return cachedMeta;
  try {
    const metaUrl = chrome.runtime.getURL("model_meta.json");
    const resp = await fetch(metaUrl);
    if (resp.ok) {
      cachedMeta = await resp.json();
      return cachedMeta;
    }
  } catch {
  }
  cachedMeta = DEFAULT_META;
  return cachedMeta;
}
function formatThreshold(val) {
  return val >= 0.99 ? val.toFixed(6) : val.toFixed(2);
}
async function loadOptions() {
  const [stored, meta] = await Promise.all([
    chrome.storage.local.get(["mode", "threshold", "strategy"]),
    loadModelMeta()
  ]);
  const fallbackThreshold = typeof meta.threshold === "number" ? meta.threshold : DEFAULT_META.threshold;
  document.getElementById("modeSelect").value = stored.mode === "hide" ? "hide" : "observe";
  const thr = typeof stored.threshold === "number" ? stored.threshold : fallbackThreshold;
  document.getElementById("thresholdInput").value = formatThreshold(thr);
  const stratEl = document.getElementById("strategySelect");
  if (stratEl) {
    stratEl.value = stored.strategy === "service_worker" ? "service_worker" : "content_bundle";
  }
  const infoEl = document.getElementById("modelInfo");
  if (infoEl) {
    const vocabN = Number(meta.vocab_size ?? 0);
    const featMode = meta.feature_mode ?? "M3";
    infoEl.textContent = `Modelo local ativo: ${meta.model_type} (${vocabN} n-gramas, modo ${featMode}, limiar padr\xE3o ${formatThreshold(fallbackThreshold)}).`;
  }
}
async function saveOptions() {
  const meta = await loadModelMeta();
  const fallbackThreshold = typeof meta.threshold === "number" ? meta.threshold : DEFAULT_META.threshold;
  const mode = document.getElementById("modeSelect").value === "hide" ? "hide" : "observe";
  const rawThresh = Number.parseFloat(document.getElementById("thresholdInput").value);
  const threshold = Number.isFinite(rawThresh) ? Math.min(0.999999, Math.max(0.1, rawThresh)) : fallbackThreshold;
  const stratEl = document.getElementById("strategySelect");
  const strategy = stratEl && stratEl.value === "service_worker" ? "service_worker" : "content_bundle";
  await chrome.storage.local.set({ mode, threshold, strategy });
  document.getElementById("status").textContent = "Configura\xE7\xF5es salvas localmente.";
}
document.addEventListener("DOMContentLoaded", () => {
  void loadOptions();
  document.getElementById("saveBtn").addEventListener("click", () => {
    void saveOptions();
  });
});
