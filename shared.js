/* ================= 共用深色樣式注入（插入在 head 最上方，絕不覆蓋頁面自訂 CSS） ================= */
(function injectSharedStyles() {
  const style = document.createElement("style");
  style.id = "shared-base-styles";
  style.textContent = `
    * { box-sizing: border-box; }
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 16px; line-height: 1.5; }
    .container { max-width: 1180px; margin: 0 auto; }

    /* 頂部標題與導覽列 */
    .header-bar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }
    h1 { font-size: 1.24rem; color: #38bdf8; margin: 0; letter-spacing: 0.5px; }
    .home-title-link { color: #38bdf8; text-decoration: none; transition: 0.2s; }
    .home-title-link:hover { color: #7dd3fc; text-decoration: underline; }
    .market-tabs { display: flex; gap: 6px; background: #1e293b; padding: 5px; border-radius: 10px; border: 1px solid #334155; flex-wrap: wrap; }
    .nav-link { text-decoration: none; color: #94a3b8; padding: 7px 11px; border-radius: 7px; font-size: 0.84rem; font-weight: bold; transition: 0.2s; white-space: nowrap; }
    .nav-link:hover { color: #f8fafc; background: rgba(255,255,255,0.05); }
    .nav-link.active { background: #0284c7; color: #ffffff; }
    .nav-link.active-emerald { background: #059669; color: #ffffff; }
    .nav-link.active-amber { background: #d97706; color: #ffffff; }
    .nav-link.active-purple { background: #7c3aed; color: #ffffff; }
    .nav-link.active-rose { background: #e11d48; color: #ffffff; }
    .nav-link.active-gold { background: #eab308; color: #0f172a; }
    .nav-link.active-cyan { background: #0891b2; color: #ffffff; }

    /* 控制列與按鈕 */
    .control-box { background: #1e293b; padding: 12px 14px; border-radius: 12px; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 12px; border: 1px solid #334155; }
    select, input[type="text"], input[type="number"], input[type="date"], .btn { padding: 9px 13px; font-size: 0.9rem; border-radius: 8px; border: 1px solid #475569; }
    select, input[type="text"], input[type="number"], input[type="date"] { background: #0f172a; color: #f8fafc; }
    .btn { font-weight: bold; cursor: pointer; border: none; color: #fff; background: #0284c7; white-space: nowrap; }
    .btn-green { background: #16a34a; }
    .btn-amber { background: #d97706; }
    .btn-purple { background: #7c3aed; }
    .btn-rose { background: #e11d48; }
    .btn:disabled { background: #475569; cursor: not-allowed; }

    /* 通用卡片與易讀性升級表格 */
    .card { background: #1e293b; border-radius: 12px; padding: 14px; margin-bottom: 14px; border: 1px solid #334155; overflow-x: auto; }
    .card h2 { font-size: 1.02rem; margin: 0 0 10px 0; color: #7dd3fc; border-bottom: 1px solid #334155; padding-bottom: 8px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.88rem; font-variant-numeric: tabular-nums; }
    th { color: #94a3b8; font-weight: 600; font-size: 0.78rem; text-align: left; padding: 10px 8px; border-bottom: 2px solid #334155; background: rgba(15, 23, 42, 0.55); white-space: nowrap; }
    td { padding: 11px 8px; text-align: left; border-bottom: 1px solid #263349; vertical-align: middle; }
    tbody tr:nth-child(even) { background: rgba(15, 23, 42, 0.35); }
    tbody tr:hover { background: rgba(56, 189, 248, 0.08); }

    .m-lbl { display: none; }
    .num-col { text-align: right; white-space: nowrap; }
    .cell-main { font-weight: 700; font-size: 0.94rem; color: #f8fafc; line-height: 1.3; }
    .cell-sub  { font-size: 0.76rem; color: #94a3b8; margin-top: 2px; line-height: 1.3; }
    .sig-pill  { display: inline-block; padding: 4px 9px; border-radius: 6px; font-size: 0.78rem; font-weight: 700; white-space: nowrap; }
    .sig-buy   { background: rgba(74, 222, 128, 0.16); color: #4ade80; border: 1px solid rgba(74, 222, 128, 0.45); }
    .sig-sell  { background: rgba(251, 191, 36, 0.16); color: #fbbf24; border: 1px solid rgba(251, 191, 36, 0.45); }
    .sig-stop  { background: rgba(248, 113, 113, 0.16); color: #f87171; border: 1px solid rgba(248, 113, 113, 0.45); }
    .sig-wait  { background: rgba(148, 163, 184, 0.14); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.35); }

    .red-text { color: #f87171; font-weight: bold; }
    .green-text { color: #4ade80; font-weight: bold; }
    .gold-text { color: #fbbf24; font-weight: bold; }
    .badge { display: inline-block; background: #334155; color: #f1f5f9; padding: 3px 8px; border-radius: 6px; font-size: 0.78rem; font-weight: 600; }
    .btn-fav-star { background: rgba(30,41,59,0.9); color: #94a3b8; border: 1px solid #475569; padding: 4px 9px; border-radius: 6px; font-size: 0.78rem; font-weight: bold; cursor: pointer; white-space: nowrap; }
    .btn-fav-star.is-fav { background: rgba(245,158,11,0.2); color: #fbbf24; border-color: #f59e0b; }
    .btn-jump { background: rgba(124,58,237,0.22); color: #c4b5fd; border: 1px solid #7c3aed; padding: 4px 10px; border-radius: 6px; font-size: 0.78rem; font-weight: bold; text-decoration: none; display: inline-block; white-space: nowrap; }
    .btn-jump:hover { background: #7c3aed; color: #fff; }
    .progress-track { width: 100%; height: 8px; background: #334155; border-radius: 999px; overflow: hidden; margin: 5px 0; }
    .progress-fill { height: 100%; border-radius: 999px; }

    @media (max-width: 768px) {
      body { padding: 10px 8px; }
      h1 { width: 100%; text-align: center; font-size: 1.12rem; }
      .market-tabs { width: 100%; justify-content: center; gap: 5px; }
      .nav-link { flex: 1 1 30%; text-align: center; font-size: 0.78rem; padding: 7px 4px; }
      .control-box > select, .control-box > input, .control-box > button { width: 100%; }
      .card, .sop-card { padding: 12px 10px; }
      .card table, .card thead, .card tbody, .card th, .card td, .card tr,
      .sop-card table, .sop-card thead, .sop-card tbody, .sop-card th, .sop-card td, .sop-card tr { display: block; width: 100%; }
      .card thead, .sop-card thead { display: none; }
      .card tbody tr, .sop-card tbody tr { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; background: #0f172a; border: 1px solid #3b4d66; border-radius: 12px; padding: 13px; margin-bottom: 13px; }
      .card tbody tr:nth-child(even), .sop-card tbody tr:nth-child(even) { background: #0f172a; }
      .card tbody td:first-child, .sop-card tbody td:first-child { grid-column: 1 / -1; border-bottom: 1px solid #263349; padding: 0 0 9px 0; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; }
      .m-lbl { display: block; font-size: 0.72rem; font-weight: 700; color: #7dd3fc; letter-spacing: 0.3px; margin-bottom: 4px; padding-bottom: 3px; border-bottom: 1px dashed rgba(148, 163, 184, 0.2); }
      .card tbody td:not(:first-child):not(:last-child), .sop-card tbody td:not(:first-child) { background: #162235; border: 1px solid #28374d; border-radius: 9px; padding: 9px 10px; font-size: 0.9rem; line-height: 1.5; text-align: left; }
      .card tbody td.num-col, .sop-card tbody td.num-col { text-align: left; white-space: normal; }
      .card tbody td.mobile-full, .sop-card tbody td.mobile-full { grid-column: 1 / -1; }
      .card tbody td:last-child { grid-column: 1 / -1; display: flex; gap: 8px; padding: 4px 0 0 0; border: none; background: transparent; }
      .card tbody td:last-child button, .card tbody td:last-child a { flex: 1; text-align: center; padding: 10px; font-size: 0.9rem; border-radius: 8px; }
    }
  `;
  const head = document.head;
  if (head.firstChild) head.insertBefore(style, head.firstChild);
  else head.appendChild(style);
})();

