"use strict";

const $ = id => document.getElementById(id);
const english = {
  "炒股模拟器": "Stock Trading Simulator", "股票与 ETF": "Stocks & ETFs",
  "市场": "Market", "A 股": "A-Shares", "港股": "Hong Kong", "美股": "U.S.",
  "沪深北": "Mainland China exchanges", "香港交易所": "Hong Kong Exchange", "美国市场": "U.S. market",
  "市场与钱包": "Market and wallet", "账户总资产": "Account equity", "可用资金": "Buying power",
  "现金余额": "Cash balance", "委托冻结": "Reserved cash", "持仓市值": "Position value", "累计盈亏": "Total P&L",
  "连接中": "Connecting", "休市": "Market closed", "待开盘": "Before open", "已收盘": "Session ended",
  "午间休市": "Midday break", "收盘集合竞价": "Closing auction", "交易中": "Market open",
  "交易日历待更新": "Calendar update required", "北京时间": "Beijing time",
  "香港时间": "Hong Kong time", "纽约时间": "New York time",
  "钱包与流水": "Wallet", "刷新行情": "Refresh", "刷新中…": "Refreshing…",
  "当前市场的行情、图表和钱包已刷新": "Quotes, chart and wallet refreshed.",
  "部分数据暂未更新，请查看行情来源和账户状态": "Some data could not be refreshed. Check the quote source and account status.",
  "证券自选": "Watchlist", "自选行情": "Watchlist", "搜索名称 / 代码": "Search name / ticker",
  "搜索证券名称或代码": "Search for a security by name or ticker", "名称 / 代码": "Name / Ticker",
  "最新价": "Last price", "涨跌幅": "Change %", "搜索证券并点击星标，即可添加自选。": "Search for a security and click the star to add it.",
  "添加到自选": "Add to watchlist", "移除自选": "Remove from watchlist", "已添加到自选": "Added to watchlist.",
  "已移除自选": "Removed from watchlist.", "正在搜索…": "Searching…", "未找到该市场的证券。": "No securities found in this market.",
  "报价来源": "Quote source", "腾讯证券": "Tencent Finance", "东方财富": "East Money", "新浪财经": "Sina Finance",
  "最优买卖": "Best bid and ask", "盘口估算": "Book-based estimate", "待更新": "Awaiting update",
  "部分报价暂不可用": "Some quotes are unavailable", "报价源暂不可用": "Quote source unavailable",
  "近期报价": "Recent quote", "报价有延迟": "Delayed quote", "最近报价": "Last available quote", "等待行情": "Waiting for quotes",
  "行情暂不可用": "Quotes unavailable", "今开": "Open", "最高": "High", "最低": "Low", "昨收": "Prev. close", "成交额": "Turnover",
  "图表周期": "Chart period", "历史行情价格与成交量图": "Historical price and volume chart",
  "分时": "Intraday", "5 分钟": "5 min", "日 K": "Daily", "周 K": "Weekly", "未复权": "Unadjusted",
  "正在加载行情图表…": "Loading chart…", "数据源暂无这个周期的行情": "No chart data for this period.",
  "暂用上次图表": "Showing previous chart", "量": "Vol.", "开": "O", "高": "H", "低": "L", "收": "C",
  "成交量": "Volume", "手": "lots", "股": "shares", "份": "units", "源单位": "feed units",
  "交易记录": "Account activity", "当前持仓": "Positions", "全部委托": "Orders",
  "成交记录": "Fills", "钱包流水": "Wallet history", "本地模拟账户": "Local paper account", "模拟账户": "Paper account",
  "部分持仓暂按成本计价": "Some positions are valued at cost for now", "正在读取账户…": "Loading account…",
  "证券": "Security", "持有 / 可卖": "Held / Sellable", "平均成本": "Avg. cost", "市值": "Value", "浮动盈亏": "Unrealized P&L",
  "暂无持仓。买入成交后，这里会显示数量、成本和浮动盈亏。": "Positions will appear here after a buy order fills.",
  "方向": "Side", "委托价": "Order price", "委托 / 已成": "Ordered / Filled", "状态": "Status",
  "交易日": "Trading day", "操作": "Action", "保护": "Protection", "撤单": "Cancel",
  "已委托": "Submitted", "部分成交": "Partially filled", "已成交": "Filled", "已撤单": "Cancelled", "已到期": "Expired",
  "超当日涨跌停范围": "Outside daily price limits", "暂无委托。": "No orders yet.", "剩余委托已撤销": "Remaining order cancelled.",
  "时间": "Time", "成交价": "Trade price", "数量": "Quantity", "费用": "Fees", "成交依据": "Fill source",
  "暂无模拟成交。": "No simulated fills yet.", "初始资金": "Starting balance", "待交收": "Unsettled",
  "已实现盈亏": "Realized P&L", "买入扣款": "Buy debit", "卖出回款": "Sale proceeds",
  "项目": "Item", "资金变动": "Cash change", "交收日期": "Settlement date",
  "成交信息": "Market activity", "盘口": "Order book", "成交明细": "Time & sales", "档位": "Level", "价格": "Price",
  "卖": "Ask", "买": "Bid", "当前数据源暂无成交明细。": "The source has no recent trades.",
  "报价源暂无有效买卖盘。可切换至成交明细查看最近市场成交。": "No bid or ask is available. Open Time & sales for recent trades.",
  "委托下单": "Order ticket", "交易方向": "Order side", "买入": "Buy", "卖出": "Sell",
  "暂无可卖数量": "No shares available to sell",
  "委托类型": "Order type", "当日限价": "Day limit", "保护市价": "Protected market",
  "委托价格": "Limit price", "输入限价": "Enter a limit price", "委托数量": "Order quantity", "输入数量": "Enter quantity",
  "预估委托金额": "Estimated order value", "一手": "Lot size", "单笔最少": "Min. quantity", "可卖": "Sellable", "可用": "Available",
  "按市场成交明细或盘口估算成交，费用另计。": "Fills are estimated from trades or quotes. Fees are separate.",
  "交易参数待核实，当前可查看行情。": "Quotes are available while trading parameters are verified.",
  "根据近期报价设置保护价，未成交部分自动撤销。": "A recent quote sets the protection price. Any unfilled quantity is cancelled.",
  "限价单可预挂，连续交易时段开始后撮合。": "You can queue limit orders for the next continuous session.",
  "当日买入的持仓于下一交易日可卖。": "Shares bought today become sellable on the next trading day.",
  "现金账户，卖出款交收后可继续买入。": "This cash account makes sale proceeds available after settlement.",
  "确认模拟委托": "Confirm paper order", "返回修改": "Edit order", "提交委托": "Submit order",
  "委托信息": "Order details", "委托": "Order", "限价": "Limit", "请检查委托价格和数量。": "Check the price and quantity.",
  "模拟委托已提交": "Paper order submitted.", "行情时间以市场当地时区显示": "Quote times use the market’s local time.",
  "读取失败": "Could not load data.", "操作失败": "The request failed.",
  "正在连接本地交易台，请稍后重试。": "Connecting to the local simulator. Try again shortly.",
  "本地地址无效。": "Invalid local address.", "请选择 A 股、港股或美股。": "Select A-Shares, Hong Kong or U.S.",
  "数据暂不可用，请稍后刷新。": "Data is temporarily unavailable. Try refreshing.",
  "不支持的图表周期。": "This chart period is unsupported.",
  "报价源暂无这只证券的有效报价。": "The provider currently has no valid quote for this security.",
  "此路径不可用。": "This endpoint is unavailable.", "连接已失效，请刷新交易台。": "The connection expired. Refresh the simulator.",
  "委托请求大小无效。": "Invalid order request size.", "请求格式不正确。": "Invalid request format.",
  "当前无法处理委托，请检查委托列表后重试。": "Could not process the order. Check your order history before trying again.",
  "该区域最多可保存 80 个自选证券。": "Each market can hold up to 80 watchlist items.",
  "该证券的交易规则暂未核实，当前可查看行情。": "Quotes are available while the security’s trading rules are verified.",
  "委托方向或类型无效。": "Invalid order side or type.", "委托请求编号无效。": "Invalid order ID.",
  "保护市价委托需要连续交易时段和近期报价。": "Protected market orders require an open continuous session and a recent quote.",
  "请输入有效的委托价格。": "Enter a valid order price.", "暂无下一交易日信息。": "The next trading day is unavailable.",
  "限价超出了今日行情给出的涨跌停范围。": "The limit price is outside today’s reported price bands.",
  "请选择港币交易柜台。": "Select the HKD trading counter.", "委托请求编号已占用。": "The order ID is already in use.",
  "当前可用资金不足以覆盖委托金额与预估费用。": "Available cash does not cover the order value and estimated fees.",
  "委托已成交、撤销或到期。": "The order is already filled, cancelled or expired.",
  "请输入该市场的证券代码。": "Enter a valid ticker for this market.", "无有效行情时间": "No valid quote timestamp",
  "暂无成交明细": "No recent trades", "行情源暂无这个周期的数据": "No price data for this period."
};
const variableErrors = [
  [/^数量应为 1 至 ([\d,]+) 之间的整数。$/, "Quantity must be a whole number from 1 to $1."],
  [/^该报价的价格档位为 ([0-9.]+)。$/, "Enter a price in increments of $1."],
  [/^当前可卖 ([\d,]+)，请检查持仓、冻结及回转交易限制。$/, "Sellable quantity is $1. Check your holdings, reservations and trading restrictions."],
  [/^本证券单笔最少 ([\d,]+)。$/, "The minimum order quantity is $1."],
  [/^委托数量须为 ([\d,]+) 的整手倍数。$/, "Order quantity must be a multiple of $1."]
];
let language = localStorage.getItem("trade.language") === "en-US" ? "en-US" : "zh-CN";
const t = text => language === "en-US" && Object.hasOwn(english, text) ? english[text] : text;
const staticLabels = [...document.querySelectorAll("[data-i18n], [data-i18n-label], [data-i18n-placeholder]")].map(node => ({
  node, text: node.hasAttribute("data-i18n") ? node.textContent : null,
  label: node.hasAttribute("data-i18n-label") ? node.getAttribute("aria-label") : null,
  placeholder: node.hasAttribute("data-i18n-placeholder") ? node.getAttribute("placeholder") : null
}));

