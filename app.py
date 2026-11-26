"""Local interface for the three-market paper trading terminal."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
from pathlib import Path
import secrets
import socket
import threading
import time
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen
import webbrowser

import markets as md
from broker import Broker


ROOT = Path(__file__).resolve().parent
LOG = logging.getLogger("terminal")
STATIC = {"/": ("index.html", "text/html; charset=utf-8"),
          "/app.css": ("app.css", "text/css; charset=utf-8"),
          "/app.js": ("app.js", "application/javascript; charset=utf-8")}


def watch_orders(broker):
    while True:
        started = time.time()
        try:
            broker.expire(started)
            for market in md.EXCHANGES:
                symbols = broker.active_symbols(market)
                if not symbols or not md.session(market)["open"]:
                    continue
                try:
                    quotes = md.quotes(market, symbols)
                    broker.observe(market, quotes)
                    jobs = {code: md.POOL.submit(md.tape, market, code, quote)
                            for code, quote in quotes.items()}
                    books = {code: md.POOL.submit(md.book_us, code, md.asset(market, code, quote)["kind"])
                             for code, quote in quotes.items()} if market == "US" else {}
                    for code, job in jobs.items():
                        try:
                            try:
                                ticks = job.result()
                            except (OSError, LookupError, ValueError):
                                ticks = []
                            quote = quotes[code]
                            if not broker.process(market, code, quote, ticks):
                                book = books[code].result() if code in books else {}
                                broker.process_book(market, code, {**quote, **book})
                        except Exception:
                            LOG.warning("Pending order data unavailable for %s:%s", market, code,
                                        exc_info=True)
                except Exception:
                    LOG.warning("Quote polling failed for %s", market, exc_info=True)
        except Exception:
            LOG.exception("Order polling failed")
        time.sleep(max(.75, 2.5 - (time.time() - started)))


class Terminal(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = not hasattr(socket, "SO_EXCLUSIVEADDRUSE")

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def __init__(self, address, broker):
        super().__init__(address, RequestHandler)
        self.broker = broker
        self.token = secrets.token_urlsafe(28)
        self.authority = f"127.0.0.1:{self.server_port}"
        self.url = "http://" + self.authority


class RequestHandler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send(self, body, content_type, status=200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self'; "
                         "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (ConnectionError, OSError):
            pass

    def reply(self, body, status=200):
        self.send(json.dumps(body, ensure_ascii=False, allow_nan=False).encode(),
                  "application/json; charset=utf-8", status)

    def matches_host(self):
        if self.headers.get("Host") in {self.server.authority, f"localhost:{self.server.server_port}"}:
            return True
        self.reply({"error": "本地地址无效。"}, 403)
        return False

    @staticmethod
    def market(value):
        if value not in md.EXCHANGES:
            raise ValueError("请选择 A 股、港股或美股。")
        return value

    def do_GET(self):
        if not self.matches_host():
            return
        path = urlsplit(self.path)
        if path.path in STATIC:
            file, content_type = STATIC[path.path]
            self.send((ROOT / "ui" / file).read_bytes(), content_type)
            return
        if path.path == "/favicon.ico":
            self.send(b"", "image/x-icon", 204)
            return
        try:
            self.reply(self.read_api(path.path, parse_qs(path.query)))
        except ValueError as error:
            self.reply({"error": str(error)}, 400)
        except LookupError as error:
            self.reply({"error": str(error.args[0])}, 404)
        except Exception:
            LOG.exception("GET %s failed", path.path)
            self.reply({"error": "数据暂不可用，请稍后刷新。"}, 503)

    def read_api(self, path, query):
        broker = self.server.broker
        if path == "/api/status":
            return {"app": "three-market-terminal", "token": self.server.token,
                    "markets": {key: md.session(key) for key in md.EXCHANGES}}
        market = self.market(query.get("market", [""])[0])
        force = query.get("refresh") == ["1"]
        if path == "/api/account":
            broker.expire()
            return broker.account(market)
        if path == "/api/watch":
            account = broker.account(market)
            watch = broker.watched(market)
            positions = [item["code"] for item in account["positions"]]
            try:
                codes = [item["code"] for item in watch] + positions
                quotes = md.quotes(market, codes, force=force)
                broker.observe(market, quotes)
                data_error = "部分报价暂不可用" if set(codes) - quotes.keys() else None
            except Exception:
                quotes = {}
                data_error = "报价源暂不可用"
            return {"watch": [{**item, **quotes.get(item["code"], {})} for item in watch],
                    "status": md.session(market), "errorMessage": data_error}
        if path == "/api/search":
            return {"items": md.search(market, query.get("q", [""])[0])}
        code = md.clean_code(market, query.get("code", [""])[0])
        if path == "/api/bars":
            period = query.get("period", ["day"])[0]
            if period not in {"intraday", "5m", "day", "week"}:
                raise ValueError("不支持的图表周期。")
            return md.bars(market, code, period, force=force)
        if path == "/api/detail":
            quote = md.quotes(market, [code], force=force).get(code)
            if not quote:
                raise LookupError("报价源暂无这只证券的有效报价。")
            broker.observe(market, {code: quote})
            asset_job = md.POOL.submit(md.asset, market, code, quote)
            tape_job = md.POOL.submit(md.tape, market, code, quote, force=force)
            item = asset_job.result()
            book = None
            if market == "US":
                book = md.POOL.submit(md.book_us, code, item["kind"], force=force)
            try:
                ticks = tape_job.result()
            except Exception:
                ticks = []
            if book:
                try:
                    quote = {**quote, **book.result()}
                except Exception:
                    pass
            return {"item": item, "quote": quote, "ticks": ticks[-24:], "now": time.time()}
        raise LookupError("此路径不可用。")

    def do_POST(self):
        if not self.matches_host():
            return
        expected_origin = "http://" + self.headers["Host"]
        if (self.headers.get("Origin") not in {None, expected_origin}
                or not secrets.compare_digest(self.headers.get("X-App-Token", ""), self.server.token)):
            self.reply({"error": "连接已失效，请刷新交易台。"}, 403)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                raise ValueError("委托请求大小无效。")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("请求格式不正确。")
            self.reply(self.write_api(urlsplit(self.path).path, payload))
        except (ValueError, TypeError) as error:
            self.reply({"error": str(error)}, 400)
        except LookupError as error:
            self.reply({"error": str(error.args[0])}, 404)
        except Exception:
            LOG.exception("POST failed")
            self.reply({"error": "当前无法处理委托，请检查委托列表后重试。"}, 503)

    def write_api(self, path, payload):
        broker = self.server.broker
        market = self.market(payload.get("market"))
        if path == "/api/cancel":
            broker.cancel(market, str(payload.get("id", "")))
            return {"ok": True}
        if path not in {"/api/order", "/api/watch"}:
            raise LookupError("此路径不可用。")
        code = md.clean_code(market, payload.get("code", ""))
        if path == "/api/watch" and not payload.get("add"):
            broker.watch(market, {"code": code}, False)
            return {"ok": True}
        quote = md.quotes(market, [code]).get(code)
        if not quote:
            raise ValueError("报价源暂无这只证券的有效报价。")
        if path == "/api/watch":
            if len(broker.watched(market)) >= 80:
                raise ValueError("该区域最多可保存 80 个自选证券。")
            broker.watch(market, quote, True)
            return {"ok": True}
        broker.expire()
        item = md.asset(market, code, quote)
        identifier = broker.submit(market, item, quote, payload)
        return {"ok": True, "id": identifier}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8740)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(levelname)s %(message)s")
    args.data_dir.mkdir(parents=True, exist_ok=True)
    log = logging.FileHandler(args.data_dir / "terminal.log", encoding="utf-8")
    log.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    LOG.addHandler(log)
    broker = Broker(args.data_dir / "wallet.sqlite3")
    for market in md.EXCHANGES:
        md.calendar(market)
    try:
        server = Terminal(("127.0.0.1", args.port), broker)
    except OSError as error:
        if getattr(error, "winerror", None) in {10013, 10048} or error.errno == 98:
            url = f"http://127.0.0.1:{args.port}"
            try:
                with urlopen(url + "/api/status", timeout=2) as response:
                    existing = json.load(response).get("app")
            except Exception:
                existing = None
            if existing == "three-market-terminal":
                print(f"炒股模拟器正在运行  {url}")
                if not args.no_browser:
                    webbrowser.open(url)
                return 0
            print(f"端口 {args.port} 被其他程序占用。")
        else:
            print(f"无法启动交易台：{error}")
        return 1
    threading.Thread(target=watch_orders, args=(broker,), daemon=True).start()
    print(f"炒股模拟器已启动  {server.url}", flush=True)
    if not args.no_browser:
        webbrowser.open(server.url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