/* ================= 共用導覽列渲染 ================= */
function renderTopNav(activeKey) {
  const navItems = [
    { key: "QUOTE",     href: "index.html",     label: "📊 即時行情",   cls: "active-emerald" },
    { key: "PORTFOLIO", href: "portfolio.html", label: "💼 持倉狀態",   cls: "active-cyan" },
    { key: "CRYPTO",    href: "crypto.html",    label: "🪙 加密貨幣",   cls: "active-amber" },
    { key: "SINGLE",    href: "single.html",    label: "🔍 個股診斷",   cls: "active-purple" },
    { key: "BREAKOUT",  href: "breakout.html",  label: "🚀 飆股分析",   cls: "active-rose" },
    { key: "STRATEGY",  href: "strategy.html",  label: "🇹🇼🇺🇸 策略分析", cls: "active" },
    { key: "GURU",      href: "guru.html",      label: "🏆 名人持倉",   cls: "active-gold" }
  ];
  const linksHtml = navItems.map(it =>
    `<a href="${it.href}" class="nav-link ${activeKey === it.key ? it.cls : ""}">${it.label}</a>`
  ).join("");
  const container = document.getElementById("topNavContainer");
  if (container) {
    container.innerHTML = `
      <div class="header-bar">
        <h1><a href="index.html" class="home-title-link">📊 台美股即時行情與策略控制台</a></h1>
        <nav class="market-tabs">${linksHtml}</nav>
      </div>
    `;
  }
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

/* ================= 共用即時報價與歷史 K 線抓取（含 ETF 備援與 FinMind 降級） ================= */
function toCnyesSymbol(symbol, kindOverride = "") {
  const s = symbol.trim().toUpperCase();
  if (s === "^TWII") return "TWS:TSE01:INDEX";
  if (s === "^GSPC") return "USI:SPX:INDEX";
  if (s === "^NDX")  return "USI:NDX:INDEX";
  const bare = s.replace(/\.TWO?$/, "");
  if (/^\d{4,6}[A-Z]?$/.test(bare)) {
    const kind = kindOverride || "STOCK";
    return `TWS:${bare}:${kind}`;
  }
  return `USS:${s.replace("-", ".")}:STOCK`;
}

async function fetchCnyesBySymbol(cSym, nowSec, pastSec) {
  try {
    const [histResp, quoteResp] = await Promise.all([
      fetch(`https://ws.api.cnyes.com/ws/api/v1/charting/history?resolution=D&symbol=${encodeURIComponent(cSym)}&from=${nowSec}&to=${pastSec}`, { cache: "no-store" }),
      fetch(`https://ws.api.cnyes.com/ws/api/v1/quote/quotes/${encodeURIComponent(cSym)}`, { cache: "no-store" }).catch(() => null)
    ]);
    if (!histResp.ok) return null;
    const d = (await histResp.json())?.data;
    if (!d || !Array.isArray(d.c) || d.c.length < 20) return null;

    let opens = Array.isArray(d.o) ? d.o.map(Number) : [];
    let closes = d.c.map(Number), highs = d.h.map(Number), lows = d.l.map(Number);
    const times = Array.isArray(d.t) ? d.t.map(Number) : [];
    if (times.length >= 2 && times[0] > times[times.length - 1]) {
      opens.reverse(); closes.reverse(); highs.reverse(); lows.reverse();
    }

    const validO = [], validC = [], validH = [], validL = [];
    for (let i = 0; i < closes.length; i++) {
      if (!isNaN(closes[i]) && closes[i] > 0) {
        validO.push(!isNaN(opens[i]) && opens[i] > 0 ? opens[i] : closes[i]);
        validC.push(closes[i]); validH.push(highs[i]); validL.push(lows[i]);
      }
    }
    if (validC.length < 20) return null;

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
      validO.push(q["19"] != null && Number(q["19"]) > 0 ? Number(q["19"]) : prev);
      validC.push(curr);
      validH.push(q["12"] != null && Number(q["12"]) > 0 ? Math.max(curr, Number(q["12"])) : curr);
      validL.push(q["13"] != null && Number(q["13"]) > 0 ? Math.min(curr, Number(q["13"])) : curr);
    }
    return { curr, diff, pct, opens: validO, closes: validC, highs: validH, lows: validL, name: q["200009"] || "" };
  } catch (e) { return null; }
}