function localError(message, fallback = "操作失败") {
  if (!message) return t(fallback);
  if (language !== "en-US" || Object.hasOwn(english, message)) return t(message);
  for (const [rule, translation] of variableErrors) {
    if (rule.test(message)) return message.replace(rule, translation);
  }
  return t(fallback);
}

const sourceLabel = value => value?.split(" · ").map(t).join(" · ") || "";
const empty = message => '<p class="empty">' + escape(t(message)) + "</p>";
const markets = {
  CN: {name: "A 股", currency: "CNY", zone: "Asia/Shanghai", seed: "600519", region: "沪深北"},
  HK: {name: "港股", currency: "HKD", zone: "Asia/Hong_Kong", seed: "00700", region: "香港交易所"},
  US: {name: "美股", currency: "USD", zone: "America/New_York", seed: "AAPL", region: "美国市场"}
};
const states = {PENDING: "已委托", PARTIAL: "部分成交", FILLED: "已成交", CANCELLED: "已撤单",
  EXPIRED: "已到期", REJECTED: "超当日涨跌停范围"};
const amountFormat = new Intl.NumberFormat("zh-CN", {minimumFractionDigits: 2, maximumFractionDigits: 2});
const countFormat = new Intl.NumberFormat("zh-CN", {maximumFractionDigits: 0});
const dailyFormatter = new Intl.NumberFormat("zh-CN", {minimumFractionDigits: 2, maximumFractionDigits: 3});
const compactEnglish = new Intl.NumberFormat("en-US", {notation: "compact", maximumFractionDigits: 2});
const model = {
  market: Object.hasOwn(markets, localStorage.getItem("trade.market")) ? localStorage.getItem("trade.market") : "CN",
  code: "", tab: "positions", depth: "book", side: "BUY", period: "day",
  book: null, account: null, chart: null, watch: [], status: null, token: null,
  queryResults: [], order: null, hover: null, version: 0, chartVersion: 0,
  watchError: "", quoteError: "", chartError: "", accountError: "", connectionError: ""
};
let searchTimer, toastTimer;
let manualUpdating = false;

