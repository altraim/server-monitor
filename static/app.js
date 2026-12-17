(() => {
  const POLL_MS = 2000;
  const CLOCK_MS = 1000;
  const els = {
    cpu: document.getElementById("val-cpu"),
    ram: document.getElementById("val-ram"),
    storage: document.getElementById("val-storage"),
    fillCpu: document.getElementById("fill-cpu"),
    fillRam: document.getElementById("fill-ram"),
    fillStorage: document.getElementById("fill-storage"),
    state: document.getElementById("state"),
    stateText: document.getElementById("state-text"),
    host: document.getElementById("host"),
    stamp: document.getElementById("stamp"),
  };

  const clamp = (n) => Math.max(0, Math.min(100, Number(n) || 0));

  function paint(fill, valueEl, raw) {
    const v = clamp(raw);
    fill.style.width = `${v}%`;
    valueEl.textContent = `${Math.round(v)}%`;
  }

  function setLinked(linked) {
    els.state.classList.toggle("lost", !linked);
    els.stateText.textContent = linked ? "connected" : "reconnecting";
  }

  function stamp() {
    const d = new Date();
    const p = (n) => String(n).padStart(2, "0");
    els.stamp.textContent = `${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
  }

  async function poll() {
    try {
      const res = await fetch("api/stats", { cache: "no-store" });
      if (!res.ok) throw new Error(String(res.status));
      const data = await res.json();
      paint(els.fillCpu, els.cpu, data.cpu);
      paint(els.fillRam, els.ram, data.ram);
      paint(els.fillStorage, els.storage, data.storage);
      if (data.host) els.host.textContent = data.host;
      setLinked(true);
    } catch {
      setLinked(false);
    }
  }

  stamp();
  setInterval(stamp, CLOCK_MS);
  poll();
  setInterval(poll, POLL_MS);
})();
