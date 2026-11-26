"""Market sessions, instrument reference data, and observed quotes."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
from functools import lru_cache
from io import BytesIO
import json
import math
import re
import threading
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from zoneinfo import ZoneInfo

import exchange_calendars as xcals


EXCHANGES = {
    "CN": ("A 股", "CNY", "Asia/Shanghai", "XSHG"),
    "HK": ("港股", "HKD", "Asia/Hong_Kong", "XHKG"),
    "US": ("美股", "USD", "America/New_York", "XNYS"),
}
STARTERS = {
    "CN": [("600519", "贵州茅台"), ("300750", "宁德时代"), ("002594", "比亚迪"),
           ("601318", "中国平安"), ("510300", "沪深300ETF"), ("920819", "颖泰生物")],
    "HK": [("00700", "腾讯控股"), ("09988", "阿里巴巴-W"), ("03690", "美团-W"),
           ("01810", "小米集团-W"), ("00005", "汇丰控股"), ("02800", "盈富基金")],
    "US": [("AAPL", "苹果"), ("NVDA", "英伟达"), ("MSFT", "微软"),
           ("TSLA", "特斯拉"), ("AMZN", "亚马逊"), ("SPY", "标普500 ETF")],
}
PUBLIC = "腾讯证券"
TAPE = "东方财富 · 成交明细"
COMMON_US_ETFS = {"SPY", "QQQ", "IVV", "VOO", "IWM", "DIA", "VTI"}
POOL = ThreadPoolExecutor(max_workers=12)
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
HK_REFERENCE = "https://www.hkex.com.hk/eng/services/trading/securities/securitieslists/ListOfSecurities.xlsx"
HK_XML = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def local(market, stamp=None):
    return datetime.fromtimestamp(time.time() if stamp is None else stamp,
                                  ZoneInfo(EXCHANGES[market][2]))


@lru_cache
def calendar(market):
    return xcals.get_calendar(EXCHANGES[market][3])


def session(market, stamp=None):
    now = local(market, stamp)
    date = now.date().isoformat()
    result = {"date": date, "clock": now.isoformat(timespec="seconds"),
              "zone": {"CN": "北京时间", "HK": "香港时间", "US": "纽约时间"}[market],
              "open": False, "status": "休市", "close": None, "next": None}
    cal = calendar(market)
    try:
        trading_day = cal.is_session(date)
        next_day = cal.next_session(date) if trading_day else cal.date_to_session(date, direction="next")
        result["next"] = cal.session_open(next_day).timestamp()
    except ValueError:
        result["status"] = "交易日历待更新"
        return result
    if not trading_day:
        return result
    opening = cal.session_open(date).timestamp()
    closing = cal.session_close(date).timestamp()
    now_stamp = now.timestamp()
    result["close"] = closing
    minute = now.hour * 60 + now.minute
    if market == "CN":
        lunch = 690 <= minute < 780
    elif market == "HK":
        lunch = 720 <= minute < 780
    else:
        lunch = False
    if now_stamp < opening:
        result.update(status="待开盘", next=opening)
    elif now_stamp >= closing:
        result["status"] = "已收盘"
    elif lunch:
        result.update(status="午间休市", next=now.replace(hour=13, minute=0, second=0).timestamp())
    elif market == "CN" and minute >= 897:
        result["status"] = "收盘集合竞价"
    else:
        result.update(status="交易中", open=True, next=None)
    return result


def settlement(market, date, n):
    cal = calendar(market)
    day = date
    for _ in range(n):
        day = cal.next_session(day).date().isoformat()
    return day


def clean_code(market, code):
    value = str(code).strip().upper()
    if market == "HK" and re.fullmatch(r"\d{1,5}", value):
        return value.zfill(5)
    if market == "CN" and re.fullmatch(r"\d{6}", value):
        return value
    if market == "US" and re.fullmatch(r"[A-Z][A-Z0-9]{0,7}(?:[.-][A-Z]{1,2})?", value):
        return value.replace("-", ".")
    raise ValueError("请输入该市场的证券代码。")


def cn_venue(code):
    if code.startswith(("92", "43", "83", "87", "88", "82")):
        return "BJ"
    return "SH" if code.startswith(("5", "6")) else "SZ"


def ticker(market, code):
    if market == "CN":
        return cn_venue(code).lower() + code
    return market.lower() + code


def get(url, params=None, origin=None):
    url = url + "?" + urlencode(params) if params else url
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    if origin:
        headers.update({"Origin": origin, "Referer": origin + "/"})
    with urlopen(Request(url, headers=headers), timeout=6) as response:
        return response.read()


def get_json(url, params=None, origin=None):
    return json.loads(get(url, params, origin))


def number(value):
    try:
        value = float(str(value).replace(",", "").replace("$", "").rstrip("%"))
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def positive(value):
    parsed = number(value)
    return parsed if parsed and parsed > 0 else None


def parse_stamp(market, raw):
    digits = re.sub(r"\D", "", raw)
    if len(digits) != 14:
        raise ValueError("无有效行情时间")
    dt = datetime.strptime(digits, "%Y%m%d%H%M%S")
    return dt.replace(tzinfo=ZoneInfo(EXCHANGES[market][2])).timestamp()


_cache = {}
_cache_lock = threading.Lock()


def cached(key, ttl, loader, stale_for=0, *, force=False):
    now = time.monotonic()
    with _cache_lock:
        old = _cache.get(key)
        if not force and old and now - old[0] < ttl:
            return old[1]
    try:
        value = loader()
    except Exception:
        if not force and old and now - old[0] < stale_for:
            return old[1]
        raise
    with _cache_lock:
        _cache[key] = (now, value)
        if len(_cache) > 1500:
            for oldest in sorted(_cache, key=lambda item: _cache[item][0])[:200]:
                _cache.pop(oldest, None)
    return value


def qt_quotes(market, codes):
    by_ticker = {ticker(market, code): code for code in codes}
    content = get("https://qt.gtimg.cn/q=" + ",".join(by_ticker),
                  origin="https://finance.qq.com").decode("gb18030")
    result = {}
    for key, line in re.findall(r'v_([\w.]+)="([^"]*)"', content):
        code = by_ticker.get(key)
        row = line.split("~")
        if not code or len(row) < 38 or not positive(row[3]):
            continue
        try:
            stamp = parse_stamp(market, row[30])
        except ValueError:
            continue
        book = {}
        for side, first in (("bid", 9), ("ask", 19)):
            book[side] = [{"price": positive(row[i]), "qty": int(positive(row[i + 1]) or 0)}
                          for i in range(first, first + 10, 2)
                          if positive(row[i]) and positive(row[i + 1])]
        cash = number(row[37])
        if cash is not None and market == "CN":
            cash *= 10000
        result[code] = {
            "code": code, "name": row[1], "price": positive(row[3]), "prev": positive(row[4]),
            "open": positive(row[5]), "high": positive(row[33]), "low": positive(row[34]),
            "volume": int(number(row[36]) or 0), "amount": cash, "change": number(row[31]),
            "pct": number(row[32]), "at": stamp, "feed": PUBLIC, "bookFeed": PUBLIC,
            "bookAt": stamp,
            "limitUp": positive(row[47]) if market == "CN" and len(row) > 48 else None,
            "limitDown": positive(row[48]) if market == "CN" and len(row) > 48 else None,
            "bookUnit": "手" if market == "CN" else "源单位", **book,
        }
    return result


def quotes(market, codes, *, force=False):
    normalized = tuple(sorted(set(codes)))
    if not normalized:
        return {}
    return cached(("quotes", market, normalized), 2.5, lambda: qt_quotes(market, normalized),
                  600, force=force)


def hk_reference():
    def load():
        result = {}
        with ZipFile(BytesIO(get(HK_REFERENCE))) as archive:
            strings = ["".join(t.text or "" for t in node.iter(HK_XML + "t"))
                       for node in ET.fromstring(archive.read("xl/sharedStrings.xml"))]
            with archive.open("xl/worksheets/sheet1.xml") as sheet:
                for _, row in ET.iterparse(sheet, events=("end",)):
                    if row.tag != HK_XML + "row":
                        continue
                    cells = {}
                    for cell in row:
                        raw = cell.findtext(HK_XML + "v", "")
                        if raw:
                            value = strings[int(raw)] if cell.get("t") == "s" else raw
                            cells[re.sub(r"\d", "", cell.get("r", ""))] = value.strip()
                    row.clear()
                    code = cells.get("A", "")
                    size = positive(cells.get("E"))
                    kind = "ETF" if cells.get("D") == "Exchange Traded Funds" else "股票"
                    trading_type = kind == "ETF" or cells.get("C") == "Equity"
                    if re.fullmatch(r"\d{5}", code) and size and trading_type and cells.get("Q") == "HKD":
                        result[code] = {"name": cells.get("B"), "lot": int(size), "min": int(size),
                                        "kind": kind, "stamp": cells.get("H") == "Y",
                                        "spread": cells.get("P"), "reference": "港交所证券名单"}
        if not result:
            raise RuntimeError("港交所证券名单暂无可用记录")
        return result
    return cached(("hk-reference",), 21600, load, 3 * 86400)


def east_search(query):
    result = get_json("https://searchapi.eastmoney.com/api/suggest/get", {
        "input": query, "type": "14", "count": "40",
        "token": "D43BF722C8E33BDC906FB84FD9F326E8",
    }, "https://quote.eastmoney.com")
    return result.get("QuotationCodeTable", {}).get("Data") or []


def search(market, query):
    query = query.strip()[:60]
    if not query:
        return [{"code": code, "name": name} for code, name in STARTERS[market]]
    if market == "HK" and query.isdigit():
        query = query.zfill(5)
    classes = {"CN": {"AStock", "NEEQ", "Fund"}, "HK": {"HK"}, "US": {"UsStock"}}[market]
    items = cached(("search", query), 180, lambda: east_search(query), 3600)
    result = []
    for item in items:
        code = item.get("Code", "")
        if item.get("Classify") not in classes:
            continue
        try:
            code = clean_code(market, code)
        except ValueError:
            continue
        if market == "CN" and item["Classify"] == "NEEQ" and not code.startswith("92"):
            continue
        result.append({"code": code, "name": item["Name"]})
    seen = set()
    return [item for item in result if not (item["code"] in seen or seen.add(item["code"]))][:18]


def nasdaq(market_code, kind="股票"):
    endpoint = "https://api.nasdaq.com/api/quote/" + market_code
    try:
        data = get_json(endpoint + "/info", {"assetclass": "etf" if kind == "ETF" else "stocks"},
                        "https://www.nasdaq.com")
        return data.get("data") or {}
    except Exception:
        return {}


def data_id(market, code):
    if market == "CN":
        return ("1." if cn_venue(code) == "SH" else "0.") + code
    if market == "HK":
        return "116." + code

    def lookup():
        for row in east_search(code):
            if row.get("Classify") == "UsStock" and row.get("Code", "").replace("-", ".") == code:
                return row["QuoteID"]
        return None
    return cached(("secid", code), 86400, lookup, 7 * 86400)


def asset(market, code, quote):
    name = quote["name"]
    base = {"name": name, "kind": "股票", "lot": 1, "min": 1, "max": 1000000,
            "code": code, "market": market, "currency": EXCHANGES[market][1],
            "venue": market, "sameDay": market != "CN", "tradable": True, "stamp": True}
    if market == "HK":
        try:
            row = hk_reference().get(code)
        except Exception:
            row = None
        return {**base, **(row or {}), "name": name, "tradable": bool(row)}
    if market == "CN":
        venue = cn_venue(code)
        fund = code.startswith(("15", "16", "50", "51", "52", "56", "58"))
        etf = fund and "ETF" in name.upper()
        star = code.startswith(("688", "689"))
        same_day = etf and any(word in name.upper() for word in (
            "黄金", "国债", "货币", "纳指", "纳斯达克", "标普", "恒生", "日经", "德国", "法国",
            "港股", "港股通", "跨境", "原油", "商品", "美股"))
        # Cross-border and other special ETFs require a verified product classification.
        known_turnaround = code in {"513100", "513500", "518880", "511010", "511880"}
        return {**base, "venue": venue, "kind": "ETF" if etf else "股票",
                "lot": 1 if star or venue == "BJ" else 100, "min": 200 if star else 100,
                "max": 100000 if star else 300000 if code.startswith(("300", "301")) else 1000000,
                "sameDay": known_turnaround,
                "tradable": not (fund and not etf or same_day and not known_turnaround)}
    etf = "ETF" in name.upper() or code in COMMON_US_ETFS
    return {**base, "kind": "ETF" if etf else "股票"}


def public_tape(market, code, quote):
    secid = data_id(market, code)
    if not secid:
        return []
    data = get_json("https://push2.eastmoney.com/api/qt/stock/details/get", {
        "secid": secid, "pos": "-64", "fields1": "f1,f2,f3,f4,f5",
        "fields2": "f51,f52,f53,f54,f55", "fltt": "2",
    }, "https://quote.eastmoney.com").get("data") or {}
    raw_rows = data.get("details") or []
    previous = positive(data.get("prePrice"))
    if previous and quote.get("prev") and abs(previous / quote["prev"] - 1) > .0001:
        return []
    rows = []
    unique = Counter()
    current = local(market, quote["at"])
    for line in raw_rows:
        parts = line.split(",")
        if len(parts) < 5 or not (price := positive(parts[1])) or not (amount := positive(parts[2])):
            continue
        day = current.astimezone(ZoneInfo("Asia/Shanghai")) if market == "US" else current
        try:
            hh, mm, ss = (int(x) for x in parts[0].split(":"))
            moment = day.replace(hour=hh, minute=mm, second=ss, microsecond=0)
        except ValueError:
            continue
        multiplier = 100 if market == "CN" else 1
        qty = int(amount * multiplier)
        stamp = int(moment.timestamp())
        key = f"{stamp}/{Decimal(parts[1]).normalize()}/{qty}/{parts[4]}"
        unique[key] += 1
        rows.append({"at": stamp, "price": price, "qty": qty, "side": parts[4],
                     "seq": key + "/" + str(unique[key]), "feed": TAPE})
    return sorted(rows, key=lambda row: row["at"])


def tencent_tape(market, code, quote):
    if market != "CN":
        return []
    endpoint = "https://stock.gtimg.cn/data/index.php"
    params = {"appn": "detail", "c": ticker(market, code)}
    origin = "https://finance.qq.com"
    pages = get(endpoint, {**params, "action": "timeline"}, origin).decode("gb18030")
    page_count = len(re.findall(r"\d{2}:\d{2}:\d{2}~\d{2}:\d{2}:\d{2}", pages))
    if not page_count:
        return []
    content = get(endpoint, {**params, "action": "data", "p": page_count - 1}, origin).decode("gb18030")
    day = local(market, quote["at"])
    rows = []
    for stamp, price, amount, flag in re.findall(
            r"\d+/(\d{2}:\d{2}:\d{2})/([\d.]+)/[-\d.]+/(\d+)/[\d.]+/([BSM])", content):
        hours, minutes, seconds = map(int, stamp.split(":"))
        at = int(day.replace(hour=hours, minute=minutes, second=seconds).timestamp())
        qty = int(amount) * 100
        side = {"B": "2", "S": "1", "M": "4"}[flag]
        rows.append({"at": at, "price": float(price), "qty": qty, "side": side,
                     "seq": f"{at}/{Decimal(price).normalize()}/{qty}/{side}/1",
                     "feed": "腾讯证券 · 成交明细"})
    return rows


def tape(market, code, quote, *, force=False):
    def load():
        try:
            rows = public_tape(market, code, quote)
        except Exception:
            rows = []
        if rows:
            return rows
        rows = tencent_tape(market, code, quote)
        if not rows:
            raise LookupError("暂无成交明细")
        return rows
    return cached(("tape", market, code, local(market, quote["at"]).date()), 2.5, load, 43200,
                  force=force)


def book_us(code, kind, *, force=False):
    def load():
        response = nasdaq(code, kind)
        observed = time.time()
        p = response.get("primaryData") or {}
        result = {}
        for side in ("bid", "ask"):
            price = positive(p.get(side + "Price"))
            qty = positive(p.get(side + "Size"))
            result[side] = [{"price": price, "qty": int(qty)}] if price and qty else []
        return {**result, "bookFeed": "Nasdaq · 最优买卖", "bookUnit": "源单位",
                "bookTime": p.get("lastTradeTimestamp"), "bookAt": observed,
                "bookRealTime": p.get("isRealTime") is True and response.get("marketStatus") == "Open"}
    return cached(("nasdaq-book", code), 5, load, force=force)


def _east_bars(market, code, period):
    secid = data_id(market, code)
    if not secid:
        return []
    data = get_json("https://push2his.eastmoney.com/api/qt/stock/kline/get", {
        "secid": secid, "klt": {"intraday": "1", "5m": "5", "day": "101", "week": "102"}[period],
        "fqt": "0", "lmt": "150" if period != "intraday" else "400", "end": "20500101",
        "fields1": "f1,f2,f3,f4,f5,f6", "fields2": "f51,f52,f53,f54,f55,f56,f57",
    }, "https://quote.eastmoney.com").get("data") or {}
    rows = []
    for entry in data.get("klines") or []:
        date, op, cl, hi, lo, vol, *_ = entry.split(",")
        if all(positive(x) for x in (op, cl, hi, lo)):
            rows.append([date, float(op), float(hi), float(lo), float(cl), int(float(vol))])
    return rows


def _yahoo_bars(market, code, period):
    if market == "CN":
        venue = cn_venue(code)
        if venue == "BJ":
            return []
        symbol = code + (".SS" if venue == "SH" else ".SZ")
    elif market == "HK":
        symbol = code[1:] + ".HK"
    else:
        symbol = code.replace(".", "-")
    period_range, interval = {"intraday": ("5d", "1m"), "5m": ("5d", "5m"),
                              "day": ("6mo", "1d"), "week": ("2y", "1wk")}[period]
    data = get_json("https://query1.finance.yahoo.com/v8/finance/chart/" + symbol, {
        "range": period_range, "interval": interval, "includePrePost": "false",
    })["chart"]["result"][0]
    series = data["indicators"]["quote"][0]
    rows = []
    latest = local(market, data["meta"]["regularMarketTime"]).date()
    for i, stamp in enumerate(data.get("timestamp", [])):
        moment = local(market, stamp)
        if period == "intraday" and moment.date() != latest:
            continue
        date = moment.strftime("%Y-%m-%d %H:%M" if "m" in period or period == "intraday" else "%Y-%m-%d")
        values = [series[k][i] for k in ("open", "high", "low", "close", "volume")]
        if all(positive(x) for x in values[:4]):
            rows.append([date, *values[:4], values[4] or 0])
    return rows[-400:] if period == "intraday" else rows[-140:]


def _sina_bars(market, code, period):
    scale = {"intraday": 1, "5m": 5, "day": 240, "week": 1200}[period]
    raw = get("https://quotes.sina.cn/cn/api/jsonp_v2.php/var%20_kline=/CN_MarketDataService.getKLineData",
              {"symbol": ticker(market, code), "scale": scale, "ma": "no", "datalen": 400})
    match = re.search(r"var _kline=\((.*)\);", raw.decode("utf-8"))
    if not match:
        return []
    records = json.loads(match[1]) or []
    return [[x["day"][:16], float(x["open"]), float(x["high"]), float(x["low"]),
             float(x["close"]), int(x["volume"])] for x in records
            if all(positive(x.get(k)) for k in ("open", "high", "low", "close"))]


def bars(market, code, period, *, force=False):
    def load():
        if market == "US":
            providers = [(_yahoo_bars, "Yahoo Finance"), (_east_bars, "东方财富")]
        else:
            providers = [(_east_bars, "东方财富"), (_yahoo_bars, "Yahoo Finance")]
        if market == "CN":
            providers.append((_sina_bars, "新浪财经"))
        for fetch, source in providers:
            try:
                rows = fetch(market, code, period)
            except (OSError, ValueError, KeyError, TypeError, IndexError):
                continue
            if not rows:
                continue
            if period == "intraday":
                last_day = rows[-1][0][:10]
                rows = [row for row in rows if row[0].startswith(last_day)]
            return {"rows": rows[-400:], "source": source, "period": period,
                    "unadjusted": fetch is _east_bars,
                    "volumeUnit": "手" if market == "CN" and fetch is _east_bars else "股"}
        raise LookupError("行情源暂无这个周期的数据")
    return cached(("bars", market, code, period), 35 if period == "intraday" else 90,
                  load, 86400, force=force)


def tick_size(market, item, price):
    if market == "CN":
        return Decimal("0.001" if item["kind"] == "ETF" else "0.01")
    if market == "US":
        return Decimal("0.01" if price >= 1 else "0.0001")
    if item.get("spread") == "5":
        bands = (("1", ".001"), ("5", ".002"), ("10", ".005"), ("20", ".01"),
                 ("100", ".02"), ("200", ".05"), ("500", ".1"),
                 ("1000", ".2"), ("2000", ".5"), ("9995", "1"))
    else:
        standard = item.get("spread") == "1"
        bands = ((".25", ".001"), (".5", ".005"), ("10", ".005" if standard else ".01"),
                 ("20", ".01" if standard else ".02"), ("50", ".02" if standard else ".05"),
                 ("100", ".05"), ("200", ".1"), ("500", ".2"), ("1000", ".5"),
                 ("2000", "1"), ("5000", "2"), ("9995", "5"))
    return next((Decimal(tick) for upper, tick in bands if price <= Decimal(upper)),
                Decimal("5"))


def cents(value):
    return int((Decimal(str(value)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def fees(market, side, units, gross, kind, stamp=True):
    value = Decimal(gross) / 100
    if not units:
        return 0
    if market == "CN":
        commission = max(5, value * Decimal(".0003"))
        tax = value * Decimal(".0005") if kind == "股票" and side == "SELL" else 0
        transfer = value * Decimal(".00001") if kind == "股票" else 0
        return cents(commission) + cents(tax) + cents(transfer)
    if market == "HK":
        commission = max(3, value * Decimal(".0003"))
        tax = (value * Decimal(".001")).to_integral_value(rounding=ROUND_CEILING) if stamp else 0
        return sum(cents(x) for x in (commission, tax, value * Decimal(".000027"),
                                      value * Decimal(".0000015"), value * Decimal(".0000565")))
    if side == "SELL":
        regulatory = value * Decimal(".00002060")
        activity = min(Decimal("9.79"), units * Decimal(".000195"))
        return cents(regulatory) + cents(activity)
    return 0