function escape(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[c]);
}
function n(value) { return value == null ? "—" : countFormat.format(value); }
function cash(value) { return value == null ? "—" : amountFormat.format(value / 100); }
function price(value) {
  if (value == null) return "—";
  return Math.abs(Number(value)) < 1
    ? Number(value).toFixed(4).replace(/(\.\d{2}\d?)0+$/, "$1")
    : dailyFormatter.format(value);
}
function pp(value) { return value == null ? "—" : (value > 0 ? "+" : "") + Number(value).toFixed(2) + "%"; }
function movement(value) { return value > 0 ? "positive" : value < 0 ? "negative" : ""; }
function sign(value) { return (value > 0 ? "+" : "") + cash(value); }
function compact(value) {
  if (value == null) return "—";
  if (language === "en-US") return compactEnglish.format(value);
  if (value >= 100000000) return (value / 100000000).toFixed(2) + " 亿";
  if (value >= 10000) return (value / 10000).toFixed(2) + " 万";
  return n(value);
}
function dateTime(stamp, date = true) {
  if (stamp == null) return "—";
  return new Intl.DateTimeFormat(language, {
    timeZone: markets[model.market].zone, ...(date ? {month: "2-digit", day: "2-digit"} : {}),
    hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23"
  }).format(new Date(stamp * 1000));
}
function setText(id, value) { $(id).textContent = t(value); }
function setMovement(id, value) {
  $(id).classList.toggle("positive", value > 0);
  $(id).classList.toggle("negative", value < 0);
}
function toggle(group, key, value) {
  for (const button of document.querySelectorAll(group)) {
    const active = button.dataset[key] === value;
    button.classList.toggle("on", active);
    button.setAttribute("aria-pressed", active);
  }
}
function notify(message, bad = false) {
  clearTimeout(toastTimer);
  const box = $("toast");
  setText("toast", message);
  box.classList.toggle("error", bad);
  box.hidden = false;
  toastTimer = setTimeout(() => { box.hidden = true; }, bad ? 7200 : 4600);
}

async function read(path, params = {}) {
  const query = new URLSearchParams(params);
  const response = await fetch(path + (query.size ? "?" + query.toString() : ""));
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "读取失败");
  return data;
}
async function write(path, data) {
  if (!model.token) throw new Error("正在连接本地交易台，请稍后重试。");
  const response = await fetch(path, {method: "POST", headers: {
    "Content-Type": "application/json", "X-App-Token": model.token
  }, body: JSON.stringify(data)});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "操作失败");
  return result;
}

function renderMarket() {
  const market = markets[model.market];
  document.body.dataset.market = model.market;
  toggle("button[data-market]", "market", model.market);
  setText("market-title", market.name);
  setText("currency", market.currency);
  setText("price-currency", market.currency);
  const status = model.status;
  setText("market-state", status?.status || "连接中");
  $("market-state").classList.toggle("open", Boolean(status?.open));
  setText("market-clock", status ? t(status.zone) + "  " + dateTime(Date.now() / 1000) : market.region);
}

function renderWallet() {
  const w = model.account?.wallet;
  setText("equity", cash(w?.equity));
  setText("available", cash(w?.available));
  setText("cash", cash(w?.cash));
  setText("frozen", cash(w?.frozen));
  setText("market-value", cash(w?.marketValue));
  setText("pnl", sign(w?.pnl));
  setMovement("pnl", w?.pnl);
  const needsMark = model.account?.positions.some(p => !p.price);
  setText("account-note", model.accountError ? localError(model.accountError, "读取失败") :
    needsMark ? "部分持仓暂按成本计价" : markets[model.market].currency + " · " + t("模拟账户"));
}

