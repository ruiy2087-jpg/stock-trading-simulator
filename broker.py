"""Persistent cash wallets and an execution simulator driven by observed trades."""

from contextlib import contextmanager
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path
import sqlite3
import time
from uuid import uuid4

import markets as md


OPENING_BALANCE = 100_000_000
ACTIVE = ("PENDING", "PARTIAL")
ACTIVE_SQL = "('PENDING','PARTIAL')"
SCHEMA = """
CREATE TABLE IF NOT EXISTS wallet (
    market TEXT PRIMARY KEY,
    cash INTEGER NOT NULL CHECK(cash >= 0)
);
CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY, market TEXT NOT NULL, code TEXT NOT NULL, name TEXT NOT NULL,
    side TEXT NOT NULL, type TEXT NOT NULL, qty INTEGER NOT NULL, filled INTEGER DEFAULT 0,
    limit_price TEXT NOT NULL, status TEXT NOT NULL, reserved INTEGER NOT NULL,
    gross INTEGER DEFAULT 0, gross_exact TEXT NOT NULL DEFAULT '0',
    fee INTEGER DEFAULT 0, kind TEXT NOT NULL, stamp INTEGER NOT NULL,
    same_day INTEGER NOT NULL, created REAL NOT NULL, expiry REAL NOT NULL, session TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS orders_by_market ON orders(market,status,code,created);
CREATE TABLE IF NOT EXISTS lots (
    id INTEGER PRIMARY KEY, market TEXT NOT NULL, code TEXT NOT NULL, name TEXT NOT NULL,
    qty INTEGER NOT NULL, cost INTEGER NOT NULL, sell_on TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS lots_by_symbol ON lots(market,code,sell_on);
CREATE TABLE IF NOT EXISTS fills (
    id INTEGER PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders(id),
    market TEXT NOT NULL, code TEXT NOT NULL, name TEXT NOT NULL, side TEXT NOT NULL,
    qty INTEGER NOT NULL, price TEXT NOT NULL, gross INTEGER NOT NULL, fee INTEGER NOT NULL,
    realized INTEGER NOT NULL, at REAL NOT NULL, source TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ledger (
    id INTEGER PRIMARY KEY, market TEXT NOT NULL, event TEXT NOT NULL, delta INTEGER NOT NULL,
    balance INTEGER NOT NULL, order_id TEXT, code TEXT, at REAL NOT NULL,
    settle_on TEXT, held INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS watches (
    market TEXT NOT NULL, code TEXT NOT NULL, name TEXT NOT NULL,
    PRIMARY KEY (market,code)
);
CREATE TABLE IF NOT EXISTS quote_marks (
    market TEXT NOT NULL, code TEXT NOT NULL, price TEXT NOT NULL, at REAL NOT NULL,
    PRIMARY KEY (market,code)
);
CREATE TABLE IF NOT EXISTS tick_use (
    market TEXT NOT NULL, code TEXT NOT NULL, seq TEXT NOT NULL,
    qty INTEGER NOT NULL, at REAL NOT NULL, PRIMARY KEY(market,code,seq)
);
"""


