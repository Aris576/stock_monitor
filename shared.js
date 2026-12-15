/* ================= 共用深色樣式注入 ================= */
(function injectSharedStyles() {
  const style = document.createElement("style");
  style.textContent = `
    * { box-sizing: border-box; }
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 16px; line-height: 1.5; }
    .container { max-width: 1180px; margin: 0 auto; }
    .header-bar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }
    h1 { font-size: 1.24rem; color: #38bdf8; margin: 0; }
    .market-tabs { display: flex; gap: 6px; background: #1e293b; padding: 5px; border-radius: 10px; border: 1px solid #334155; flex-wrap: wrap; }
    .nav-link { text-decoration: none; color: #94a3b8; padding: 7px 11px; border-radius: 7px; font-size: 0.84rem; font-weight: bold; transition: 0.2s; white-space: nowrap; }
    .nav-link:hover { color: #f8fafc; background: rgba(255,255,255,0.05); }
    .nav-link.active { background: #0284c7; color: #ffffff; }
    .nav-link.active-emerald { background: #059669; color: #ffffff; }
    .nav-link.active-amber { background: #d97706; color: #ffffff; }
    .nav-link.active-purple { background: #7c3aed; color: #ffffff; }
    .nav-link.active-rose { background: #e11d48; color: #ffffff; }
    .nav-link.active-gold { background: #eab308; color: #0f172a; }

    .control-box { background: #1e293b; padding: 12px 14px; border-radius: 12px; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 12px; border: 1px solid #334155; }
    select, input[type="text"], input[type="number"], .btn { padding: 9px 13px; font-size: 0.9rem; border-radius: 8px; border: 1px solid #475569; }
    select, input[type="text"], input[type="number"] { background: #0f172a; color: #f8fafc; }
    .btn { font-weight: bold; cursor: pointer; border: none; color: #fff; background: #0284c7; }
    .btn-green { background: #16a34a; }
    .btn-amber { background: #d97706; }
    .btn-purple { background: #7c3aed; }
    .btn-rose { background: #e11d48; }
    .btn:disabled { background: #475569; cursor: not-allowed; }

    .card { background: #1e293b; border-radius: 12px; padding: 14px; margin-bottom: 14px; border: 1px solid #334155; overflow-x: auto; }
    .card h2 { font-size: 1.02rem; margin: 0 0 10px 0; color: #7dd3fc; border-bottom: 1px solid #334155; padding-bottom: 8px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
    th, td { padding: 9px 8px; text-align: left; border-bottom: 1px solid #334155; white-space: nowrap; }
    th { color: #94a3b8; }
    .red-text { color: #f87171; font-weight: bold; }
    .green-text { color: #4ade80; font-weight: bold; }
    .gold-text { color: #fbbf24; font-weight: bold; }
    .badge { display: inline-block; background: #334155; color: #f1f5f9; padding: 3px 8px; border-radius: 6px; font-size: 0.78rem; font-weight: 600; }
    .btn-fav-star { background: rgba(30,41,59,0.9); color: #94a3b8; border: 1px solid #475569; padding: 4px 9px; border-radius: 6px; font-size: 0.78rem; font-weight: bold; cursor: pointer; }
    .btn-fav-star.is-fav { background: rgba(245,158,11,0.2); color: #fbbf24; border-color: #f59e0b; }
    .btn-jump { background: rgba(124,58,237,0.22); color: #c4b5fd; border: 1px solid #7c3aed; padding: 4px 10px; border-radius: 6px; font-size: 0.78rem; font-weight: bold; text-decoration: none; display: inline-block; }
    .btn-jump:hover { background: #7c3aed; color: #fff; }
    .progress-track { width: 100%; height: 8px; background: #334155; border-radius: 999px; overflow: hidden; margin: 5px 0; }
    .progress-fill { height: 100%; border-radius: 999px; }
    @media (max-width: 768px) {
      body { padding: 10px; }
      h1 { width: 100%; text-align: center; font-size: 1.12rem; }
      .market-tabs { width: 100%; justify-content: center; }
      .nav-link { flex: 1 1 auto; text-align: center; font-size: 0.78rem; padding: 7px 6px; }
    }
  `;
  document.head.appendChild(style);
})();

/* ================= 共用導覽列渲染 ================= */
function renderTopNav(activeKey) {
  const navItems = [
    { key: "QUOTE",    href: "index.html",    label: "📊 即時行情",   cls: "active-emerald" },
    { key: "LEADER",   href: "leader.html",   label: "👑 龍頭股",     cls: "active-amber" },
    { key: "SINGLE",   href: "single.html",   label: "🔍 個股診斷",   cls: "active-purple" },
    { key: "BREAKOUT", href: "breakout.html", label: "🚀 飆股分析",   cls: "active-rose" },
    { key: "STRATEGY", href: "strategy.html", label: "🇹🇼🇺🇸 策略分析", cls: "active" },
    { key: "GURU",     href: "guru.html",     label: "🏆 名人持倉",   cls: "active-gold" }
  ];
  const linksHtml = navItems.map(it =>
    `<a href="${it.href}" class="nav-link ${activeKey === it.key ? it.cls : ""}">${it.label}</a>`
  ).join("");
  document.getElementById("topNavContainer").innerHTML = `
    <div class="header-bar">
      <h1>📊 台美股即時行情與策略控制台</h1>
      <nav class="market-tabs">${linksHtml}</nav>
    </div>
  `;
}