function renderWatch() {
  const rows = model.watch.map(q =>
    '<button class="watch-row' + (q.code === model.code ? " on" : "") + '" data-select="' + escape(q.code) + '">' +
    "<span><strong>" + escape(q.name) + "</strong><small>" + escape(q.code) + "</small></span>" +
    '<span><strong class="' + movement(q.pct) + '">' + price(q.price) + '</strong><small class="' +
    movement(q.pct) + '">' + pp(q.pct) + "</small></span></button>");
  const markup = rows.join("") || empty("搜索证券并点击星标，即可添加自选。");
  if ($("watch").innerHTML !== markup) $("watch").innerHTML = markup;
  setText("watch-count", model.watch.length ? String(model.watch.length) : "");
  setText("watch-footer", model.watchError ? localError(model.watchError, "报价源暂不可用") :
    t("报价来源") + " · " + t("腾讯证券"));
  const starred = model.watch.some(q => q.code === model.code);
  setText("star", starred ? "★" : "☆");
  $("star").title = t(starred ? "移除自选" : "添加到自选");
  $("star").setAttribute("aria-label", $("star").title);
}

function renderQuote() {
  const quote = model.book?.quote;
  const item = model.book?.item;
  setText("security-name", quote?.name || model.watch.find(q => q.code === model.code)?.name || "—");
  setText("security-code", item ? item.venue + " · " + model.code : model.code);
  setText("last", price(quote?.price));
  setText("quote-change", quote ? (quote.change > 0 ? "+" : "") + price(quote.change) + "  " + pp(quote.pct) : "—");
  for (const key of ["last", "quote-change"]) setMovement(key, quote?.pct);
  for (const key of ["open", "high", "low", "prev"]) setText(key, price(quote?.[key]));
  setText("amount", compact(quote?.amount));
  if (model.quoteError) {
    setText("quote-source", quote ? t("行情暂不可用") + " · " + t("最近报价") + " " +
      dateTime(quote.at) : localError(model.quoteError, "读取失败"));
  } else if (quote) {
    const status = model.status?.open
      ? (model.book.now - quote.at <= 40 ? "近期报价" : "报价有延迟")
      : "最近报价";
    $("quote-source").innerHTML = "<b>" + escape(sourceLabel(quote.feed)) + " · " + escape(t(status)) + "</b>" +
      escape(dateTime(quote.at));
  } else {
    setText("quote-source", "等待行情");
  }
  renderDepth();
  renderTicket();
}

function table(head, rows) {
  return "<table><thead><tr>" + head.map(value => "<th>" + escape(t(value)) + "</th>").join("") +
    "</tr></thead><tbody>" + rows.map(row => "<tr>" + row.map(td => "<td>" + td + "</td>").join("") +
    "</tr>").join("") + "</tbody></table>";
}
function colored(text, value) { return '<span class="' + movement(value) + '">' + text + "</span>"; }
function codeLink(item) {
  return '<button class="text-button" data-select="' + escape(item.code) + '">' +
    escape(item.name || item.code) + "</button>";
}
function direction(side) { return colored(t(side === "BUY" ? "买入" : "卖出"), side === "BUY" ? 1 : -1); }

function renderDepth() {
  toggle("[data-depth]", "depth", model.depth);
  const data = model.book;
  const quote = data?.quote;
  let markup;
  if (model.depth === "tape") {
    const ticks = data?.ticks || [];
    setText("depth-source", ticks.length ? sourceLabel(ticks.at(-1).feed.split(" · ")[0]) : "");
    markup = ticks.length ? table(["时间", "成交价", "数量"], [...ticks].reverse().map(tick => [
      escape(dateTime(tick.at, false)), price(tick.price), n(tick.qty)
    ])) : empty("当前数据源暂无成交明细。");
  } else {
    const asks = quote?.ask || [], bids = quote?.bid || [];
    setText("depth-source", asks.length || bids.length ? sourceLabel(quote.bookFeed) : "");
    const rows = [
      ...asks.map((q, i) => [t("卖") + " " + (i + 1), price(q.price), n(q.qty)]).reverse(),
      ...bids.map((q, i) => [t("买") + " " + (i + 1), price(q.price), n(q.qty)])
    ];
    markup = rows.length ? table(["档位", "价格", t("数量") + " / " + t(quote.bookUnit)], rows)
      : empty("报价源暂无有效买卖盘。可切换至成交明细查看最近市场成交。");
  }
  $("depth-body").innerHTML = markup;
}

