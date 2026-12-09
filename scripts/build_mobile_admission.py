# -*- coding: utf-8 -*-
"""모집 페이지(/admission/)의 모바일 보기(/m/admission/)를 만든다.

이 사이트는 미디어쿼리만 쓰지 않고 `/m/` 에 별도 스킨을 두는 구조라,
모집 페이지도 PC판(admission/index.html)에서 아래 세 가지만 바꿔 모바일판을 만든다.

  1) <html lang="ko" data-view="mobile">  (모바일 스킨 표시)
  2) <meta name="robots" content="noindex, follow">  (PC판과 중복 색인 방지)
  3) 자산 경로 ../images/ → ../../images/  (/m/admission/ 은 한 단계 더 깊다)

그 밖의 모바일 전용 조정은 아래 MOBILE_CSS 로 덧붙인다.
내용을 고칠 때는 **PC판(admission/index.html)만 고치고 이 스크립트를 다시 돌리면** 된다.
  python3 scripts/build_mobile_admission.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "admission", "index.html")
OUT_DIR = os.path.join(ROOT, "m", "admission")
OUT = os.path.join(OUT_DIR, "index.html")

MOBILE_CSS = """
  /* ── 모바일 보기(/m/) 전용 조정 ── */
  html[data-view="mobile"] { scroll-padding-top: 104px; }
  html[data-view="mobile"] .hero { margin: 14px auto 0; border-radius: 20px; }
  html[data-view="mobile"] .hero-in { padding: 26px 18px 24px; }
  html[data-view="mobile"] .hero h1 { font-size: 29px; }
  html[data-view="mobile"] section { scroll-margin-top: 104px; }
  html[data-view="mobile"] .anchors { top: 57px; }
  html[data-view="mobile"] .anchors-inner { padding: 0 8px; }
  html[data-view="mobile"] .anchors a { padding: 11px 8px 10px; font-size: 11.5px; letter-spacing: -0.02em; }
  html[data-view="mobile"] .wrap { padding: 0 13px; }
  html[data-view="mobile"] .sec-head h2 { font-size: 20px; }
  html[data-view="mobile"] .card { padding: 20px 15px; }
  html[data-view="mobile"] .steps { gap: 8px; }
  html[data-view="mobile"] .step { padding: 14px 14px 13px; }
  html[data-view="mobile"] .seg span { padding: 10px 12px; font-size: 13px; }
  html[data-view="mobile"] .hero-facts b { font-size: 14px; }
  html[data-view="mobile"] .grad .yr { width: 52px; height: 52px; }
  html[data-view="mobile"] .sticky-cta { padding-left: 12px; padding-right: 12px; }
  html[data-view="mobile"] .sticky-cta a.go { padding: 13px 18px; font-size: 14px; }
  /* 모집 요강: 값이 길어(모집 인원·입학설명회) 좌우 배치로는 줄바꿈이 어색하다 → 좁은 폭에서는 위아래로 */
  @media (max-width: 430px) {
    html[data-view="mobile"] .open-list div { flex-direction: column; align-items: flex-start; gap: 3px; }
    html[data-view="mobile"] .open-list dd { text-align: left; }
  }
  @media (max-width: 400px) {
    html[data-view="mobile"] .hero h1 { font-size: 26px; }
  }
"""


def main():
    h = open(SRC, encoding="utf-8").read()
    assert '<html lang="ko">' in h, "PC판 <html> 태그를 찾지 못했습니다"
    h = h.replace('<html lang="ko">', '<html lang="ko" data-view="mobile">', 1)
    h = h.replace('<meta name="viewport"',
                  '<meta name="robots" content="noindex, follow">\n<meta name="viewport"', 1)
    h = h.replace('../images/', '../../images/')
    assert "</style>" in h
    h = h.replace('</style>', MOBILE_CSS + '</style>', 1)

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(h)
    print("written:", os.path.relpath(OUT, ROOT), os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