class Broker:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript(SCHEMA)
        with self.transaction() as db:
            if "gross_exact" not in {row["name"] for row in db.execute("PRAGMA table_info(orders)")}:
                db.execute("ALTER TABLE orders ADD COLUMN gross_exact TEXT NOT NULL DEFAULT '0'")
                db.execute("UPDATE orders SET gross_exact = CAST(gross / 100.0 AS TEXT) WHERE gross > 0")
            for market in md.EXCHANGES:
                cur = db.execute("INSERT OR IGNORE INTO wallet VALUES(?,?)", (market, OPENING_BALANCE))
                if cur.rowcount:
                    db.execute("INSERT INTO ledger(market,event,delta,balance,at) VALUES(?,?,?,?,?)",
                               (market, "OPEN", OPENING_BALANCE, OPENING_BALANCE, time.time()))
                    db.executemany("INSERT OR IGNORE INTO watches VALUES(?,?,?)",
                                   [(market, code, name) for code, name in md.STARTERS[market]])

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=8, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            yield db
        finally:
            db.close()

    @contextmanager
    def transaction(self):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                yield db
            except BaseException:
                db.rollback()
                raise
            else:
                db.commit()

    def active_symbols(self, market):
        with self.connect() as db:
            return [r[0] for r in db.execute(f"""
                SELECT DISTINCT code FROM orders WHERE market=? AND status IN {ACTIVE_SQL}
            """, (market,))]

    def watched(self, market):
        with self.connect() as db:
            return [dict(r) for r in db.execute("SELECT code,name FROM watches WHERE market=? ORDER BY rowid",
                                               (market,))]

    def watch(self, market, item, add):
        with self.transaction() as db:
            if add:
                db.execute("INSERT OR IGNORE INTO watches VALUES(?,?,?)", (market, item["code"], item["name"]))
            else:
                db.execute("DELETE FROM watches WHERE market=? AND code=?", (market, item["code"]))

    def observe(self, market, quotes):
        if not quotes:
            return
        with self.transaction() as db:
            db.executemany("""
                INSERT INTO quote_marks VALUES(?,?,?,?)
                ON CONFLICT(market,code) DO UPDATE SET price=excluded.price,at=excluded.at
                WHERE excluded.at >= quote_marks.at
            """, [(market, code, str(quote["price"]), quote["at"]) for code, quote in quotes.items()])

    def expire(self, now=None):
        now = time.time() if now is None else now
        with self.transaction() as db:
            db.execute(f"""
                UPDATE orders SET status=CASE WHEN type='MARKET' THEN 'CANCELLED' ELSE 'EXPIRED' END,
                    reserved=0 WHERE expiry<=? AND status IN {ACTIVE_SQL}
            """, (now,))
            db.execute("DELETE FROM tick_use WHERE at<?", (now - 14 * 86400,))

    def available(self, db, market, day):
        cash = db.execute("SELECT cash FROM wallet WHERE market=?", (market,)).fetchone()[0]
        frozen = db.execute(f"""
            SELECT COALESCE(SUM(reserved),0) FROM orders WHERE market=? AND side='BUY'
            AND status IN {ACTIVE_SQL}
        """, (market,)).fetchone()[0]
        pending = db.execute("""
            SELECT COALESCE(SUM(held),0) FROM ledger WHERE market=? AND settle_on>?
        """, (market, day)).fetchone()[0]
        return cash, frozen, pending, cash - frozen - (pending if market == "US" else 0)

    def shares(self, db, market, code, day):
        total, sellable = db.execute("""
            SELECT COALESCE(SUM(qty),0),COALESCE(SUM(CASE WHEN sell_on<=? THEN qty ELSE 0 END),0)
            FROM lots WHERE market=? AND code=?
        """, (day, market, code)).fetchone()
        frozen = db.execute(f"""
            SELECT COALESCE(SUM(qty-filled),0) FROM orders WHERE market=? AND code=?
            AND side='SELL' AND status IN {ACTIVE_SQL}
        """, (market, code)).fetchone()[0]
        return total, sellable - frozen

    def submit(self, market, item, quote, payload, now=None):
        now = time.time() if now is None else now
        if not item["tradable"]:
            raise ValueError("该证券的交易规则暂未核实，当前可查看行情。")
        side, order_type = payload.get("side"), payload.get("type")
        if side not in {"BUY", "SELL"} or order_type not in {"LIMIT", "MARKET"}:
            raise ValueError("委托方向或类型无效。")
        try:
            qty = int(payload["qty"])
            if str(qty) != str(payload["qty"]).strip() or not 0 < qty <= item["max"]:
                raise ValueError
        except (ValueError, OverflowError, TypeError, KeyError):
            raise ValueError(f"数量应为 1 至 {item['max']:,} 之间的整数。") from None
        request_id = str(payload.get("id") or uuid4())
        if len(request_id) > 48:
            raise ValueError("委托请求编号无效。")
        session = md.session(market, now)
        quote_day = md.local(market, quote["at"]).date().isoformat()
        low = quote.get("limitDown") if quote_day == session["date"] else None
        high = quote.get("limitUp") if quote_day == session["date"] else None
        expiry = session["close"]
        trading_date = session["date"]
        if order_type == "MARKET":
            if not (session["open"] and -3 <= now - quote["at"] <= 25):
                raise ValueError("保护市价委托需要连续交易时段和近期报价。")
            latest = Decimal(str(quote["price"]))
            raw = latest * Decimal("1.005" if side == "BUY" else ".995")
            if low:
                raw = max(raw, Decimal(str(low)))
            if high:
                raw = min(raw, Decimal(str(high)))
            tick = md.tick_size(market, item, raw)
            rounding = ROUND_CEILING if side == "BUY" else ROUND_FLOOR
            limit = (raw / tick).to_integral_value(rounding=rounding) * tick
            if low:
                limit = max(limit, Decimal(str(low)))
            if high:
                limit = min(limit, Decimal(str(high)))
            expiry = min(now + 18, expiry)
        else:
            try:
                limit = Decimal(str(payload.get("price", "")))
                if not limit.is_finite() or not Decimal(".0001") <= limit <= 1_000_000:
                    raise ValueError
                tick = md.tick_size(market, item, limit)
                if limit % tick:
                    raise ValueError(f"该报价的价格档位为 {tick}。")
            except InvalidOperation:
                raise ValueError("请输入有效的委托价格。") from None
            if expiry is None or expiry <= now:
                if not session["next"]:
                    raise ValueError("暂无下一交易日信息。")
                trading_date = md.local(market, session["next"]).date().isoformat()
                expiry = md.calendar(market).session_close(trading_date).timestamp()
            elif (low and limit < Decimal(str(low))) or (high and limit > Decimal(str(high))):
                raise ValueError("限价超出了今日行情给出的涨跌停范围。")
        if market == "HK" and item.get("currency") != "HKD":
            raise ValueError("请选择港币交易柜台。")
        with self.transaction() as db:
            existing = db.execute("SELECT market FROM orders WHERE id=?", (request_id,)).fetchone()
            if existing:
                if existing["market"] != market:
                    raise ValueError("委托请求编号已占用。")
                return request_id
            if side == "SELL":
                total, sellable = self.shares(db, market, item["code"], session["date"])
                if qty > sellable:
                    raise ValueError(f"当前可卖 {max(0, sellable):,}，请检查持仓、冻结及回转交易限制。")
            else:
                total = None
            odd_sale = side == "SELL" and qty == total and market == "CN"
            if (qty < item["min"] or qty % item["lot"]) and not odd_sale:
                if item["lot"] == 1:
                    raise ValueError(f"本证券单笔最少 {item['min']:,}。")
                raise ValueError(f"委托数量须为 {item['lot']:,} 的整手倍数。")
            gross = md.cents(limit * qty)
            fee = md.fees(market, side, qty, gross, item["kind"], item["stamp"])
            reserved = 0
            if side == "BUY":
                reserved = gross + fee
                _, _, _, available = self.available(db, market, session["date"])
                if reserved > available:
                    raise ValueError("当前可用资金不足以覆盖委托金额与预估费用。")
            db.execute("""
                INSERT INTO orders(id,market,code,name,side,type,qty,limit_price,status,reserved,
                    kind,stamp,same_day,created,expiry,session)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, (request_id, market, item["code"], item["name"], side, order_type, qty, str(limit),
                  "PENDING", reserved, item["kind"], item["stamp"], item["sameDay"], now, expiry, trading_date))
        return request_id

    def cancel(self, market, order_id):
        with self.transaction() as db:
            result = db.execute(f"""
                UPDATE orders SET status='CANCELLED',reserved=0
                WHERE market=? AND id=? AND status IN {ACTIVE_SQL}
            """, (market, order_id))
            if not result.rowcount:
                raise ValueError("委托已成交、撤销或到期。")

    def consume_lots(self, db, order, qty, day):
        left, basis = qty, 0
        lots = db.execute("""
            SELECT id,qty,cost FROM lots WHERE market=? AND code=? AND sell_on<=?
            ORDER BY id
        """, (order["market"], order["code"], day)).fetchall()
        for lot in lots:
            size = min(left, lot["qty"])
            consumed = lot["cost"] * size // lot["qty"]
            basis += consumed
            left -= size
            if size == lot["qty"]:
                db.execute("DELETE FROM lots WHERE id=?", (lot["id"],))
            else:
                db.execute("UPDATE lots SET qty=qty-?,cost=cost-? WHERE id=?",
                           (size, consumed, lot["id"]))
            if not left:
                return basis
        raise RuntimeError("可卖持仓与委托不一致")

    def execute(self, db, order, tick, qty):
        market, side = order["market"], order["side"]
        limit = Decimal(order["limit_price"])
        price = Decimal(str(tick["price"]))
        exact = Decimal(order["gross_exact"]) + price * qty
        filled = order["filled"] + qty
        left = order["qty"] - filled
        new_total = md.cents(exact)
        gross = new_total - order["gross"]
        fee = md.fees(market, side, filled, new_total, order["kind"], order["stamp"])
        fee_part = fee - order["fee"]
        day = order["session"]
        realized, held, settled = 0, 0, None
        if side == "BUY":
            movement = -gross - fee_part
            sell_on = day if order["same_day"] else md.settlement(market, day, 1)
            db.execute("INSERT INTO lots(market,code,name,qty,cost,sell_on) VALUES(?,?,?,?,?,?)",
                       (market, order["code"], order["name"], qty, -movement, sell_on))
        else:
            movement = gross - fee_part
            basis = self.consume_lots(db, order, qty, day)
            realized = movement - basis
            held = max(0, movement)
            settled = md.settlement(market, day, 2 if market == "HK" else 1)
        reserved = 0
        if side == "BUY" and left:
            worst = md.cents(exact + limit * left)
            reserved = worst - new_total + md.fees(market, side, order["qty"], worst,
                                                  order["kind"], order["stamp"]) - fee
        db.execute("UPDATE wallet SET cash=cash+? WHERE market=?", (movement, market))
        balance = db.execute("SELECT cash FROM wallet WHERE market=?", (market,)).fetchone()[0]
        db.execute("""INSERT INTO ledger(market,event,delta,balance,order_id,code,at,settle_on,held)
                   VALUES(?,?,?,?,?,?,?,?,?)""", (market, side, movement, balance, order["id"],
                                                  order["code"], tick["at"], settled, held))
        db.execute("""INSERT INTO fills(order_id,market,code,name,side,qty,price,gross,fee,realized,at,source)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""", (order["id"], market, order["code"], order["name"],
                                                         side, qty, str(price), gross, fee_part,
                                                         realized, tick["at"], tick["feed"]))
        db.execute("UPDATE orders SET filled=?,status=?,reserved=?,gross=?,gross_exact=?,fee=? WHERE id=?",
                   (filled, "PARTIAL" if left else "FILLED", reserved, new_total, str(exact), fee, order["id"]))
        db.execute("""
            INSERT INTO quote_marks VALUES(?,?,?,?)
            ON CONFLICT(market,code) DO UPDATE SET price=excluded.price,at=excluded.at
            WHERE excluded.at > quote_marks.at
        """, (market, order["code"], str(price), tick["at"]))

    def process(self, market, code, quote, ticks, now=None):
        now = time.time() if now is None else now
        current = md.session(market, now)
        if not current["open"] or not -3 <= now - quote["at"] <= 40:
            return 0
        qualifying = [tick for tick in ticks if -1 <= now - tick["at"] <= 35
                      and md.session(market, tick["at"])["open"]]
        if not qualifying:
            return 0
        executed = 0
        with self.transaction() as db:
            for tick in qualifying:
                used = db.execute("SELECT qty FROM tick_use WHERE market=? AND code=? AND seq=?",
                                  (market, code, tick["seq"])).fetchone()
                remaining = tick["qty"] - (used[0] if used else 0)
                if remaining <= 0:
                    continue
                orders = db.execute(f"""
                    SELECT * FROM orders WHERE market=? AND code=? AND status IN {ACTIVE_SQL}
                    AND created<=? AND expiry>? AND session=? ORDER BY created, rowid
                """, (market, code, tick["at"], now, current["date"])).fetchall()
                for order in orders:
                    limit = Decimal(order["limit_price"])
                    price = Decimal(str(tick["price"]))
                    side = order["side"]
                    low, high = quote.get("limitDown"), quote.get("limitUp")
                    if ((low and limit < Decimal(str(low))) or (high and limit > Decimal(str(high)))):
                        db.execute("UPDATE orders SET status='REJECTED',reserved=0 WHERE id=?", (order["id"],))
                        continue
                    if (side == "BUY" and price > limit) or (side == "SELL" and price < limit):
                        continue
                    if order["type"] == "LIMIT" and price == limit:
                        if tick["side"] != ("1" if side == "BUY" else "2"):
                            continue
                    qty = min(remaining, order["qty"] - order["filled"])
                    self.execute(db, order, tick, qty)
                    executed += qty
                    remaining -= qty
                    if not remaining:
                        break
                if remaining < tick["qty"] - (used[0] if used else 0):
                    db.execute("""
                        INSERT INTO tick_use VALUES(?,?,?,?,?)
                        ON CONFLICT(market,code,seq) DO UPDATE SET qty=excluded.qty
                    """, (market, code, tick["seq"], tick["qty"] - remaining, tick["at"]))
        return executed

    def process_book(self, market, code, quote, now=None):
        """Use the best displayed price for crossing orders when tape matching yields no fill."""
        now = time.time() if now is None else now
        current = md.session(market, now)
        stamp = quote.get("bookAt") or 0
        if not current["open"] or not -3 <= now - quote["at"] <= 25 or not 0 <= now - stamp <= 18:
            return
        if market == "US" and not quote.get("bookRealTime"):
            return
        book_fill_source = quote["bookFeed"] + " · 盘口估算"
        with self.transaction() as db:
            for side, depth in (("BUY", "ask"), ("SELL", "bid")):
                levels = quote.get(depth) or []
                if not levels:
                    continue
                best = levels[0]
                price = Decimal(str(best["price"]))
                size = best["qty"] * (100 if market == "CN" else 1)
                revision = quote.get("bookTime") or stamp
                sequence = f"book/{depth}/{revision}/{price}/{size}"
                old = db.execute("SELECT qty FROM tick_use WHERE market=? AND code=? AND seq=?",
                                 (market, code, sequence)).fetchone()
                used = old[0] if old else 0
                remaining = size - used
                if remaining <= 0:
                    continue
                orders = db.execute(f"""
                    SELECT * FROM orders WHERE market=? AND code=? AND side=? AND status IN {ACTIVE_SQL}
                    AND created<=? AND expiry>? AND session=? ORDER BY created,rowid
                """, (market, code, side, stamp, now, current["date"])).fetchall()
                for order in orders:
                    limit = Decimal(order["limit_price"])
                    if (side == "BUY" and price > limit) or (side == "SELL" and price < limit):
                        continue
                    low, high = quote.get("limitDown"), quote.get("limitUp")
                    if ((low and limit < Decimal(str(low))) or (high and limit > Decimal(str(high)))):
                        db.execute("UPDATE orders SET status='REJECTED',reserved=0 WHERE id=?", (order["id"],))
                        continue
                    qty = min(remaining, order["qty"] - order["filled"])
                    self.execute(db, order, {"price": price, "at": stamp, "feed": book_fill_source}, qty)
                    remaining -= qty
                    if not remaining:
                        break
                if remaining < size - used:
                    db.execute("""
                        INSERT INTO tick_use VALUES(?,?,?,?,?)
                        ON CONFLICT(market,code,seq) DO UPDATE SET qty=excluded.qty
                    """, (market, code, sequence, size - remaining, stamp))

    def account(self, market):
        day = md.local(market).date().isoformat()
        with self.connect() as db:
            db.execute("BEGIN")
            cash, frozen, unsettled, available = self.available(db, market, day)
            positions = []
            for row in db.execute("""
                SELECT l.code,MAX(l.name) name,SUM(l.qty) qty,SUM(l.cost) cost,q.price,q.at
                FROM lots l LEFT JOIN quote_marks q ON q.market=l.market AND q.code=l.code
                WHERE l.market=? GROUP BY l.code ORDER BY l.code
            """, (market,)):
                p = dict(row)
                p["sellable"] = self.shares(db, market, p["code"], day)[1]
                p["value"] = md.cents(Decimal(p["price"]) * p["qty"]) if p["price"] else p["cost"]
                p["pnl"] = p["value"] - p["cost"]
                positions.append(p)
            value = sum(p["value"] for p in positions)
            realized = db.execute("SELECT COALESCE(SUM(realized),0) FROM fills WHERE market=?",
                                  (market,)).fetchone()[0]
            wallet = {"initial": OPENING_BALANCE, "cash": cash, "available": available, "frozen": frozen,
                      "unsettled": unsettled, "marketValue": value, "equity": cash + value,
                      "pnl": cash + value - OPENING_BALANCE, "realized": realized}
            return {
                "wallet": wallet, "positions": positions,
                "orders": [dict(o) for o in db.execute(f"""
                    SELECT * FROM orders WHERE market=?
                    ORDER BY status IN {ACTIVE_SQL} DESC, created DESC LIMIT 200
                """, (market,))],
                "fills": [dict(r) for r in db.execute("""
                    SELECT * FROM fills WHERE market=? ORDER BY id DESC LIMIT 150
                """, (market,))],
                "ledger": [dict(r) for r in db.execute("""
                    SELECT * FROM ledger WHERE market=? ORDER BY id DESC LIMIT 150
                """, (market,))],
            }
