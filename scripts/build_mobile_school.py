# -*- coding: utf-8 -*-
"""학교 홈페이지(/school/)의 모바일 보기(/m/school/)를 만든다.

이 사이트는 미디어쿼리만 쓰지 않고 `/m/` 에 별도 스킨을 두는 구조라,
학교 홈페이지도 PC판(school/index.html)에서 아래 네 가지만 바꿔 모바일판을 만든다.

  1) <html lang="ko" data-view="mobile">  (모바일 스킨 표시)
  2) <meta name="robots" content="noindex, follow">  (PC판과 중복 색인 방지)
  3) 자산 경로 ../images/ → ../../images/ , ../support/ → ../../support/
  4) 정규(canonical)·og:url 을 /m/school/ 로

그 밖의 모바일 전용 조정은 아래 MOBILE_CSS 로 덧붙인다.
내용을 고칠 때는 **PC판(school/index.html)만 고치고 이 스크립트를 다시 돌리면** 된다.
  python3 scripts/build_mobile_school.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "school", "index.html")
OUT_DIR = os.path.join(ROOT, "m", "school")
OUT = os.path.join(OUT_DIR, "index.html")

MOBILE_CSS = """
  /* ── 모바일 보기(/m/) 전용 조정 ── */
  html[data-view="mobile"] { scroll-padding-top: 104px; }
  html[data-view="mobile"] .hero { margin: 12px auto 0; border-radius: 20px; }
  html[data-view="mobile"] .hero-in { padding: 26px 18px 20px; }
  html[data-view="mobile"] .hero-wordmark { height: 46px; }
  html[data-view="mobile"] .hero h1 { font-size: 28px; }
  html[data-view="mobile"] .hero .sub { font-size: 13.5px; }
  html[data-view="mobile"] .hero-ribbon { font-size: 9.5px; letter-spacing: 0; padding: 6px 10px; border-radius: 12px; line-height: 1.4; }
  html[data-view="mobile"] .hero-trees { opacity: 0.95; }
  html[data-view="mobile"] .hero-facts { grid-template-columns: 1fr 1fr; }
  html[data-view="mobile"] .hero-facts b { font-size: 13.5px; }
  html[data-view="mobile"] section { scroll-margin-top: 104px; }
  html[data-view="mobile"] .mainnav { top: 53px; }
  html[data-view="mobile"] .mainnav-inner { padding: 0 6px; }
  html[data-view="mobile"] .mainnav a { padding: 11px 9px 10px; font-size: 12px; letter-spacing: -0.02em; }
  html[data-view="mobile"] .wrap { padding: 0 13px; }
  html[data-view="mobile"] .sec-head h2 { font-size: 20px; }
  html[data-view="mobile"] .card { padding: 20px 15px; }
  html[data-view="mobile"] .about-lead { font-size: 14.5px; }
  html[data-view="mobile"] .philosophy { padding: 17px 16px; }
  html[data-view="mobile"] .philosophy p { font-size: 13.5px; }
  html[data-view="mobile"] .clean { padding: 13px 10px 12px; }
  html[data-view="mobile"] .clean b.letter { font-size: 25px; }
  html[data-view="mobile"] .clean span { font-size: 11px; }
  html[data-view="mobile"] .step { padding: 14px 13px 13px; }
  html[data-view="mobile"] .notice-band { padding: 17px 16px; }
  html[data-view="mobile"] .notice-band b { font-size: 17px; }
  html[data-view="mobile"] .notice-band a { width: 100%; text-align: center; }
  html[data-view="mobile"] .greet-body p { font-size: 13.5px; }
  html[data-view="mobile"] .btn { padding: 13px 18px; font-size: 14px; }
  html[data-view="mobile"] .quote b { font-size: 15.5px; }
  html[data-view="mobile"] dl.open-list div { flex-direction: column; gap: 2px; }
  html[data-view="mobile"] dl.open-list dt { flex: none; }
"""


def main():
    h = open(SRC, encoding="utf-8").read()
    assert '<html lang="ko">' in h, "PC판 <html> 태그를 찾지 못했습니다"
    h = h.replace('<html lang="ko">', '<html lang="ko" data-view="mobile">', 1)
    h = h.replace('<meta name="viewport"',
                  '<meta name="robots" content="noindex, follow">\n<meta name="viewport"', 1)
    h = h.replace('<link rel="canonical" href="https://schfch.kr/school/">',
                  '<link rel="canonical" href="https://schfch.kr/m/school/">', 1)
    h = h.replace('<meta property="og:url" content="https://schfch.kr/school/">',
                  '<meta property="og:url" content="https://schfch.kr/m/school/">', 1)
    h = h.replace('../images/', '../../images/')
    h = h.replace('../support/', '../../support/')
    assert "</style>" in h
    h = h.replace('</style>', MOBILE_CSS + '</style>', 1)

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(h)
    print("written:", os.path.relpath(OUT, ROOT), os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
