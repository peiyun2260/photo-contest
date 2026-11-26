"""產生活動結束後的靜態結果頁：public/index.html

資料來自 data/results.json，照片在 public/photos/（{id}.jpg 大圖、{id}_t.jpg 縮圖）。
用法：python3 scripts/build-results.py
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / 'data' / 'results.json').read_text())
photos = data['photos']
esc = html.escape


def img(p, thumb=True, alt=None, eager=False):
    src = f"photos/{p['id']}{'_t' if thumb else ''}.jpg?v=__BUILD__"
    loading = '' if eager else ' loading="lazy"'
    return (f'<img src="{src}" alt="{esc(alt or p["owner"] + " 拍的照片")}" '
            f'width="{p["w"]}" height="{p["h"]}"{loading} decoding="async">')


def open_btn(p, cls, inner):
    return (f'<button type="button" class="{cls}" data-open data-id="{p["id"]}" '
            f'data-name="{esc(p["owner"])}" data-votes="{p["votes"]}" '
            f'aria-label="看 {esc(p["owner"])} 的照片大圖">{inner}</button>')


def winner(p):
    return f'''
          <figure class="winner">
            {open_btn(p, "winner__open", img(p, thumb=False, alt=p["owner"] + " 拍的得獎照片", eager=True))}
            <figcaption><span class="winner__name">{esc(p["owner"])}</span><span class="winner__votes">{p["votes"]} 票</span></figcaption>
          </figure>'''


popular = [p for p in photos if p['popular']]
picks = [p for p in photos if p['pick']]


def tags(p):
    return ('<span class="tag">人氣獎</span> ' if p['popular'] else '') + \
           ('<span class="tag">我們ㄉPick</span> ' if p['pick'] else '')


wall = ''.join(f'''
          <figure class="shot">
            {open_btn(p, "shot__open", img(p) + f'<span class="shot__no" aria-hidden="true">{i:02d}</span>')}
            <figcaption><span class="shot__by">{tags(p)}{esc(p["owner"])}</span><span class="shot__votes">{p["votes"]} 票</span></figcaption>
          </figure>''' for i, p in enumerate(photos, 1))

page = f'''<!doctype html>
<html lang="zh-Hant-TW">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>登記日攝影大賽｜結果出來了</title>
  <meta name="description" content="2026/11/25 林藍夫婦登記日攝影大賽的得獎作品與全部投稿照片。">
  <meta name="theme-color" content="#e5c2c0">
  <meta name="color-scheme" content="light">
  <meta name="format-detection" content="telephone=no">
  <meta property="og:title" content="登記日攝影大賽｜結果出來了">
  <meta property="og:description" content="謝謝大家 11/25 幫我們記錄這一天，來看看得獎作品和全部照片。">
  <meta property="og:type" content="website">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E📷%3C/text%3E%3C/svg%3E">
  <link rel="preload" href="fonts/title-serif.woff2?v=__BUILD__" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="styles.css?v=__BUILD__">
</head>
<body>
  <a class="skip-link" href="#main">跳到主要內容</a>

  <header class="nav">
    <div class="nav__inner">
      <span class="nav__title">登記日攝影大賽</span>
      <span class="nav__phase">活動結束，謝謝大家</span>
    </div>
  </header>

  <main id="main">
    <section class="tile tile--blush hero" aria-labelledby="hero-title">
      <div class="wrap">
        <div class="finder">
          <span class="corners" aria-hidden="true"><i class="c c--tl"></i><i class="c c--tr"></i><i class="c c--bl"></i><i class="c c--br"></i></span>
          <p class="finder__top"><span class="finder__rec"><i aria-hidden="true"></i><span>結果出爐</span></span><span>2026.11.25 三</span></p>
          <h1 id="hero-title">我們結婚了！<br><span class="hero-title__sub">謝謝你們幫我們記錄</span></h1>
          <p class="hero__lead">結果出來了！</p>
          <div class="readout">
            <p><b>{data["participants"]}</b><span>人報名</span></p>
            <p><b>{len(photos)}</b><span>張照片</span></p>
            <p><b>{data["votes"]}</b><span>張選票</span></p>
          </div>
        </div>
        <div class="hero__actions"><a class="btn" href="#results">看得獎作品</a></div>
      </div>
    </section>

    <section class="tile" id="results" aria-labelledby="results-title">
      <div class="wrap">
        <h2 id="results-title">得獎作品</h2>
        <div class="award">
          <h3 class="award__title">人氣獎</h3>
          <p class="award__sub">{f"同票並列，{len(popular)} 張一起得獎。" if len(popular) > 1 else "大家投票選出來的。"}</p>
          <div class="award__list" data-gallery>{''.join(winner(p) for p in popular)}
          </div>
        </div>
        <div class="award">
          <h3 class="award__title">我們ㄉPick</h3>
          <p class="award__sub">我們會挑一張我們最喜歡的嘻嘻</p>
          <div class="award__list" data-gallery>{''.join(winner(p) for p in picks)}
          </div>
        </div>
        <h3>全部照片</h3>
        <div class="wall" data-gallery style="margin-top:0">{wall}
        </div>
      </div>
    </section>
  </main>

  <dialog class="lightbox" id="lightbox" aria-label="看大圖">
    <button type="button" class="chip-btn lightbox__close" data-lb="close" aria-label="關閉">
      <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    </button>
    <div class="lightbox__stage" id="lb-stage"><img id="lb-img" alt=""></div>
    <button type="button" class="chip-btn lightbox__nav lightbox__nav--prev" data-lb="prev" aria-label="上一張">
      <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>
    <button type="button" class="chip-btn lightbox__nav lightbox__nav--next" data-lb="next" aria-label="下一張">
      <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </button>
    <div class="lightbox__bar"><p class="lightbox__caption" id="lb-caption" aria-live="polite"></p></div>
  </dialog>

  <script src="results.js?v=__BUILD__" defer></script>
</body>
</html>
'''
(ROOT / 'public' / 'index.html').write_text(page)
print(f'public/index.html: {len(photos)} 張照片，人氣獎 {len(popular)}，我們ㄉPick {len(picks)}')
