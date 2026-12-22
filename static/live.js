// Live updates via WebSocket (Django Channels)
(function () {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const dot = document.getElementById("live-dot"), txt = document.getElementById("live-text");
  function toast(msg) {
    const t = document.createElement("div"); t.className = "toast"; t.textContent = msg;
    document.getElementById("toasts").appendChild(t); setTimeout(() => t.remove(), 6000);
  }
  async function refreshStats() {
    const el = document.querySelector("[data-stat]"); if (!el) return;
    const s = await (await fetch("/stats/")).json();
    document.querySelectorAll("[data-stat]").forEach(e => e.textContent = s[e.dataset.stat]);
  }
  function connect() {
    const ws = new WebSocket(`${proto}://${location.host}/ws/updates/`);
    ws.onopen = () => { if (dot) dot.className = "dot"; if (txt) txt.textContent = "live"; };
    ws.onclose = () => { if (dot) dot.className = "dot off"; if (txt) txt.textContent = "reconnecting…"; setTimeout(connect, 3000); };
    ws.onmessage = e => {
      const d = JSON.parse(e.data); toast(d.message); refreshStats();
      if (d.kind === "bed" && document.getElementById("beds")) setTimeout(() => location.reload(), 800);
    };
  }
  connect();
})();
