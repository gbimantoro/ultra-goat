# Google Trends API without login (as of 2026-08)

Verified working flow. All calls GET with URL-encoded `req` JSON param, `hl=id&tz=-420`.

## Warmup (REQUIRED)
```python
opener.open('https://trends.google.com/trends/?geo=ID&hl=id')  # sets NID cookie
```
Without the NID cookie the API returns 400.

## Explore (one keyword per call is safest)
`https://trends.google.com/trends/api/explore?hl=id&tz=-420&req=<quote(json)>`
```json
{"comparisonItem":[{"keyword":"panggil dokter ke rumah","geo":"ID","time":"today 12-m"}],"category":0,"property":""}
```

Gotchas (all hit in practice):
- **Max 5 comparisonItems.** 8 → HTTP 400.
- **The explore response no longer embeds series data.** Widgets carry only `token` + `request`. Data comes from separate widgetdata calls (below).
- `widgetdata/timeseries` now **404s** — use `widgetdata/multiline` (same shape, works).
- **Single-keyword explores normalize each term to its own peak=100** → averages are NOT comparable across separate calls. For cross-term comparison, explore in chunks of ≤5 and read `timelineData[].value[i]` per keyword index — all terms share one scale.
- 429 Too Many Requests on burst calls → back off 20-45s, retry, keep 1.5-6s gaps.

## Widgetdata calls (token required)
```
/trends/api/widgetdata/multiline?hl=id&tz=-420&req=<widget.request>&token=<widget.token>
/trends/api/widgetdata/relatedgeographies?hl=id&tz=-420&req=<geo_widget.request>&token=<geo_widget.token>
/trends/api/widgetdata/relatedqueries?hl=id&tz=-420&req=<rq_widget.request>&token=<rq_widget.token>
```
Pass the widget's OWN `request` verbatim (it already contains time/resolution/comparisonItem).

- multiline → `default.timelineData[]` with `value` = list, one entry per keyword.
- relatedgeographies → `default.geoMapData[]` with `geoName`/`value` (province interest).
- relatedqueries → `default.rankedList[0].rankedKeyword[]` with `query`/`value`.

## Read the numbers right
- avg of the weekly values over 12m = stable relative demand; peak shows spikey long-tail behavior (homecare terms average low but peak high — still worth pages).
- Interest index is relative to the hottest term/week in the comparison = 100. No absolute volumes, ever — label output "relative interest", never "volume".
