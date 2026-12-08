#!/usr/bin/env python3
"""목회일정(구글 캘린더) 블록을 PC·모바일 홈페이지에 넣는다."""
import io
import json
import sys

CAL_ID = "9ff416c82779492bf50700081da7dce7813c9351668c2d3529ed6fef96018df3@group.calendar.google.com"

CSS_ANCHOR = """  .post-txt {
    flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    font-weight: 500;
  }
"""

CSS_ADD = """
  /* ===== 목사 일정 (구글 캘린더 연동) ===== */
  .cal-live {
    font-size: 9.5px; font-weight: 800; letter-spacing: .06em;
    color: #0b7a3b; background: #e6f6ec; border: 1px solid #bfe6cd;
    padding: 1px 5px; border-radius: 5px;
  }
  .cal-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }
  .cal-row { display: flex; gap: 9px; align-items: flex-start; }
  .cal-date {
    flex: 0 0 auto; width: 42px; padding: 3px 0 4px; border-radius: 9px; text-align: center;
    background: var(--surface-soft); border: 1px solid var(--line); line-height: 1.05; cursor: default;
  }
  .cal-date b { display: block; font-size: 13px; font-weight: 800; color: var(--ink); font-variant-numeric: tabular-nums; }
  .cal-date span { display: block; font-size: 9.5px; color: var(--ink-muted); }
  .cal-body { min-width: 0; flex: 1; display: flex; flex-direction: column; gap: 1px; }
  .cal-title { font-size: 13px; font-weight: 700; color: var(--ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .cal-meta { font-size: 11px; color: var(--ink-muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .cal-empty { font-size: 12px; color: var(--ink-muted); padding: 4px 0; }
  .cal-today .cal-date { background: rgba(37, 99, 235, .08); border-color: rgba(37, 99, 235, .35); }
  .cal-today .cal-date b { color: var(--brand); }
  .cal-list-lg { gap: 10px; }
  .cal-list-lg .cal-date { width: 54px; padding: 5px 0 6px; }
  .cal-list-lg .cal-date b { font-size: 15px; }
  .cal-list-lg .cal-title { font-size: 14.5px; }
  .cal-list-lg .cal-meta { font-size: 12px; }
  .cal-frame { width: 100%; height: min(70vh, 620px); border: 0; border-radius: 12px; background: #fff; display: block; }
"""

HOME_ANCHOR = """        <button class="card-foot" type="button" onclick="goTab('visit')">🙏 기도요청 · 새가족 안내 <span aria-hidden="true">›</span></button>
      </article>
"""

HOME_ADD = """
      <!-- 목사 일정 · 구글 캘린더 실시간 -->
      <article class="card" id="cal-card">
        <div class="card-head">
          <h2 class="card-title">목사 일정 <span class="cal-live">LIVE</span></h2>
          <button class="card-more" type="button" onclick="openCalFull()">전체 일정 ›</button>
        </div>
        <ul class="cal-list" id="cal-home"><li class="cal-empty">일정을 불러오는 중…</li></ul>
        <button class="card-foot" type="button" onclick="openCalFull()">📅 구글 캘린더에서 전체 보기 <span aria-hidden="true">›</span></button>
      </article>
"""

PANEL_ANCHOR = """    <!-- 12월 동역자 기도편지 -->
"""

PANEL_ADD = """    <!-- 목회일정 (구글 캘린더 '순천하늘향기교회 목회일정' 실시간) -->
    <div class="page-card" id="ministry-calendar">
      <div class="card-head" style="border-bottom: 0; padding-bottom: 0; margin-bottom: 4px;">
        <h2 class="page-title" style="margin: 0;">목회일정</h2>
        <button class="card-more" type="button" onclick="openCalFull()">구글 캘린더 크게 보기 ›</button>
      </div>
      <p class="page-sub" id="cal-updated">구글 캘린더 ‘순천하늘향기교회 목회일정’에서 불러온 다가오는 일정입니다.</p>
      <ul class="cal-list cal-list-lg" id="cal-panel"><li class="cal-empty">일정을 불러오는 중…</li></ul>
    </div>

"""