function renderActivity() {
  toggle("[data-tab]", "tab", model.tab);
  const data = model.account;
  const body = $("activity-body");
  if (!data) {
    body.innerHTML = empty("正在读取账户…");
    return;
  }
  const rows = data[model.tab];
  let markup = "";
  if (model.tab === "positions") {
    markup = rows.length ? table(["证券", "持有 / 可卖", "平均成本", "最新价", "市值", "浮动盈亏", "操作"], rows.map(p => [
      codeLink(p), n(p.qty) + " / " + n(p.sellable), price(p.cost / p.qty / 100), price(p.price), cash(p.value),
      colored(sign(p.pnl), p.pnl),
      '<button type="button" class="position-sell" data-position-sell="' + escape(p.code) +
      '" aria-label="' + escape(t("卖出") + " " + p.code) + '"' +
      (p.sellable > 0 ? "" : ' disabled="" title="' + escape(t("暂无可卖数量")) + '"') + ">" +
      escape(t("卖出")) + "</button>"
    ])) : empty("暂无持仓。买入成交后，这里会显示数量、成本和浮动盈亏。");
  } else if (model.tab === "orders") {
    markup = rows.length ? table(["证券", "方向", "委托价", "委托 / 已成", "状态", "交易日", "操作"], rows.map(o => [
      codeLink(o), direction(o.side), (o.type === "MARKET" ? t("保护") + " " : "") + price(o.limit_price),
      n(o.qty) + " / " + n(o.filled), escape(t(states[o.status] || o.status)), escape(o.session),
      ["PENDING", "PARTIAL"].includes(o.status) ? '<button class="text-button" data-cancel="' +
      escape(o.id) + '">' + escape(t("撤单")) + "</button>" : "—"
    ])) : empty("暂无委托。");
  } else if (model.tab === "fills") {
    markup = rows.length ? table(["证券", "方向", "时间", "成交价", "数量", "费用", "成交依据"], rows.map(f => [
      codeLink(f), direction(f.side), dateTime(f.at), price(f.price), n(f.qty), cash(f.fee), escape(sourceLabel(f.source))
    ])) : empty("暂无模拟成交。");
  } else {
    const w = data.wallet;
    const options = {OPEN: "初始资金", BUY: "买入扣款", SELL: "卖出回款"};
    const currency = markets[model.market].currency;
    markup = '<div class="wallet-detail"><span>' + t("初始资金") + " <strong>" + cash(w.initial) + " " + currency +
      "</strong></span><span>" + t("待交收") + " <strong>" + cash(w.unsettled) +
      "</strong></span><span>" + t("已实现盈亏") + ' <strong class="' + movement(w.realized) + '">' +
      sign(w.realized) + "</strong></span></div>" +
      table(["项目", "证券", "时间", "资金变动", "现金余额", "交收日期"], rows.map(l => [
        escape(t(options[l.event] || l.event)), escape(l.code || "—"), dateTime(l.at), colored(sign(l.delta), l.delta), cash(l.balance),
        escape(l.settle_on || "—")
      ]));
  }
  if (body.innerHTML !== markup) body.innerHTML = markup;
}

function renderTicket() {
  const item = model.book?.item;
  const w = model.account?.wallet;
  const pos = model.account?.positions.find(p => p.code === model.code);
  const isMarket = $("order-type").value === "MARKET";
  const selling = model.side === "SELL";
  $("price-row").hidden = isMarket;
  $("order-price").required = !isMarket;
  setText("order-code", model.code);
  setText("quantity-unit", item?.kind === "ETF" ? "份" : "股");
  setText("lot-info", !item ? "—" : item.lot > 1 ? t("一手") + " " + n(item.lot) :
    t("单笔最少") + " " + n(item.min));
  setText("ticket-funds", selling ? t("可卖") + " " + n(pos?.sellable ?? 0) : t("可用") + " " + cash(w?.available));
  const chosen = isMarket ? model.book?.quote?.price : Number($("order-price").value);
  const total = chosen * Number($("order-qty").value);
  setText("estimated", total && Number.isFinite(total) ? cash(total * 100) : "—");
  let note = "按市场成交明细或盘口估算成交，费用另计。";
  if (item && !item.tradable) note = "交易参数待核实，当前可查看行情。";
  else if (isMarket) note = "根据近期报价设置保护价，未成交部分自动撤销。";
  else if (model.status && !model.status.open) note = "限价单可预挂，连续交易时段开始后撮合。";
  else if (item && !item.sameDay) note = "当日买入的持仓于下一交易日可卖。";
  if (model.market === "US" && !selling && !isMarket) note = "现金账户，卖出款交收后可继续买入。";
  setText("trade-note", note);
  $("submit-order").disabled = !item?.tradable || !w || (isMarket && !model.status?.open);
  $("submit-order").classList.toggle("sell", selling);
  setText("submit-order", selling ? "卖出" : "买入");
}

function setOrderSide(side) {
  model.side = side;
  toggle("[data-side]", "side", side);
  const quote = model.book?.quote;
  if (quote) $("order-price").value = price((side === "BUY" ? quote.ask[0]?.price : quote.bid[0]?.price) ||
    quote.price).replace(/,/g, "");
  renderTicket();
}

function chartData() {
  const data = model.chart;
  if (!data) return [];
  return data.rows.slice(-({day: 96, week: 88, "5m": 96, intraday: 400}[model.period]));
}

