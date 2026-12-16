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
