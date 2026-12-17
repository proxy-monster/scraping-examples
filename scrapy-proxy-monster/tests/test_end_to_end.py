"""A real Scrapy crawl through a local fake proxy: checks that the credentials,
with their country and session suffixes, reach the proxy as Scrapy sends them."""

import json
import subprocess
import sys
import textwrap

from fake_proxy import FakeProxy

SPIDER = textwrap.dedent(
    """
    import json, scrapy

    class Echo(scrapy.Spider):
        name = "echo"
        custom_settings = {
            "DOWNLOADER_MIDDLEWARES": {"scrapy_proxy_monster.ProxyMonsterMiddleware": 740},
            "PROXY_MONSTER_HOST": "127.0.0.1",
            "PROXY_MONSTER_PORT": __PORT__,
            "PROXY_MONSTER_COUNTRY": "US",
            "ROBOTSTXT_OBEY": False,
            "LOG_LEVEL": "WARNING",
        }

        async def start(self):  # Scrapy >= 2.13
            for request in self.start_requests():
                yield request

        def start_requests(self):  # older Scrapy
            yield scrapy.Request("http://example.test/a")
            yield scrapy.Request("http://example.test/b", meta={"proxy_monster_country": "DE", "proxy_monster_session": "s1"})

        def parse(self, response):
            yield json.loads(response.text)
    """
)


def test_crawl_through_fake_proxy(tmp_path, monkeypatch):
    with FakeProxy() as proxy:
        spider = tmp_path / "echo.py"
        spider.write_text(SPIDER.replace("__PORT__", str(proxy.port)))
        out = tmp_path / "out.json"
        env = {"PROXY_MONSTER_USERNAME": "demo-user", "PROXY_MONSTER_PASSWORD": "demo-pass", "PATH": ""}
        subprocess.run(
            [sys.executable, "-m", "scrapy", "runspider", str(spider), "-O", str(out)],
            check=True, env=env, cwd=tmp_path, timeout=60,
        )
    items = {i["url"]: i for i in json.loads(out.read_text())}
    assert items["http://example.test/a"]["password"] == "demo-pass_country-US"
    assert items["http://example.test/b"]["password"] == "demo-pass_country-DE_lifetime-10_session-s1"
    assert {i["user"] for i in items.values()} == {"demo-user"}