function renderChart() {
  const canvas = $("chart");
  const ctx = canvas.getContext("2d");
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  const pixel = window.devicePixelRatio || 1;
  canvas.width = w * pixel;
  canvas.height = h * pixel;
  ctx.scale(pixel, pixel);
  const points = chartData();
  const chart = model.chart;
  const qualification = model.chartError ? "暂用上次图表" : chart?.unadjusted ? "未复权" : "";
  setText("bar-source", chart ? sourceLabel(chart.source) + (qualification ? " · " + t(qualification) : "") : "未复权");
  $("chart-empty").hidden = Boolean(points.length);
  if (!points.length) {
    setText("chart-empty", model.chartError ? localError(model.chartError, "读取失败") :
      chart ? "数据源暂无这个周期的行情" : "正在加载行情图表…");
    setText("bar-inspect", "—");
    return;
  }
  const bounds = {l: 7, r: w - 59, t: 10, b: h * .72, vt: h * .76, vb: h - 23};
  const full = bounds.r - bounds.l;
  const step = full / points.length;
  const x = i => bounds.l + step * (i + .5);
  const maximum = Math.max(...points.map(row => row[2]));
  const minimum = Math.min(...points.map(row => row[3]));
  const pad = Math.max((maximum - minimum) * .07, maximum * .0005);
  const top = maximum + pad, bottom = minimum - pad;
  const y = v => bounds.b - ((v - bottom) / (top - bottom)) * (bounds.b - bounds.t);
  const volMax = Math.max(1, ...points.map(row => row[5]));
  const up = model.market === "US" ? "#56d5ae" : "#ff7a85";
  const down = model.market === "US" ? "#ff7a85" : "#56d5ae";
  const intra = model.period === "intraday";
  ctx.font = '10px "Segoe UI", sans-serif';
  ctx.textBaseline = "middle";
  ctx.strokeStyle = "#253449";
  ctx.fillStyle = "#9aadc7";
  for (let i = 0; i <= 4; i++) {
    const v = bottom + (top - bottom) * i / 4;
    const pos = Math.round(y(v)) + .5;
    ctx.beginPath(); ctx.moveTo(bounds.l, pos); ctx.lineTo(bounds.r, pos); ctx.stroke();
    ctx.fillText(price(v), bounds.r + 5, pos);
  }
  const labels = w < 450 ? 4 : 6;
  for (let i = 0; i < labels; i++) {
    const index = Math.round((points.length - 1) * i / (labels - 1));
    const pos = Math.round(x(index)) + .5;
    ctx.beginPath(); ctx.moveTo(pos, bounds.t); ctx.lineTo(pos, bounds.vb); ctx.stroke();
    const raw = points[index][0];
    const label = raw.length > 10 ? raw.slice(11) : raw.slice(5);
    ctx.fillText(label, Math.min(bounds.r - 18, Math.max(bounds.l, pos - 13)), h - 9);
  }
  ctx.fillText(t("量"), bounds.r + 6, bounds.vt + 8);
  if (intra) {
    const area = ctx.createLinearGradient(0, bounds.t, 0, bounds.b);
    area.addColorStop(0, "#558af05a");
    area.addColorStop(1, "#558af008");
    ctx.beginPath();
    points.forEach((row, i) => i ? ctx.lineTo(x(i), y(row[4])) : ctx.moveTo(x(i), y(row[4])));
    ctx.lineTo(x(points.length - 1), bounds.b);
    ctx.lineTo(x(0), bounds.b);
    ctx.fillStyle = area; ctx.fill();
    ctx.beginPath();
    points.forEach((row, i) => i ? ctx.lineTo(x(i), y(row[4])) : ctx.moveTo(x(i), y(row[4])));
    ctx.strokeStyle = "#83aaff"; ctx.lineWidth = 1.4; ctx.stroke(); ctx.lineWidth = 1;
  }
  const barWidth = Math.max(1, Math.min(11, step * .68));
  points.forEach((row, i) => {
    const [, op, hi, lo, cl, vol] = row;
    const pos = x(i);
    const color = cl >= op ? up : down;
    if (!intra) {
      ctx.strokeStyle = color;
      ctx.beginPath(); ctx.moveTo(pos, y(hi)); ctx.lineTo(pos, y(lo)); ctx.stroke();
      ctx.fillStyle = color;
      ctx.fillRect(pos - barWidth / 2, Math.min(y(op), y(cl)), barWidth, Math.max(1, Math.abs(y(op) - y(cl))));
    }
    const height = vol / volMax * (bounds.vb - bounds.vt);
    ctx.fillStyle = color + "a0";
    ctx.fillRect(pos - barWidth / 2, bounds.vb - height, barWidth, height);
  });
  let chosen = points.length - 1;
  if (model.hover != null) {
    chosen = Math.min(points.length - 1, Math.max(0, Math.floor((model.hover - bounds.l) / step)));
    ctx.strokeStyle = "#a3b8d9";
    ctx.setLineDash([3, 3]);
    ctx.beginPath(); ctx.moveTo(x(chosen), bounds.t); ctx.lineTo(x(chosen), bounds.vb); ctx.stroke();
    ctx.setLineDash([]);
  }
  const [stamp, op, hi, lo, cl, vol] = points[chosen];
  setText("bar-inspect", [stamp, t("开") + " " + price(op), t("高") + " " + price(hi),
    t("低") + " " + price(lo), t("收") + " " + price(cl),
    t("成交量") + " " + n(vol) + " " + t(chart.volumeUnit)].join("　"));
}

