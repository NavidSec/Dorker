#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time
import signal
import argparse
import requests
import importlib.util
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse, parse_qs, urlsplit, unquote
from bs4 import BeautifulSoup
from threading import Lock

CONFIG_DIR = "./config/dorks"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
DEFAULT_THREADS = 4
DEFAULT_RATE = 3.0
RETRY_MAX = 3
RETRY_BACKOFF = 1.5

STATUS_GREEN = "\033[1;32m"
STATUS_RED = "\033[1;31m"
STATUS_ORANGE = "\033[1;33m"
RESET = "\033[0m"

DEFAULT_ENGINES = ["google","bing","yahoo","duckduckgo","baidu","yandex","ask","naver","aol","seznam"]

ENGINE_FUNCTIONS = {}

class RateLimiter:
    def __init__(self, rps):
        self.rps = float(rps) if rps and float(rps) > 0 else 0.0
        self.lock = Lock()
        self.last = 0.0
    def acquire(self):
        if not self.rps:
            return
        spacing = 1.0 / self.rps
        with self.lock:
            now = time.monotonic()
            elapsed = now - self.last
            if elapsed < spacing:
                time.sleep(spacing - elapsed)
                now = time.monotonic()
            self.last = now

def domain_from_url(url):
    try:
        parsed = urlparse(url if "://" in url else "http://" + url)
        return parsed.hostname.lower() if parsed.hostname else None
    except:
        return None

def unwrap_redirect(href):
    if not href:
        return href
    lower = href.lower()
    for sep in ('ru=','u=','url=','q='):
        if sep in lower:
            try:
                part = href.split(sep,1)[1].split('&',1)[0]
                part = unquote(part)
                if part.startswith('http'):
                    return part
            except:
                continue
    return href

def get_with_retries(session, url, headers=None, params=None, timeout=15, rl=None):
    attempt = 0
    backoff = 1.0
    while attempt < RETRY_MAX:
        if rl:
            rl.acquire()
        try:
            r = session.get(url, headers=headers, params=params, timeout=timeout)
            text = r.text.lower() if r.text else ''
            if r.status_code == 429 or 'captcha' in text or 'unusual traffic' in text:
                attempt += 1
                time.sleep(backoff)
                backoff *= RETRY_BACKOFF
                continue
            r.raise_for_status()
            return r
        except requests.RequestException:
            attempt += 1
            if attempt >= RETRY_MAX:
                raise
            time.sleep(backoff)
            backoff *= RETRY_BACKOFF
    raise RuntimeError('failed after retries')

def find_engines_paths(config_dir):
    candidates = []
    candidates.append(os.path.join(config_dir, "engines.py"))
    parent = os.path.dirname(config_dir.rstrip("/\\"))
    if parent:
        candidates.append(os.path.join(parent, "engines.py"))
    candidates.append(os.path.join(".", "engines.py"))
    valid = [p for p in candidates if os.path.isfile(p)]
    return valid

def load_engines_module(path):
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("user_engines", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:
        print(f"{STATUS_RED}[!] failed to load engines module {path}: {e}{RESET}")
        return None
    injectables = {
        "USER_AGENT": USER_AGENT,
        "get_with_retries": get_with_retries,
        "BeautifulSoup": BeautifulSoup,
        "parse_qs": parse_qs,
        "urlsplit": urlsplit,
        "unquote": unquote,
        "unwrap_redirect": unwrap_redirect,
        "domain_from_url": domain_from_url,
        "RateLimiter": RateLimiter,
    }
    for name, val in injectables.items():
        try:
            setattr(mod, name, val)
        except Exception:
            pass
    if hasattr(mod, "ENGINE_FUNCTIONS") and isinstance(getattr(mod, "ENGINE_FUNCTIONS"), dict):
        return {k.lower(): v for k, v in getattr(mod, "ENGINE_FUNCTIONS").items()}
    funcs = {}
    for name in dir(mod):
        if name.startswith("search_"):
            engine_name = name.split("search_", 1)[1].lower()
            obj = getattr(mod, name)
            if callable(obj):
                funcs[engine_name] = obj
    return funcs if funcs else None

def load_dorks(level):
    fname = os.path.join(CONFIG_DIR, f"dorks-l{level}.txt")
    if not os.path.isfile(fname):
        print(f"{STATUS_RED}[!] file {fname} not found{RESET}")
        return []
    with open(fname, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    return lines

def main():
    parser = argparse.ArgumentParser(description="Dorker - multi search dorker tool")
    parser.add_argument("-u", "--url", required=True, help="Target domain")
    parser.add_argument("-l", "--level", default=1, type=int, choices=[1,2,3], help="Dork level 1-3")
    parser.add_argument("-r", "--rate", default=1, type=float, help="Rate limit per engine")
    parser.add_argument("-t", "--threads", default=DEFAULT_THREADS, type=int, help="Number of threads")
    parser.add_argument("-e", "--engines", default=",".join(DEFAULT_ENGINES), help="Comma separated engines")
    parser.add_argument("--proxy", default=None, help="Optional proxy, e.g. http://127.0.0.1:8080 or socks5://...")
    args = parser.parse_args()

    def _sigint_handler(signum, frame):
        os._exit(130)
    signal.signal(signal.SIGINT, _sigint_handler)

    candidates = find_engines_paths(CONFIG_DIR)
    loaded_engines = None
    if candidates:
        chosen = candidates[0]
        loaded_engines = load_engines_module(chosen)
        if loaded_engines:
            ENGINE_FUNCTIONS.update(loaded_engines)
        else:
            print(f"{STATUS_ORANGE}[-] found {chosen} but failed to extract engine functions{RESET}")
    else:
        print(f"{STATUS_ORANGE}[-] no engines.py found in expected locations; falling back to built-in/default list (may be empty){RESET}")

    domain = args.url.strip()
    engines_requested = [e.strip().lower() for e in args.engines.split(",") if e.strip()]
    engines = [e for e in engines_requested if e in ENGINE_FUNCTIONS]
    if not engines:
        print(f"{STATUS_RED}[!] No valid search engines selected (available: {', '.join(sorted(ENGINE_FUNCTIONS.keys()))}){RESET}")
        sys.exit(1)

    print("═"*60)
    print("║{:^58}║".format("D   O   R   K   E   R"))
    print("║")
    print("║")
    print("║")
    print("║")
    print("║{:^58}║".format("Powered by NavidSec"))
    print("═"*60)

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"})
    if args.proxy:
        session.proxies.update({"http": args.proxy, "https": args.proxy})

    rl = RateLimiter(args.rate)
    dorks = load_dorks(args.level)
    if not dorks:
        print(f"{STATUS_RED}[!] No dorks loaded, exiting...{RESET}")
        sys.exit(1)

    def safe_call(func, q, session, limit, rl):
        try:
            return func(q, session, limit, rl) or []
        except Exception:
            return []

    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        future_to_query = {}
        for engine in engines:
            func = ENGINE_FUNCTIONS.get(engine)
            if not func:
                print(f"{STATUS_ORANGE}[-] skipping missing engine function: {engine}{RESET}")
                continue
            for dork in dorks:
                q = f"{dork} site:{domain}"
                future = executor.submit(safe_call, func, q, session, 10, rl)
                future_to_query[future] = (engine, q)
        try:
            for future in as_completed(future_to_query):
                engine, q = future_to_query[future]
                try:
                    results = future.result()
                    if not results:
                        print(f"[{engine}] {q} -> no results")
                    else:
                        for title, href in results:
                            print(f"[{engine}] {title} -> {href}")
                except Exception:
                    pass
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    main()
