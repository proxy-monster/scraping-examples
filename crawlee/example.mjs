// proxy.monster with Crawlee: each Crawlee session gets its own sticky residential IP.
// When Crawlee retires a blocked session, the next one gets a new IP.
//   npm install
//   PROXY_MONSTER_USERNAME=... PROXY_MONSTER_PASSWORD=... node example.mjs
import { CheerioCrawler, ProxyConfiguration } from "crawlee";
import { sessionToProxyUrl } from "./proxy.mjs";

const proxyConfiguration = new ProxyConfiguration({
  newUrlFunction: (sessionId) => sessionToProxyUrl(sessionId),
});

const crawler = new CheerioCrawler({
  proxyConfiguration,
  useSessionPool: true,
  persistCookiesPerSession: true,
  maxRequestsPerCrawl: 20,
  async requestHandler({ $, request, enqueueLinks, pushData, proxyInfo }) {
    for (const el of $("div.quote").toArray()) {
      await pushData({ text: $(el).find("span.text").text(), author: $(el).find("small.author").text() });
    }
    console.log(request.url, "via session", proxyInfo?.sessionId);
    await enqueueLinks({ selector: "li.next a" });
  },
});

await crawler.run(["https://quotes.toscrape.com/"]);