let accountVersion = 0, watchVersion = 0, detailVersion = 0;
async function refreshAccount() {
  const market = model.market, version = ++accountVersion;
  try {
    const data = await read("/api/account", {market});
    if (market !== model.market || version !== accountVersion) return false;
    model.account = data;
    model.accountError = "";
    renderWallet();
    renderActivity();
    renderTicket();
    return true;
  } catch (error) {
    if (market === model.market && version === accountVersion) {
      model.accountError = error.message;
      renderWallet();
    }
    return false;
  }
}
async function refreshWatch(force = false) {
  const market = model.market, version = model.version, request = ++watchVersion;
  try {
    const data = await read("/api/watch", {market, refresh: force ? "1" : "0"});
    if (model.version !== version || request !== watchVersion) return false;
    const previous = new Map(model.watch.map(item => [item.code, item]));
    model.watch = data.watch.map(item => ({...previous.get(item.code), ...item}));
    model.status = data.status;
    model.watchError = data.errorMessage || "";
    renderMarket();
    renderWatch();
    return !data.errorMessage;
  } catch (error) {
    if (model.version === version && request === watchVersion) {
      model.watchError = error.message;
      renderWatch();
    }
    return false;
  }
}
async function refreshDetail(force = false) {
  const market = model.market, code = model.code, version = model.version, request = ++detailVersion;
  try {
    const data = await read("/api/detail", {market, code, refresh: force ? "1" : "0"});
    if (model.version !== version || request !== detailVersion) return false;
    model.book = data;
    model.quoteError = "";
    renderQuote();
    if (!$("order-price").value && document.activeElement !== $("order-price")) {
      const preferred = model.side === "BUY" ? data.quote.ask[0]?.price : data.quote.bid[0]?.price;
      $("order-price").value = price(preferred || data.quote.price).replace(/,/g, "");
      renderTicket();
    }
    return true;
  } catch (error) {
    if (model.version === version && request === detailVersion) {
      model.quoteError = error.message;
      renderQuote();
    }
    return false;
  }
}
async function refreshChart(force = false) {
  const {market, code, period} = model, version = ++model.chartVersion;
  try {
    const data = await read("/api/bars", {market, code, period, refresh: force ? "1" : "0"});
    if (version !== model.chartVersion) return false;
    model.chart = data;
    model.chartError = "";
    renderChart();
    return Boolean(data.rows.length);
  } catch (error) {
    if (version === model.chartVersion) {
      model.chartError = error.message;
      renderChart();
    }
    return false;
  }
}

function choose(code, market = model.market) {
  const switched = market !== model.market || !model.code;
  model.market = market;
  model.code = code || localStorage.getItem("trade.code." + market) || markets[market].seed;
  localStorage.setItem("trade.market", market);
  localStorage.setItem("trade.code." + market, model.code);
  model.version++;
  model.chartVersion++;
  model.chart = null;
  model.book = null;
  model.quoteError = "";
  model.chartError = "";
  model.hover = null;
  if (switched) {
    model.watch = [];
    model.account = null;
    model.status = null;
    model.watchError = "";
    model.accountError = "";
    model.side = "BUY";
    toggle("[data-side]", "side", "BUY");
    renderWallet();
    renderActivity();
    refreshAccount();
  }
  $("search").value = "";
  $("search-results").hidden = true;
  $("order-price").value = "";
  $("order-qty").value = "";
  renderMarket();
  renderWatch();
  renderQuote();
  renderChart();
  refreshWatch();
  refreshDetail();
  refreshChart();
}

document.addEventListener("click", async event => {
  const button = event.target.closest("button");
  if (!event.target.closest(".search-wrap")) $("search-results").hidden = true;
  if (!button) return;
  const {market, select, period, tab, depth, side, cancel, positionSell} = button.dataset;
  if (market && market !== model.market) choose(null, market);
  if (select) choose(select);
  if (period && period !== model.period) {
    model.period = period;
    model.chart = null;
    model.chartError = "";
    model.hover = null;
    toggle("[data-period]", "period", period);
    renderChart();
    refreshChart();
  }
  if (tab) {
    model.tab = tab;
    renderActivity();
  }
  if (depth) {
    model.depth = depth;
    renderDepth();
  }
  if (side) setOrderSide(side);
  if (positionSell && model.account?.positions.some(p => p.code === positionSell && p.sellable > 0)) {
    const type = $("order-type");
    const qty = $("order-qty");
    if (model.code !== positionSell || model.side !== "SELL" || type.value !== "LIMIT") {
      if (model.code !== positionSell) choose(positionSell);
      type.value = "LIMIT";
      qty.value = "";
      setOrderSide("SELL");
    }
    $("order-panel").scrollIntoView({block: "nearest"});
    qty.focus();
  }
  if (cancel) {
    button.disabled = true;
    try {
      await write("/api/cancel", {market: model.market, id: cancel});
      notify("剩余委托已撤销");
      refreshAccount();
    } catch (error) {
      notify(localError(error.message), true);
      button.disabled = false;
    }
  }
});

