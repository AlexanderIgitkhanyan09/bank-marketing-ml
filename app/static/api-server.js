// Backend for the local Flask version: calls the Python API.
window.API = {
  sampleUrl: "/sample.csv",
  copyInsteadOfDownload: false,
  async predict(data) {
    const res = await fetch("/api/predict", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data),
    });
    const out = await res.json();
    if (!res.ok) throw new Error(out.error || "Prediction failed");
    return out;
  },
  async score(file) {
    const fd = new FormData(); fd.append("file", file);
    const res = await fetch("/api/score", { method: "POST", body: fd });
    const out = await res.json();
    if (!res.ok) throw new Error(out.error || "Scoring failed");
    return out;
  },
};