MODAL_ANCHOR = """  if (b && b.querySelector('.yt-embed')) { b.innerHTML = ''; b.classList.remove('rich'); }"""

MODAL_NEW = """  if (b && (b.querySelector('.yt-embed') || b.querySelector('.cal-frame'))) { b.innerHTML = ''; b.classList.remove('rich'); }"""

JS_ANCHOR = """/* 포스터·브로슈어 크게 보기 */"""

JS_TEMPLATE = """/* ===== 목사 일정 · 구글 캘린더 연동 =====
   공개 캘린더(schfch.kr/data/ministry-calendar.json)를 읽어 다가오는 일정을 보여준다.
   JSON 이 오래되었거나 없으면 아래 기본 일정으로 대신한다. */
var SF_CAL = {
  json: '__JSON__',
  id: '__CAL_ID__',
  homeCount: 4,
  panelCount: 10,
  /* 홈페이지가 캘린더를 읽지 못할 때 쓰는 기본 일정 (구글 캘린더와 같은 내용) */
  fallback: __FALLBACK__
};

var SF_CAL_WD = ['일', '월', '화', '수', '목', '금', '토'];

function sfCalParse(s) {
  if (!s) return null;
  if (s.length <= 10) {
    var p = s.split('-');
    return new Date(+p[0], +p[1] - 1, +p[2]);
  }
  var d = new Date(s);
  return isNaN(d.getTime()) ? null : d;
}

function sfCalPad(n) { return (n < 10 ? '0' : '') + n; }

function sfCalDay(d) { return d.getFullYear() + sfCalPad(d.getMonth() + 1) + sfCalPad(d.getDate()); }

function sfCalClock(d) {
  var h = d.getHours(), m = d.getMinutes();
  var ampm = h < 12 ? '오전' : '오후';
  var hh = h % 12; if (hh === 0) hh = 12;
  return ampm + ' ' + hh + ':' + sfCalPad(m);
}

function sfCalUpcoming(events) {
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  return (events || []).filter(function (e) {
    var end = sfCalParse(e.end || e.start);
    if (!end) return false;
    if (e.allDay) return end > today;            // 종일 일정은 끝 다음날까지
    return end.getTime() > now.getTime();
  });
}

function sfCalRow(e) {
  const st = sfCalParse(e.start), en = sfCalParse(e.end);
  if (!st) return '';
  const now = new Date();
  const isToday = sfCalDay(st) === sfCalDay(now);
  const dateTxt = (st.getMonth() + 1) + '.' + st.getDate();
  var meta = '';
  if (e.allDay) {
    meta = '종일';
    if (en && sfCalDay(en) - sfCalDay(st) > 1 || (en && (en - st) > 86400000 * 1.5)) {
      meta = (st.getMonth() + 1) + '.' + st.getDate() + ' ~ ' + (en.getMonth() + 1) + '.' + (en.getDate() - 1);
    }
  } else {
    meta = sfCalClock(st) + (en ? ' ~ ' + sfCalClock(en) : '');
  }
  if (e.location) meta += ' · ' + e.location;
  return '<li class="cal-row' + (isToday ? ' cal-today' : '') + '">'
    + '<span class="cal-date"><b>' + dateTxt + '</b><span>' + SF_CAL_WD[st.getDay()] + '</span></span>'
    + '<span class="cal-body"><span class="cal-title">' + sfCalEsc(e.title) + '</span>'
    + '<span class="cal-meta">' + sfCalEsc(meta) + '</span></span></li>';
}

function sfCalEsc(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function sfCalPaint(events, updated) {
  const up = sfCalUpcoming(events);
  const home = document.getElementById('cal-home');
  const panel = document.getElementById('cal-panel');
  const note = document.getElementById('cal-updated');
  if (home) {
    home.innerHTML = up.length ? up.slice(0, SF_CAL.homeCount).map(sfCalRow).join('')
      : '<li class="cal-empty">다가오는 일정이 없습니다.</li>';
  }
  if (panel) {
    panel.innerHTML = up.length ? up.map(sfCalRow).join('')
      : '<li class="cal-empty">다가오는 일정이 없습니다.</li>';
    panel.querySelectorAll('.cal-row').forEach(function (li) { li.style.cursor = 'pointer'; li.onclick = openCalFull; });
  }
  if (note) {
    note.textContent = updated
      ? '구글 캘린더 ‘순천하늘향기교회 목회일정’에서 불러온 일정입니다. (마지막 갱신 ' + updated + ')'
      : '구글 캘린더 ‘순천하늘향기교회 목회일정’에서 불러온 일정입니다.';
  }
}

function sfCalLoad() {
  sfCalPaint(SF_CAL.fallback, '');
  if (!window.fetch) return;
  fetch(SF_CAL.json, { cache: 'no-store' })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) {
      if (d && d.events && d.events.length) sfCalPaint(d.events, d.updated || '');
    })
    .catch(function () { /* 기본 일정 유지 */ });
}

function openCalFull() {
  const body = document.getElementById('modal-body');
  if (!body) return;
  document.getElementById('modal-title').textContent = '목사 일정 · 순천하늘향기교회 목회일정';
  body.classList.add('rich');
  const src = 'https://calendar.google.com/calendar/embed?src=' + encodeURIComponent(SF_CAL.id)
    + '&ctz=Asia%2FSeoul&hl=ko&mode=MONTH&showTitle=0&showPrint=0&showTabs=1&showCalendars=0&showTz=0';
  body.innerHTML = '<iframe class="cal-frame" src="' + src + '" title="순천하늘향기교회 목회일정 (구글 캘린더)" loading="lazy"></iframe>'
    + '<div class="yt-embed-actions"><a class="camp-btn solid" href="' + src + '" target="_blank" rel="noopener">새 창에서 크게 보기 ↗</a>'
    + '<button class="camp-btn solid" type="button" onclick="closeModal()">닫기</button></div>';
  document.getElementById('modal').classList.add('open');
}

document.addEventListener('DOMContentLoaded', sfCalLoad);

/* 포스터·브로슈어 크게 보기 */"""


