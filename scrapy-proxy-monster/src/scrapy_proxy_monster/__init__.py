"""Scrapy downloader middleware for proxy.monster proxies.

Routes every request through a proxy.monster gateway, with country
targeting, rotating or sticky sessions, and a fresh IP when a site bans
the current one. See https://github.com/proxy-monster/scraping-examples
"""

from .middleware import ProxyMonsterMiddleware, build_proxy_url, new_session_id

__all__ = ["ProxyMonsterMiddleware", "build_proxy_url", "new_session_id"]
__version__ = "0.1.0"
