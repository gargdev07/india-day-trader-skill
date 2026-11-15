# News source audit

Only sources that are openly published for automated reading are used. Nothing logs in, sends cookies, or calls a
website's internal API. No provider was paid for and no subscription was taken.

## In use

| source | URL | kind | licence / terms (summary) | rate kept | mandatory | history available |
| --- | --- | --- | --- | --- | --- | --- |
| NSE corporate announcements | `nsearchives.nseindia.com/content/RSS/Online_announcements.xml` | public RSS | NSE data, personal use. Redistribution needs NSE's licence. | 60 s minimum between polls; stale after 30 min | yes | latest items only |
| NSE board meetings | `nsearchives.nseindia.com/content/RSS/Board_Meetings.xml` | public RSS | same as above | 15 min | no | latest items only |
| RBI press releases | `www.rbi.org.in/pressreleases_rss.xml` | public RSS | government content; attribute RBI | 10 min | no | about 10 latest items |
| SEBI updates | `www.sebi.gov.in/sebirss.xml` | public RSS | government content; attribute SEBI | 10 min | no | latest items only |

Every request sends the same two headers:

* User-Agent `india-quant-news/1.0 (personal research; low rate)`;
* `Accept: */*`. RBI answered HTTP 406 to a narrower Accept header.

HTTP 429 doubles the source's interval on our side, up to 1 h.

## Supported but not configured

* `PublisherRSS`: any financial publisher's public headline feed, headlines and links only. No article text is stored.
* It is off by default. A publisher's RSS terms usually allow personal, non-commercial reading. Each publisher's terms
  must be read before one is added to `config/news/news.json`.

## Excluded

| source | reason |
| --- | --- |
| NSE website JSON API (`www.nseindia.com/api/...`) | It is not a published feed: it needs a browser cookie session. The action classifier refused it as unauthorised access, and NSE's terms do not cover automated use. It was not used. |
| Scraping any website's HTML | Not covered by the sites' terms. Not used. |
| Paid historical news: NSE Data and Analytics (corporate announcements archive), CMIE Prowess, LSEG / Refinitiv, Bloomberg, Dow Jones Factiva, RavenPack | Licensed and paid. Each needs the user's approval to purchase (directive: no purchase without approval). These are the only route to a historical news-aware backtest. |
| Social media | No reliable, licensed, time-stamped feed. Too noisy for a risk control. |

## Historical archive (research only, batch 3)

| source | result of the check (16 Nov 2026) | used |
| --- | --- | --- |
| RBI website archive | RBI's firewall answers even `robots.txt` with "You are not authorized to view this page" for a non-browser client | no. Its block is respected. |
| SEBI website archive (`/sebiweb/ajax/home/getnewslistinfo.jsp`, the listing behind its public pages) | `robots.txt` allows crawling, but the listing request was answered "Unauthorized Activity Has Been Detected" | no. Stopped at the first refusal; not retried, and the block was not worked around. |
| NSE and BSE announcement archives | behind internal website APIs (cookie sessions) | no |
| **GDELT 1.0 daily GKG** (`data.gdeltproject.org/gkg/`) | open data, free for any use with attribution; one zip per day, about 40 MB, 2013 onwards | **yes**. Filtered to Indian outlets, India-located articles and NSE-listed companies (`india_quant/news/history_gdelt.py`, `docs/completion/NEWS_ARCHIVE_PROVENANCE.md`). |
| GDELT 2.0 GKG, 15-minute files | open data, about 5 MB per 15 minutes (about 900 GB for 2020 to 2025): too large to stream here | no. The cheaper route is Google BigQuery, which needs the user's Google Cloud account. |

## Reference data

| file | purpose |
| --- | --- |
| `../news_store/reference/EQUITY_L.csv` | Company names for entity resolution. It is NSE's public list of every listed equity, from the `nsearchives` archive, 186,131 bytes, fetched 16 Nov 2026. |
| qdata `ind_nifty500list_*.csv` | Industry, ISIN and index membership. Read only; qdata is not modified. |
| the Kotak scrip master of a recorded day | ISIN and symbol cross-check, when one exists |

## Timestamps

| source | time field | conversion |
| --- | --- | --- |
| NSE | `pubDate` as `16-Nov-2026 00:38:35`, IST with no zone | read as IST |
| RBI | RFC 822, `+0530` | converted to IST |
| SEBI | RFC 822, or `15 Nov 2026 22:00:06` | converted to IST |

A missing or unparseable time is kept as `published_at = null`, with `time_verified: false` in provenance. The event's first-seen time is always this process's own clock. Only first-seen times are used by the gate, so the gate never relies on a publisher's clock for look-ahead safety.