def patch(path, json_path):
    src = io.open(path, encoding="utf-8").read()
    if "SF_CAL = {" in src:
        print(path, "already patched")
        return
    data = json.load(io.open("documents/sky-fragrance-site/data/ministry-calendar.json", encoding="utf-8"))
    fallback = json.dumps(data["events"], ensure_ascii=False, separators=(",", ":"))
    js = (JS_TEMPLATE.replace("__JSON__", json_path)
          .replace("__CAL_ID__", CAL_ID)
          .replace("__FALLBACK__", fallback))

    for anchor, add in ((CSS_ANCHOR, CSS_ANCHOR + CSS_ADD),
                        (HOME_ANCHOR, HOME_ANCHOR + HOME_ADD),
                        (PANEL_ANCHOR, PANEL_ADD + PANEL_ANCHOR),
                        (MODAL_ANCHOR, MODAL_NEW),
                        (JS_ANCHOR, js)):
        if src.count(anchor) != 1:
            sys.exit("%s: anchor count %d for %r" % (path, src.count(anchor), anchor[:50]))
        src = src.replace(anchor, add)

    io.open(path, "w", encoding="utf-8").write(src)
    print(path, "patched")


if __name__ == "__main__":
    patch("documents/sky-fragrance-site/index.html", "data/ministry-calendar.json")
    patch("documents/sky-fragrance-site/m/index.html", "../data/ministry-calendar.json")