async function fetchFinMindFallback(bareCode) {
  try {
    const startDt = new Date(Date.now() - 420 * 24 * 3600 * 1000).toISOString().slice(0, 10);
    const resp = await fetch(`https://api.finmindtrade.com/api/v4/data?dataset=TaiwanStockPrice&data_id=${encodeURIComponent(bareCode)}&start_date=${startDt}`);
    if (!resp.ok) return null;
    const rows = (await resp.json())?.data || [];
    if (rows.length < 20) return null;
    const valid = rows.filter(r => Number(r.close) > 0);
    if (valid.length < 20) return null;
    const opens = valid.map(r => Number(r.open) || Number(r.close));
    const closes = valid.map(r => Number(r.close));
    const highs = valid.map(r => Number(r.max) || Number(r.close));
    const lows = valid.map(r => Number(r.min) || Number(r.close));
    const curr = Math.round(closes[closes.length - 1] * 100) / 100;
    const prev = closes[closes.length - 2] || curr;
    const diff = Math.round((curr - prev) * 100) / 100;
    const pct = prev ? Math.round((diff / prev) * 10000) / 100 : 0;
    return { curr, diff, pct, opens, closes, highs, lows, name: "" };
  } catch (e) { return null; }
}

async function fetchStockHistoryAndQuote(symbol) {
  const s = symbol.trim().toUpperCase();
  const nowSec = Math.floor(Date.now() / 1000) + 86400;
  const pastSec = nowSec - 420 * 86400;
  const bare = s.replace(/\.TWO?$/, "");
  const isTwStock = /^\d{4,6}[A-Z]?$/.test(bare);

  const primary = await fetchCnyesBySymbol(toCnyesSymbol(s, "STOCK"), nowSec, pastSec);
  if (primary) return primary;

  if (isTwStock && bare.startsWith("00")) {
    const etfRes = await fetchCnyesBySymbol(toCnyesSymbol(s, "ETF"), nowSec, pastSec);
    if (etfRes) return etfRes;
  }

  if (isTwStock) {
    return await fetchFinMindFallback(bare);
  }
  return null;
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

/* ================= 🔎 全上市＋上櫃＋美股智慧搜尋代號庫 ================= */
const BUILTIN_SEARCH_DIR = [
  { code: "2330", symbol: "2330.TW", name: "台積電", market: "TW" },
  { code: "2317", symbol: "2317.TW", name: "鴻海", market: "TW" },
  { code: "2308", symbol: "2308.TW", name: "台達電", market: "TW" },
  { code: "2382", symbol: "2382.TW", name: "廣達", market: "TW" },
  { code: "2454", symbol: "2454.TW", name: "聯發科", market: "TW" },
  { code: "2412", symbol: "2412.TW", name: "中華電", market: "TW" },
  { code: "2881", symbol: "2881.TW", name: "富邦金", market: "TW" },
  { code: "2882", symbol: "2882.TW", name: "國泰金", market: "TW" },
  { code: "2891", symbol: "2891.TW", name: "中信金", market: "TW" },
  { code: "2886", symbol: "2886.TW", name: "兆豐金", market: "TW" },
  { code: "2885", symbol: "2885.TW", name: "元大金", market: "TW" },
  { code: "2883", symbol: "2883.TW", name: "凱基金", market: "TW" },
  { code: "2845", symbol: "2845.TW", name: "遠東銀", market: "TW" },
  { code: "3037", symbol: "3037.TW", name: "欣興", market: "TW" },
  { code: "6282", symbol: "6282.TW", name: "康舒", market: "TW" },
  { code: "2313", symbol: "2313.TW", name: "華通", market: "TW" },
  { code: "3017", symbol: "3017.TW", name: "奇鋐", market: "TW" },
  { code: "2049", symbol: "2049.TW", name: "上銀", market: "TW" },
  { code: "2359", symbol: "2359.TW", name: "所羅門", market: "TW" },
  { code: "3363", symbol: "3363.TWO", name: "上詮", market: "TW" },
  { code: "3163", symbol: "3163.TWO", name: "波若威", market: "TW" },
  { code: "3491", symbol: "3491.TWO", name: "昇達科", market: "TW" },
  { code: "3661", symbol: "3661.TW", name: "世芯-KY", market: "TW" },
  { code: "2603", symbol: "2603.TW", name: "長榮", market: "TW" },
  { code: "1519", symbol: "1519.TW", name: "華城", market: "TW" },
  { code: "0050", symbol: "0050.TW", name: "元大台灣50", market: "TW" },
  { code: "00919", symbol: "00919.TW", name: "群益台灣精選高息", market: "TW" },
  { code: "00878", symbol: "00878.TW", name: "國泰永續高股息", market: "TW" },
  { code: "0056", symbol: "0056.TW", name: "元大高股息", market: "TW" },
  { code: "AAPL", symbol: "AAPL", name: "蘋果 Apple", market: "US" },
  { code: "MSFT", symbol: "MSFT", name: "微軟 Microsoft", market: "US" },
  { code: "NVDA", symbol: "NVDA", name: "輝達 NVIDIA", market: "US" },
  { code: "GOOGL", symbol: "GOOGL", name: "谷歌 Alphabet", market: "US" },
  { code: "AMZN", symbol: "AMZN", name: "亞馬遜 Amazon", market: "US" },
  { code: "META", symbol: "META", name: "Meta 臉書", market: "US" },
  { code: "TSLA", symbol: "TSLA", name: "特斯拉 Tesla", market: "US" },
  { code: "AVGO", symbol: "AVGO", name: "博通 Broadcom", market: "US" },
  { code: "AMD", symbol: "AMD", name: "超微 AMD", market: "US" },
  { code: "TSM", symbol: "TSM", name: "台積電 ADR", market: "US" },
  { code: "MU", symbol: "MU", name: "美光 Micron", market: "US" },
  { code: "PLTR", symbol: "PLTR", name: "帕蘭泰爾 Palantir", market: "US" },
  { code: "SPY", symbol: "SPY", name: "標普500 ETF", market: "US" },
  { code: "QQQ", symbol: "QQQ", name: "納斯達克100 ETF", market: "US" },
  { code: "SOXX", symbol: "SOXX", name: "費城半導體 ETF", market: "US" }
];

async function getSmartSearchDirectory() {
  const map = new Map();
  BUILTIN_SEARCH_DIR.forEach(it => map.set(it.symbol, it));
  getFavorites().forEach(f => {
    if (!map.has(f.symbol)) {
      const isTw = f.symbol.endsWith(".TW") || f.symbol.endsWith(".TWO");
      map.set(f.symbol, { code: f.symbol.replace(/\.TWO?$/, ""), symbol: f.symbol, name: f.name, market: isTw ? "TW" : "US" });
    }
  });

  try {
    const cached = JSON.parse(localStorage.getItem("tw_all_market_dir_v2") || "null");
    if (cached && Array.isArray(cached.items) && cached.items.length >= 1500 && (Date.now() - cached.ts < 7 * 24 * 3600 * 1000)) {
      cached.items.forEach(it => { if (!map.has(it.symbol)) map.set(it.symbol, it); });
      return Array.from(map.values());
    }
    const resp = await fetch("https://api.finmindtrade.com/api/v4/data?dataset=TaiwanStockInfo");
    if (resp.ok) {
      const rows = (await resp.json())?.data || [];
      const seen = new Set(), items = [];
      rows.forEach(r => {
        if ((r.type === "twse" || r.type === "tpex") && /^\d{4,6}[A-Z]?$/.test(r.stock_id) && !seen.has(r.stock_id)) {
          seen.add(r.stock_id);
          const suffix = r.type === "tpex" ? ".TWO" : ".TW";
          const obj = { code: r.stock_id, symbol: `${r.stock_id}${suffix}`, name: r.stock_name.trim(), market: "TW" };
          items.push(obj);
          if (!map.has(obj.symbol)) map.set(obj.symbol, obj);
        }
      });
      if (items.length >= 1500) {
        localStorage.setItem("tw_all_market_dir_v2", JSON.stringify({ ts: Date.now(), items }));
      }
    }
  } catch (e) {}
  return Array.from(map.values());
}
