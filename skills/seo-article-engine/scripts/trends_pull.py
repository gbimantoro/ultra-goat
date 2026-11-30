#!/usr/bin/env python3
"""Google Trends demand pull without login (geo-scoped, 12m).
Usage: python3 trends_pull.py 'keyword one' 'keyword two' [--geo ID] [--regions] [--related]
Output: shared-scale avg/peak interest per keyword (chunks of <=5), optionally top regions and related queries.
"""
import json, sys, time, urllib.request, urllib.parse, http.cookiejar

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36'
CJ = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
opener.addheaders = [('User-Agent', UA)]

GEO = 'ID'
SHOW_REGIONS = '--regions' in sys.argv
SHOW_RELATED = '--related' in sys.argv
if '--geo' in sys.argv:
    GEO = sys.argv[sys.argv.index('--geo') + 1]
KW = [a for a in sys.argv[1:] if not a.startswith('--')]


def get(url, tries=4):
    for attempt in range(tries):
        try:
            r = urllib.request.Request(url); r.add_header('User-Agent', UA)
            with opener.open(r, timeout=30) as resp:
                raw = resp.read().decode('utf-8', 'replace')
            return json.loads(raw[raw.index('{'):])
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < tries - 1:
                time.sleep(20 + attempt * 15); continue
            return {'error': f'HTTP {e.code}'}
        except Exception as e:
            if attempt == tries - 1: return {'error': str(e)}
            time.sleep(8)


def explore_chunk(kws):
    payload = {'comparisonItem': [{'keyword': k, 'geo': GEO, 'time': 'today 12-m'} for k in kws],
               'category': 0, 'property': ''}
    req = urllib.parse.quote(json.dumps(payload, separators=(',', ':')))
    return get(f'https://trends.google.com/trends/api/explore?hl=id&tz=-420&req={req}')


def widgetdata(ep, wreq, token):
    data_req = urllib.parse.quote(json.dumps(wreq, separators=(',', ':')))
    return get(f'https://trends.google.com/trends/api/widgetdata/{ep}?hl=id&tz=-420&req={data_req}&token={token}')


# warmup cookie (required, else 400)
opener.open('https://trends.google.com/trends/?geo=' + GEO + '&hl=id', timeout=25).read()

results = {}
for i in range(0, len(KW), 5):
    chunk = KW[i:i + 5]
    res = explore_chunk(chunk)
    if 'error' in res:
        print('chunk error:', chunk, res['error']); time.sleep(25); continue
    for w in res.get('widgets', []):
        if w.get('id') != 'TIMESERIES':
            continue
        d = widgetdata('multiline', w['request'], w['token'])
        tl = d.get('default', {}).get('timelineData', [])
        if not tl:
            print('no timeline', chunk[0]); break
        for j, kw in enumerate(chunk):
            vals = [p['value'][j] for p in tl if isinstance(p['value'], list) and len(p['value']) > j]
            ints = [v for v in vals if isinstance(v, int)]
            if ints:
                results[kw] = {'avg': round(sum(ints) / len(ints), 1), 'peak': max(ints)}
        time.sleep(3)
    time.sleep(3)

print('=== shared-scale avg interest (0-100, geo=%s, 12m) ===' % GEO)
for k, v in sorted(results.items(), key=lambda x: -x[1]['avg']):
    print(f"  {v['avg']:>6} | peak {v['peak']:>4} | {k}")

if SHOW_REGIONS or SHOW_RELATED:
    for kw in KW:
        res = explore_chunk([kw])
        if 'error' in res:
            continue
        for w in res.get('widgets', []):
            try:
                if SHOW_REGIONS and w.get('id') == 'GEO_MAP':
                    d = widgetdata('relatedgeographies', w['request'], w['token'])
                    gmd = d.get('default', {}).get('geoMapData', []) or []
                    print(kw, 'regions:', ', '.join(f'{x["geoName"]}:{x.get("value", 0)}' for x in gmd[:6]))
                if SHOW_RELATED and w.get('id') == 'RELATED_QUERIES':
                    d = widgetdata('relatedqueries', w['request'], w['token'])
                    rq = d.get('default', {}).get('rankedList', [{}])[0].get('rankedKeyword', [])
                    print(kw, 'related:', ' | '.join(f'{x["query"]}({x.get("value", "")})' for x in rq[:6]))
            except Exception:
                pass
        time.sleep(2)
