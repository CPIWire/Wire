# CPI Wire: edition runbook

CPI Wire is the twice-weekly (Monday & Thursday) Caribbean property intelligence edition from
Caribbean Property Investing (CPI). Owner: Anselm. Goal: be the Caribbean's authoritative source of
*actionable* real estate intelligence, not a news aggregator.

Live site: https://cpiwire.github.io/Wire/ (embedded at caribbeanpropertyinvesting.com/wire via embed.html)
Instagram: @caribbeanpropertyinvesting (Windsor.ai connector `instagram`, account id 17841412710010648)

## Producing an edition
0. If `editions/DATE.json` already exists for today, do not research a new one. If its status is
   "pending_approval", send it to Anselm for approval (step 4); if "published" and it has no "instagram_media_id", post it to Instagram (step 6); if it has one, do nothing.
1. **Research** (WebSearch, mode extended): Caribbean property news from the last 4–7 days. Priorities:
   Saint Lucia first, then OECS/CBI policy, rates & financing, development, housing, market data.
   Never repeat a story from an earlier edition (check editions/*.json). Verify every figure in the source.
2. **Write** `editions/YYYY-MM-DD.json` (copy the schema of the latest file): 1 lead + 6 stories.
   - head: max ~65 chars, title case. body: 2 sentences, facts only, max ~330 chars (lead ~300).
   - take ("CPI Take"): 1–2 sentences on what it means for an investor. Concrete, not hype.
   - wire_number: one hard figure from this edition with a one-line explanation.
   - cat: POLICY | MARKET | DEVELOPMENT | HOUSING | BANKING | TENANTS. flag: ISO code in assets/flags or CARICOM for regional.
   - src: "Publication, Mon D". url: the article. status: "pending_approval".
   - caption: Instagram caption (≤2,000 chars), ends with hashtags.
3. **Render**: `python3 -I tools/build_tiles.py editions/DATE.json` (fails if text overflows: shorten and rerun).
   Then `python3 -I tools/build_site.py --preview DATE`. Look at 00_lead.jpg and one story tile.
4. **Approval gate**: until `approval_mode` in config.json is "auto", do NOT post. Commit & push the
   edition and tiles (status pending_approval), send Anselm the review link https://cpiwire.github.io/Wire/preview.html (tiles are viewable there and at tiles/DATE/) plus the caption, and stop. Do not attach files.
   When he approves: set status "published", rebuild site, push, then post to Instagram.
5. **Publish**: set status "published", run build_site.py, `git add -A && git commit && git push`.
   Wait until https://cpiwire.github.io/Wire/tiles/DATE/00_lead.jpg returns 200 (Pages deploy ~1–2 min).
6. **Instagram**: Windsor `execute_action` instagram `create_carousel_post` on account 17841412710010648 with
   image_urls = the edition's tiles in order (https://cpiwire.github.io/Wire/tiles/DATE/NN_*.jpg, max 10),
   caption = edition caption. Do not set is_ai_generated unless Anselm asks.
   Then save the returned media id as "instagram_media_id" in the edition JSON, commit and push, so it is never posted twice.
7. **Report**: send Anselm a short summary: lead headline, site link, Instagram post result.

## Brand rules
- Website: CPI palette only: navy #152430, sky blue #4CA3D9, steel teal #2D7C97, lime #C7DB2E. Poppins headings, Lato body. No other colours.
- Tiles: keep the existing tile format exactly (tools/build_tiles.py). Do not redesign.
- Never fabricate stories, numbers or quotes. If fewer than 6 solid stories exist, publish fewer.
