#!/usr/bin/env python3
"""미니앱(외부 네트워크 차단 환경)에 목회일정 기본 목록을 넣는다. 캘린더는 새 창에서 연다."""
import io
import json
import sys

sys.path.insert(0, "documents/sky-fragrance-site/scripts")
import patch_calendar_block as P  # noqa: E402

PATH = "mini-apps/sky-fragrance-church/index.html"

MINI_JS = P.JS_TEMPLATE.replace("__JSON__", "").replace("__CAL_ID__", P.CAL_ID)


def main():
    src = io.open(PATH, encoding="utf-8").read()
    if "SF_CAL = {" in src:
        print("already patched")
        return
    data = json.load(io.open("documents/sky-fragrance-site/data/ministry-calendar.json", encoding="utf-8"))
    js = (MINI_JS.replace("__FALLBACK__", json.dumps(data["events"], ensure_ascii=False, separators=(",", ":")))
          .replace("""function sfCalLoad() {
  sfCalPaint(SF_CAL.fallback, '');
  if (!window.fetch) return;""", """function sfCalLoad() {
  sfCalPaint(SF_CAL.fallback, '');
  if (!SF_CAL.json || !window.fetch) return;""")
          .replace("""  const body = document.getElementById('modal-body');
  if (!body) return;
  document.getElementById('modal-title').textContent = '목사 일정 · 순천하늘향기교회 목회일정';
  body.classList.add('rich');
  const src = 'https://calendar.google.com/calendar/embed?src=' + encodeURIComponent(SF_CAL.id)
    + '&ctz=Asia%2FSeoul&hl=ko&mode=MONTH&showTitle=0&showPrint=0&showTabs=1&showCalendars=0&showTz=0';
  body.innerHTML = '<iframe class="cal-frame" src="' + src + '" title="순천하늘향기교회 목회일정 (구글 캘린더)" loading="lazy"></iframe>'
    + '<div class="yt-embed-actions"><a class="camp-btn solid" href="' + src + '" target="_blank" rel="noopener">새 창에서 크게 보기 ↗</a>'
    + '<button class="camp-btn solid" type="button" onclick="closeModal()">닫기</button></div>';
  document.getElementById('modal').classList.add('open');""",
                    """  /* 미니앱은 외부 네트워크가 막혀 있어 구글 캘린더를 새 창(브라우저)에서 연다. */
  const src = 'https://calendar.google.com/calendar/embed?src=' + encodeURIComponent(SF_CAL.id)
    + '&ctz=Asia%2FSeoul&hl=ko&mode=MONTH&showTitle=0&showPrint=0&showTabs=1&showCalendars=0&showTz=0';
  window.open(src, '_blank', 'noopener');"""))

    for anchor, add in ((P.CSS_ANCHOR, P.CSS_ANCHOR + P.CSS_ADD),
                        (P.HOME_ANCHOR, P.HOME_ANCHOR + P.HOME_ADD),
                        (P.PANEL_ANCHOR, P.PANEL_ADD + P.PANEL_ANCHOR),
                        (P.JS_ANCHOR, js)):
        if src.count(anchor) != 1:
            sys.exit("anchor count %d for %r" % (src.count(anchor), anchor[:50]))
        src = src.replace(anchor, add)
    io.open(PATH, "w", encoding="utf-8").write(src)
    print(PATH, "patched")


if __name__ == "__main__":
    main()