$("wallet-link").addEventListener("click", () => {
  model.tab = "ledger";
  renderActivity();
  $("activity").scrollIntoView({behavior: "smooth", block: "nearest"});
});
$("refresh-button").addEventListener("click", async () => {
  if (manualUpdating) return;
  manualUpdating = true;
  const button = $("refresh-button");
  const version = model.version;
  button.disabled = true;
  button.setAttribute("aria-busy", "true");
  setText("refresh-label", "刷新中…");
  try {
    const results = await Promise.all([refreshWatch(true), refreshDetail(true), refreshChart(true), connect()]);
    if (version !== model.version) return;
    const account = await refreshAccount();
    if (version !== model.version) return;
    if (results.every(Boolean) && account) {
      notify("当前市场的行情、图表和钱包已刷新");
    } else {
      notify("部分数据暂未更新，请查看行情来源和账户状态", true);
    }
  } finally {
    manualUpdating = false;
    button.disabled = false;
    button.setAttribute("aria-busy", "false");
    setText("refresh-label", "刷新行情");
  }
});
$("star").addEventListener("click", async () => {
  const market = model.market, code = model.code;
  if (!model.book) return;
  const add = !model.watch.some(q => q.code === code);
  try {
    await write("/api/watch", {market, code, add});
    notify(add ? "已添加到自选" : "已移除自选");
    if (market === model.market) refreshWatch();
  } catch (error) { notify(localError(error.message), true); }
});
$("search").addEventListener("input", () => {
  clearTimeout(searchTimer);
  const q = $("search").value.trim(), market = model.market;
  const list = $("search-results");
  model.queryResults = [];
  if (!q) {
    list.hidden = true;
    return;
  }
  list.hidden = false;
  list.innerHTML = empty("正在搜索…");
  searchTimer = setTimeout(async () => {
    try {
      const data = await read("/api/search", {market, q});
      if (market !== model.market || q !== $("search").value.trim()) return;
      model.queryResults = data.items;
      list.innerHTML = data.items.length ? data.items.map(item => '<button data-select="' + escape(item.code) +
        '"><span>' + escape(item.name) + '</span><span class="code">' + escape(item.code) + "</span></button>").join("")
        : empty("未找到该市场的证券。");
    } catch (error) {
      if (market === model.market && q === $("search").value.trim()) {
        list.textContent = localError(error.message, "读取失败");
      }
    }
  }, 180);
});
$("search").addEventListener("keydown", event => {
  if (event.key === "Escape") $("search-results").hidden = true;
  if (event.key === "Enter" && model.queryResults.length) choose(model.queryResults[0].code);
});
for (const field of ["order-price", "order-qty", "order-type"]) $(field).addEventListener("input", renderTicket);
$("ticket").addEventListener("submit", event => {
  event.preventDefault();
  const item = model.book?.item;
  if (!item?.tradable) return;
  const qty = $("order-qty").value.trim(), limit = $("order-price").value.trim();
  const type = $("order-type").value;
  if (!/^\d+$/.test(qty) || Number(qty) <= 0 ||
      (type === "LIMIT" && !/^\d+(?:\.\d+)?$/.test(limit))) {
    notify("请检查委托价格和数量。", true);
    return;
  }
  model.order = {id: crypto.randomUUID(), market: model.market, code: model.code, side: model.side,
    qty: String(Number(qty)), type, price: limit};
  const account = markets[model.market];
  $("confirm-body").innerHTML = table(["项目", "委托信息"], [
    ["证券", escape(item.name) + " · " + escape(item.code)],
    ["市场", escape(t(account.name)) + " · " + account.currency],
    ["方向", direction(model.side)],
    ["委托", type === "LIMIT" ? escape(t("限价")) + " " + price(limit) : escape(t("保护市价"))],
    ["数量", n(qty) + " " + escape(t(item.kind === "ETF" ? "份" : "股"))]
  ]);
  $("confirmation").showModal();
});
$("back").addEventListener("click", () => $("confirmation").close());
$("confirm").addEventListener("click", async () => {
  const button = $("confirm");
  button.disabled = true;
  try {
    await write("/api/order", model.order);
    $("confirmation").close();
    $("order-qty").value = "";
    model.tab = "orders";
    notify("模拟委托已提交");
    refreshAccount();
  } catch (error) {
    notify(localError(error.message), true);
    $("confirmation").close();
  } finally {
    button.disabled = false;
  }
});
$("chart").addEventListener("pointermove", event => {
  model.hover = event.offsetX;
  renderChart();
});
$("chart").addEventListener("pointerleave", () => {
  model.hover = null;
  renderChart();
});
new ResizeObserver(renderChart).observe($("chart-wrap"));

async function connect() {
  try {
    const data = await read("/api/status");
    model.token = data.token;
    model.status = data.markets[model.market];
    model.connectionError = "";
    renderConnection();
    renderMarket();
    return true;
  } catch (error) {
    model.connectionError = error.message;
    renderConnection();
    return false;
  }
}

function renderConnection() {
  setText("footer-status", model.connectionError ? localError(model.connectionError, "读取失败") :
    "行情时间以市场当地时区显示");
}

function renderLanguage() {
  document.documentElement.lang = language;
  document.title = t("炒股模拟器");
  for (const {node, text, label, placeholder} of staticLabels) {
    if (text != null) node.textContent = t(text);
    if (label != null) node.setAttribute("aria-label", t(label));
    if (placeholder != null) node.placeholder = t(placeholder);
  }
  const button = $("language-toggle");
  const isEnglish = language === "en-US";
  button.textContent = isEnglish ? "中文" : "English";
  button.setAttribute("lang", isEnglish ? "zh-CN" : "en");
  button.setAttribute("aria-label", isEnglish ? "Switch to Chinese" : "切换到英文");
  setText("refresh-label", manualUpdating ? "刷新中…" : "刷新行情");
}

$("language-toggle").addEventListener("click", () => {
  language = language === "en-US" ? "zh-CN" : "en-US";
  localStorage.setItem("trade.language", language);
  clearTimeout(toastTimer);
  $("toast").hidden = true;
  renderLanguage();
  renderMarket();
  renderWallet();
  renderWatch();
  renderQuote();
  renderActivity();
  renderChart();
  renderConnection();
});

renderLanguage();
choose(null);
connect();
let updating = false;
setInterval(async () => {
  if (updating || manualUpdating || document.hidden) return;
  updating = true;
  await Promise.allSettled([refreshWatch(), refreshDetail(), refreshAccount()]);
  updating = false;
}, 5000);
setInterval(() => { if (!document.hidden && !manualUpdating && model.status?.open) refreshChart(); }, 45000);
setInterval(renderMarket, 1000);