/* ================= ⭐ 我的最愛跨頁共用讀寫 ================= */
const DEFAULT_FAVORITES = [
  { symbol: "6282.TW", name: "康舒" },
  { symbol: "3037.TW", name: "欣興" },
  { symbol: "2845.TW", name: "遠東銀" },
  { symbol: "2330.TW", name: "台積電" },
  { symbol: "00919.TW", name: "群益台灣精選高息" }
];

function getFavorites() {
  try {
    const arr = JSON.parse(localStorage.getItem("user_favorite_stocks_v1") || "null");
    if (Array.isArray(arr)) return arr;
  } catch (e) {}
  localStorage.setItem("user_favorite_stocks_v1", JSON.stringify(DEFAULT_FAVORITES));
  return [...DEFAULT_FAVORITES];
}

function isFavoriteStock(symbol) {
  return getFavorites().some(f => f.symbol === symbol);
}

function toggleFavoriteStock(symbol, name) {
  const list = getFavorites();
  const idx = list.findIndex(f => f.symbol === symbol);
  if (idx >= 0) list.splice(idx, 1);
  else list.unshift({ symbol, name: name || symbol });
  localStorage.setItem("user_favorite_stocks_v1", JSON.stringify(list));
  return idx < 0;
}

/* ================= 共用即時報價與歷史 K 線抓取 ================= */
function toCnyesSymbol(symbol) {
  const s = symbol.trim().toUpperCase();
  if (s === "^TWII") return "TWS:TSE01:INDEX";
  if (s === "^GSPC") return "USI:SPX:INDEX";
  if (s === "^NDX")  return "USI:NDX:INDEX";
  const bare = s.replace(/\.TWO?$/, "");
  if (/^\d{4,6}[A-Z]?$/.test(bare)) return `TWS:${bare}:STOCK`; return `USS:${s.replace("-", ".")}:STOCK`;
}

async function fetchStockHistoryAndQuote(symbol) {
  const cSym = toCnyesSymbol(symbol);
  const nowSec = Math.floor(Date.now() / 1000) + 86400;
  const pastSec = nowSec - 420 * 86400;
  try {
    const [histResp, quoteResp] = await Promise.all([
      fetch(`https://ws.api.cnyes.com/ws/api/v1/charting/history?resolution=D&symbol=${encodeURIComponent(cSym)}&from=${nowSec}&to=${pastSec}`, { cache: "no-store" }), fetch(`https://ws.api.cnyes.com/ws/api/v1/quote/quotes/${encodeURIComponent(cSym)}`, { cache: "no-store" }).catch(() => null)
    ]);
    if (!histResp.ok) return null;
    const d = (await histResp.json())?.data;
    if (!d || !Array.isArray(d.c) || d.c.length < 20) return null;

    let closes = d.c.map(Number), highs = d.h.map(Number), lows = d.l.map(Number);
    const times = Array.isArray(d.t) ? d.t.map(Number) : [];
    if (times.length >= 2 && times[0] > times[times.length - 1]) { closes.reverse(); highs.reverse(); lows.reverse(); }

    const validC = [], validH = [], validL = [];
    for (let i = 0; i < closes.length; i++) {
      if (!isNaN(closes[i]) && closes[i] > 0) { validC.push(closes[i]); validH.push(highs[i]); validL.push(lows[i]); }
    }
    let liveQ = null;
    if (quoteResp && quoteResp.ok) {
      const qJson = await quoteResp.json().catch(() => null);
      if (Array.isArray(qJson?.data) && qJson.data[0]) liveQ = qJson.data[0];
    }
    const q = liveQ || d.quote || {};
    const curr = Math.round((q["6"] != null && Number(q["6"]) > 0 ? Number(q["6"]) : validC[validC.length - 1]) * 100) / 100;
    const prev = q["21"] != null && Number(q["21"]) > 0 ? Number(q["21"]) : (validC[validC.length - 2] || curr);
    const diff = q["11"] != null ? Math.round(Number(q["11"]) * 100) / 100 : Math.round((curr - prev) * 100) / 100;
    const pct  = q["56"] != null ? Math.round(Number(q["56"]) * 100) / 100 : (prev ? Math.round((diff / prev) * 10000) / 100 : 0);

    if (curr > 0 && Math.abs(curr - validC[validC.length - 1]) > 0.001) {
      validC.push(curr); validH.push(curr); validL.push(curr);
    }
    return { curr, diff, pct, closes: validC, highs: validH, lows: validL, name: q["200009"] || "" };
  } catch (e) { return null; }
}

async function fetchTwPeRatio(bareCode) {
  try {
    const startDt = new Date(Date.now() - 30 * 24 * 3600 * 1000).toISOString().slice(0, 10);
    const resp = await fetch(`https://api.finmindtrade.com/api/v4/data?dataset=TaiwanStockPER&data_id=${encodeURIComponent(bareCode)}&start_date=${startDt}`);
    if (!resp.ok) return null;
    const rows = (await resp.json())?.data;
    if (!Array.isArray(rows) || !rows.length) return null;
    const last = rows[rows.length - 1];
    return Number(last.PER) > 0 ? { per: Math.round(Number(last.PER) * 100) / 100, pbr: Number(last.PBR) || null, dy: Number(last.dividend_yield) ?? null } : null;
  } catch (e) { return null; }
}
