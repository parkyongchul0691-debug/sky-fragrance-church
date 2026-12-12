# -*- coding: utf-8 -*-
"""「금주의 책 소개」 코너를 PC(index.html)·모바일(m/index.html)·미니앱 세 곳에 넣는다.

책 내용은 documents/sky-fragrance-site/data/books.json 한 곳에만 둔다.
  · PC·모바일  : 페이지가 fetch('data/books.json')로 읽어 그린다.
  · 미니앱     : 네트워크가 막혀 있어 같은 JSON을 페이지 안에 그대로 심는다.

새 책을 추가할 때는 data/books.json 의 books 배열 맨 앞에 넣고 이 스크립트를 다시 돌린다.
  python3 scripts/patch_book_corner.py
이미 들어가 있으면(마커 발견) 건너뛴다. 다시 넣으려면 --force.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "books.json")
MARK = "<!-- 금주의 책 소개"

TARGETS = [
    # (파일, 자산 경로 접두어, JSON 내장 여부)
    (os.path.join(ROOT, "index.html"), "", False),
    (os.path.join(ROOT, "m", "index.html"), "../", False),
    (os.path.join(os.path.dirname(os.path.dirname(ROOT)), "mini-apps", "sky-fragrance-church-inline", "index.html"), "", True),
]

CSS = """
  /* ===== 금주의 책 소개 (data/books.json) ===== */
  .bk-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 13px; }
  .bk-head-l { display: flex; align-items: center; gap: 10px; min-width: 0; }
  .bk-ico { font-size: 19px; line-height: 1; }
  .bk-h2 { margin: 0; font-size: 19px; letter-spacing: -0.01em; }
  .bk-sub { margin: 2px 0 0; font-size: 12.5px; color: var(--ink-muted); }
  .bk-issue { flex: none; font-size: 11.5px; font-weight: 800; color: var(--accent); background: var(--accent-soft); border: 1px solid rgba(184, 123, 61, 0.28); border-radius: 999px; padding: 4px 10px; }
  .bk-hero { display: grid; grid-template-columns: 152px minmax(0, 1fr); gap: 20px; align-items: start; }
  .bk-cover { position: relative; aspect-ratio: 3 / 4.15; border-radius: 3px 9px 9px 3px; padding: 16px 13px 13px 21px; color: #f4ecd9; background: linear-gradient(155deg, #2a4b3b 0%, #1b3a2d 52%, #102520 100%); box-shadow: 0 10px 22px rgba(20, 35, 28, 0.26); display: flex; flex-direction: column; overflow: hidden; }
  .bk-cover::before { content: ""; position: absolute; left: 9px; top: 0; bottom: 0; width: 1px; background: linear-gradient(180deg, transparent, rgba(214, 183, 122, 0.6), transparent); }
  .bk-cover::after { content: ""; position: absolute; inset: 4px 4px 4px 6px; border: 1px solid rgba(214, 183, 122, 0.22); border-radius: 2px 8px 8px 2px; pointer-events: none; }
  .bk-cover-no { font-size: 9px; font-weight: 700; letter-spacing: 0.22em; color: rgba(244, 236, 217, 0.6); }
  .bk-cover-title { margin-top: auto; font-family: "Nanum Myeongjo", "Hahmlet", Georgia, serif; font-size: 21px; line-height: 1.32; letter-spacing: 0.02em; word-break: keep-all; }
  .bk-cover-rule { display: block; width: 26px; height: 1px; background: rgba(214, 183, 122, 0.75); margin: 10px 0 8px; }
  .bk-cover-sub { font-size: 9.5px; line-height: 1.5; letter-spacing: -0.01em; color: rgba(244, 236, 217, 0.78); }
  .bk-cover-foot { margin-top: 12px; padding-top: 8px; border-top: 1px solid rgba(214, 183, 122, 0.28); font-size: 8.5px; line-height: 1.55; letter-spacing: -0.01em; color: rgba(244, 236, 217, 0.62); }
  .bk-cover-foot b { display: block; font-size: 9.5px; font-weight: 700; color: rgba(244, 236, 217, 0.86); }
  .bk-body { min-width: 0; }
  .bk-title { margin: 0; font-family: "Nanum Myeongjo", "Hahmlet", Georgia, serif; font-size: 25px; line-height: 1.3; letter-spacing: -0.01em; }
  .bk-subtitle { margin: 6px 0 0; font-size: 13px; line-height: 1.6; color: var(--ink-muted); }
  .bk-tagline { margin: 13px 0 0; font-size: 15px; font-weight: 800; line-height: 1.5; letter-spacing: -0.015em; color: var(--brand); }
  .bk-themes { display: flex; flex-wrap: wrap; gap: 6px; margin: 11px 0 0; }
  .bk-theme { font-size: 11px; font-weight: 700; color: var(--brand); background: var(--brand-soft); border-radius: 999px; padding: 4px 10px; }
  .bk-meta { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 3px 10px; margin: 13px 0 0; font-size: 12px; line-height: 1.55; color: var(--ink-muted); }
  .bk-meta dt { color: var(--ink-faint); font-weight: 700; }
  .bk-meta dd { margin: 0; }
  .bk-lead { margin: 18px 0 0; padding: 14px 15px; border-radius: 12px; background: var(--surface-soft); border: 1px solid var(--line); font-size: 13.5px; line-height: 1.75; color: var(--ink); }
  .bk-sec { margin-top: 20px; }
  .bk-sec-h { display: flex; align-items: center; gap: 8px; margin: 0 0 9px; font-size: 14px; letter-spacing: -0.01em; }
  .bk-sec-h::before { content: ""; width: 3px; height: 13px; border-radius: 2px; background: var(--accent); }
  .bk-ssub { margin: 13px 0 5px; font-size: 13.5px; letter-spacing: -0.01em; }
  .bk-ssub:first-of-type { margin-top: 0; }
  .bk-p { margin: 0; font-size: 13.5px; line-height: 1.75; color: var(--ink-muted); }
  .bk-oneline { margin: 0 0 14px; padding: 11px 13px; border-radius: 11px; background: var(--brand-soft); font-size: 13.5px; font-weight: 700; line-height: 1.65; color: var(--brand-deep); }
  .bk-quotes { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
  .bk-quote { margin: 0; padding: 10px 13px; border-left: 3px solid rgba(184, 123, 61, 0.5); background: var(--accent-soft); border-radius: 0 10px 10px 0; font-size: 13px; line-height: 1.68; color: var(--ink); }
  .bk-quote span { display: block; margin-top: 3px; font-size: 11px; font-weight: 700; color: var(--ink-faint); }
  .bk-chaps { list-style: none; margin: 0; padding: 0; border-top: 1px solid var(--line); }
  .bk-chap { display: grid; grid-template-columns: 54px minmax(0, 1fr); gap: 2px 8px; padding: 9px 2px; border-bottom: 1px solid var(--line); }
  .bk-chap-n { padding-top: 1px; font-size: 11px; font-weight: 800; color: var(--accent); }
  .bk-chap-b { min-width: 0; }
  .bk-chap-t { display: flex; align-items: baseline; gap: 7px; flex-wrap: wrap; font-size: 13px; font-weight: 800; }
  .bk-chap-p { font-size: 10.5px; font-weight: 700; color: var(--ink-faint); }
  .bk-chap-l { margin: 2px 0 0; font-size: 12.5px; line-height: 1.6; color: var(--ink-muted); }
  .bk-qs { list-style: none; margin: 0; padding: 0; counter-reset: bkq; display: grid; gap: 9px; }
  .bk-q { position: relative; counter-increment: bkq; margin: 0; padding: 13px 14px 13px 45px; border-radius: 12px; background: var(--surface-soft); border: 1px solid var(--line); font-size: 13.5px; line-height: 1.72; color: var(--ink); }
  .bk-q::before { content: counter(bkq); position: absolute; left: 13px; top: 12px; width: 22px; height: 22px; border-radius: 50%; background: var(--brand); color: #fff; font-size: 12px; font-weight: 800; line-height: 22px; text-align: center; }
  .bk-src { margin: 16px 0 0; font-size: 11.5px; line-height: 1.6; color: var(--ink-faint); }
  .bk-arch { margin-top: 18px; padding-top: 14px; border-top: 1px dashed var(--line); }
  .bk-arch summary { display: flex; align-items: center; gap: 6px; cursor: pointer; list-style: none; font-size: 13px; font-weight: 800; color: var(--brand); }
  .bk-arch summary::-webkit-details-marker { display: none; }
  .bk-arch summary::after { content: "▾"; font-size: 10px; color: var(--ink-faint); }
  .bk-arch[open] summary::after { content: "▴"; }
  .bk-arch-list { list-style: none; margin: 10px 0 0; padding: 0; display: grid; gap: 6px; }
  .bk-arch-item { display: flex; align-items: baseline; gap: 7px; flex-wrap: wrap; padding: 9px 11px; border-radius: 10px; background: var(--surface-soft); border: 1px solid var(--line); font-size: 12.5px; }
  .bk-arch-no { font-size: 11px; font-weight: 800; color: var(--accent); }
  .bk-arch-t { font-weight: 800; }
  .bk-arch-d, .bk-arch-a { font-size: 11.5px; color: var(--ink-faint); }
  .bk-arch-note, .bk-empty { margin: 8px 0 0; font-size: 12.5px; line-height: 1.6; color: var(--ink-muted); }
  /* 홈 카드 */
  #bk-home-body { flex: 1 1 auto; display: flex; flex-direction: column; }
  .bh-qs-h { margin: 14px 0 6px; font-size: 11.5px; font-weight: 800; color: var(--accent); }
  .bh-qs { list-style: none; margin: 0; padding: 0; counter-reset: bhq; display: grid; gap: 7px; font-size: 12px; line-height: 1.58; color: var(--ink-muted); }
  .bh-qs li { position: relative; counter-increment: bhq; padding-left: 19px; }
  .bh-qs li::before { content: counter(bhq); position: absolute; left: 0; top: 1px; width: 14px; height: 14px; border-radius: 50%; background: var(--brand-soft); color: var(--brand); font-size: 9px; font-weight: 800; line-height: 14px; text-align: center; }
  .bh-row { display: grid; grid-template-columns: 86px minmax(0, 1fr); gap: 14px; align-items: start; width: 100%; }
  .bh-cover { position: relative; aspect-ratio: 3 / 4.15; border-radius: 2px 7px 7px 2px; padding: 9px 7px 8px 12px; color: #f4ecd9; background: linear-gradient(155deg, #2a4b3b 0%, #1b3a2d 52%, #102520 100%); box-shadow: 0 6px 14px rgba(20, 35, 28, 0.22); display: flex; flex-direction: column; overflow: hidden; }
  .bh-cover i { font-style: normal; font-size: 6.5px; letter-spacing: 0.18em; color: rgba(244, 236, 217, 0.58); }
  .bh-cover span { margin-top: auto; font-family: "Nanum Myeongjo", "Hahmlet", Georgia, serif; font-size: 11px; line-height: 1.35; word-break: keep-all; }
  .bh-kicker { display: block; font-size: 11px; font-weight: 800; color: var(--accent); }
  .bh-title { display: block; margin-top: 1px; font-family: "Nanum Myeongjo", "Hahmlet", Georgia, serif; font-size: 17px; line-height: 1.3; }
  .bh-sub { display: block; margin-top: 2px; font-size: 11.5px; line-height: 1.5; color: var(--ink-muted); }
  .bh-line { margin: 8px 0 0; font-size: 12.5px; line-height: 1.6; color: var(--ink-muted); }
  .bh-quote { margin: 9px 0 0; padding: 7px 10px; border-left: 2px solid rgba(184, 123, 61, 0.5); background: var(--accent-soft); border-radius: 0 8px 8px 0; font-size: 12px; line-height: 1.55; color: var(--ink); }
  .bh-quote span { display: block; margin-top: 2px; font-size: 10.5px; font-weight: 700; color: var(--ink-faint); }
  .bh-acts { margin-top: 10px; display: flex; gap: 7px; flex-wrap: wrap; }
  .bh-btn { cursor: pointer; font-size: 12px; font-weight: 800; border-radius: 9px; padding: 7px 11px; border: 1px solid var(--line); background: var(--surface); color: var(--brand); }
  .bh-btn.solid { background: var(--brand); border-color: var(--brand); color: #fff; }
  @media (max-width: 640px) {
    .bk-hero { grid-template-columns: 116px minmax(0, 1fr); gap: 14px; }
    .bk-title { font-size: 20px; }
    .bk-tagline { font-size: 13.5px; }
    .bk-cover { padding: 12px 10px 10px 16px; }
    .bk-cover::before { left: 7px; }
    .bk-cover-title { font-size: 15px; word-break: keep-all; }
    .bk-cover-foot { font-size: 7.5px; }
    .bk-cover-foot b { font-size: 8.5px; }
    .bk-meta { font-size: 11.5px; }
    .bk-lead, .bk-p, .bk-q { font-size: 13px; }
  }
  html[data-view="mobile"] .bk-hero { grid-template-columns: 112px minmax(0, 1fr); gap: 13px; }
  html[data-view="mobile"] .bk-cover { padding: 12px 10px 10px 16px; }
  html[data-view="mobile"] .bk-cover::before { left: 7px; }
  html[data-view="mobile"] .bk-cover-title { font-size: 15px; }
  html[data-view="mobile"] .bk-cover-sub { display: none; }
  html[data-view="mobile"] .bk-cover-rule { margin: 8px 0 0; opacity: 0.7; }
  html[data-view="mobile"] .bk-cover-foot { font-size: 7.5px; }
  html[data-view="mobile"] .bk-cover-foot b { font-size: 8.5px; }
  html[data-view="mobile"] .bk-title { font-size: 20px; }
  html[data-view="mobile"] .bk-tagline { font-size: 13.5px; }
  html[data-view="mobile"] .bk-lead, html[data-view="mobile"] .bk-p, html[data-view="mobile"] .bk-q { font-size: 13px; }
  html[data-view="mobile"] .bk-meta { font-size: 11.5px; }
"""

WORD_PANEL = """      MARK · data/books.json 에서 매주 새 책을 읽어 옵니다 -->
      <div class="page-card bk-panel-card" id="book-week" style="margin-top: 14px;">
        <div class="bk-head">
          <div class="bk-head-l">
            <span class="bk-ico" aria-hidden="true">📚</span>
            <div>
              <h2 class="bk-h2">금주의 책 소개</h2>
              <p class="bk-sub">매주 한 권, 말씀을 살아내는 데 도움이 되는 책을 함께 읽습니다.</p>
            </div>
          </div>
          <span class="bk-issue" id="bk-issue">제1호</span>
        </div>
        <div id="bk-week-body"><p class="bk-empty">책 소개를 불러오는 중…</p></div>
      </div>
"""

HOME_CARD = """      MARK · data/books.json -->
      <article class="card" id="book-home">
        <div class="card-head">
          <h2 class="card-title">금주의 책 <span class="new-badge">N</span></h2>
          <button class="card-more" type="button" onclick="goBook()">책 소개 전체 ›</button>
        </div>
        <div id="bk-home-body"><p class="bk-empty">책 소개를 불러오는 중…</p></div>
        <button class="card-foot" type="button" onclick="goBook()">📚 이번 주 책 함께 읽기 <span aria-hidden="true">›</span></button>
      </article>

"""

JS = """
/* ===== 금주의 책 소개 · data/books.json ===== */
(function () {
  var SFB = window.SF_BOOKS || null;
  var SRC = 'BK_SRC_DATA';
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }
  function num(n) { return n < 10 ? '0' + n : String(n); }

  function cover(b, full) {
    if (!full) {
      return '<div class="bh-cover" aria-hidden="true"><i>BOOK ' + num(b.no) + '</i><span>' + esc(b.title) + '</span></div>';
    }
    return '<div class="bk-cover" aria-hidden="true">'
      + '<span class="bk-cover-no">BOOK ' + num(b.no) + '</span>'
      + '<span class="bk-cover-title">' + esc(b.title) + '</span>'
      + '<span class="bk-cover-rule"></span>'
      + '<span class="bk-cover-sub">' + esc(b.subtitle) + '</span>'
      + '<span class="bk-cover-foot"><b>' + esc(b.author) + ' 지음</b>' + (b.translator ? esc(b.translator) + ' 옮김 · ' : '') + esc(b.publisher) + '</span>'
      + '</div>';
  }

  function metaRows(b) {
    var rows = [
      ['지은이', esc(b.author) + ' (' + esc(b.authorEn) + ')'],
      ['옮긴이', b.translator ? esc(b.translator) : ''],
      ['펴낸곳', esc(b.publisher) + ' · ' + esc(b.edition)],
      ['분량·ISBN', esc(b.pages) + ' · ' + esc(b.isbn)],
      ['원서', esc(b.original)]
    ];
    return '<dl class="bk-meta">' + rows.filter(function (r) { return r[1]; }).map(function (r) {
      return '<dt>' + r[0] + '</dt><dd>' + r[1] + '</dd>';
    }).join('') + '</dl>';
  }

  function renderWeek(b) {
    var h = '<div class="bk-hero">' + cover(b, true) + '<div class="bk-body">'
      + '<h3 class="bk-title">《' + esc(b.title) + '》</h3>'
      + '<p class="bk-subtitle">' + esc(b.subtitle) + '</p>'
      + '<p class="bk-tagline">“' + esc(b.tagline) + '”</p>';
    if (b.themes && b.themes.length) {
      h += '<div class="bk-themes">' + b.themes.map(function (t) { return '<span class="bk-theme">' + esc(t) + '</span>'; }).join('') + '</div>';
    }
    h += metaRows(b) + '</div></div>';

    if (b.lead) h += '<p class="bk-lead">' + esc(b.lead) + '</p>';

    h += '<div class="bk-sec"><h4 class="bk-sec-h">이 책이 말하는 것</h4>';
    if (b.oneLine) h += '<p class="bk-oneline">' + esc(b.oneLine) + '</p>';
    if (b.summary) {
      b.summary.forEach(function (s) {
        h += '<h5 class="bk-ssub">' + esc(s.h) + '</h5><p class="bk-p">' + esc(s.p) + '</p>';
      });
    }
    h += '</div>';

    if (b.quotes && b.quotes.length) {
      h += '<div class="bk-sec"><h4 class="bk-sec-h">기억할 문장</h4><ul class="bk-quotes">'
        + b.quotes.map(function (q) {
          return '<li class="bk-quote">“' + esc(q.text) + '”<span>' + esc(q.ref) + '</span></li>';
        }).join('') + '</ul></div>';
    }

    if (b.chapters && b.chapters.length) {
      h += '<div class="bk-sec" id="bk-chapters"><h4 class="bk-sec-h">장별 흐름</h4><ul class="bk-chaps">'
        + b.chapters.map(function (c) {
          return '<li class="bk-chap"><span class="bk-chap-n">' + esc(c.n) + '</span>'
            + '<div class="bk-chap-b"><span class="bk-chap-t">' + esc(c.t) + '<span class="bk-chap-p">p.' + esc(c.p) + '</span></span>'
            + '<p class="bk-chap-l">' + esc(c.l) + '</p></div></li>';
        }).join('') + '</ul></div>';
    }

    if (b.questions && b.questions.length) {
      h += '<div class="bk-sec"><h4 class="bk-sec-h">함께 나눌 질문</h4><ol class="bk-qs">'
        + b.questions.map(function (q) { return '<li class="bk-q">' + esc(q) + '</li>'; }).join('') + '</ol></div>';
    }

    if (b.source) h += '<p class="bk-src">' + esc(b.source) + '</p>';
    return h;
  }

  function renderHome(b) {
    return '<div class="bh-row">' + cover(b, false) + '<div>'
      + '<span class="bh-kicker">제' + b.no + '호 · ' + esc(b.dateLabel) + '</span>'
      + '<b class="bh-title">《' + esc(b.title) + '》</b>'
      + '<span class="bh-sub">' + esc(b.author) + ' 지음' + (b.translator ? ' · ' + esc(b.translator) + ' 옮김' : '') + '</span>'
      + '<p class="bh-line">' + esc(b.tagline) + '</p>'
      + (b.quotes && b.quotes.length ? (function () {
          var q = b.quotes.slice().sort(function (x, y) { return x.text.length - y.text.length; })[0];
          return '<p class="bh-quote">“' + esc(q.text) + '”<span>' + esc(q.ref) + '</span></p>';
        })() : '')
      + (b.questions && b.questions.length
          ? '<div class="bh-qs-h">이번 주 함께 나눌 질문</div><ol class="bh-qs">'
            + b.questions.map(function (q) { return '<li>' + esc(q) + '</li>'; }).join('') + '</ol>'
          : '')
      + '<div class="bh-acts"><button class="bh-btn solid" type="button" onclick="goBook()">요약 읽기</button>'
      + '<button class="bh-btn" type="button" onclick="bkOpenChapter()">장별 흐름 · 질문</button></div>'
      + '</div></div>';
  }

  function renderArchive(list, top) {
    if (!list.length) {
      return '<div class="bk-arch"><p class="bk-arch-note">📚 이번 주 《' + esc(top.title) + '》이 1호입니다. 다음 주부터 지난 책이 이 자리에 차곡차곡 쌓입니다.</p></div>';
    }
    return '<details class="bk-arch" id="bk-arch"><summary>지난 책 모아 보기 (' + list.length + '권)</summary>'
      + '<ul class="bk-arch-list">' + list.map(function (b) {
        return '<li class="bk-arch-item"><span class="bk-arch-no">제' + b.no + '호</span>'
          + '<span class="bk-arch-t">《' + esc(b.title) + '》</span>'
          + '<span class="bk-arch-a">' + esc(b.author) + '</span>'
          + '<span class="bk-arch-d">' + esc(b.dateLabel) + '</span></li>';
      }).join('') + '</ul></details>';
  }

  function paint(data) {
    var books = (data && data.books) || [];
    var weekEl = document.getElementById('bk-week-body');
    var homeEl = document.getElementById('bk-home-body');
    if (!books.length) {
      var msg = '<p class="bk-empty">아직 등록된 책이 없습니다.</p>';
      if (weekEl) weekEl.innerHTML = msg;
      if (homeEl) homeEl.innerHTML = msg;
      return;
    }
    var top = books[0];
    var past = books.slice(1);
    if (weekEl) weekEl.innerHTML = renderWeek(top) + renderArchive(past, top);
    if (homeEl) homeEl.innerHTML = renderHome(top);
    var issue = document.getElementById('bk-issue');
    if (issue) issue.textContent = '제' + top.no + '호 · ' + top.dateLabel;
  }

  function load() {
    if (SFB) { paint(SFB); return; }
    fetch(SRC, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); })
      .then(paint)
      .catch(function () {
        var msg = '<p class="bk-empty">책 소개를 불러오지 못했습니다. 잠시 뒤 새로 고쳐 주세요.</p>';
        var w = document.getElementById('bk-week-body');
        var hh = document.getElementById('bk-home-body');
        if (w) w.innerHTML = msg;
        if (hh) hh.innerHTML = msg;
      });
  }

  window.goBook = function () {
    if (typeof goTab === 'function') goTab('word');
    var el = document.getElementById('book-week');
    if (el) setTimeout(function () { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 90);
  };
  window.bkOpenChapter = function () {
    goBook();
    var el = document.getElementById('bk-chapters');
    if (el) setTimeout(function () { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 220);
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', load);
  else load();
})();
"""


def rewrite_inline_json(path):
    """코너가 이미 있는 파일(미니앱)의 내장 JSON만 최신 data/books.json 으로 바꾼다."""
    with open(path, encoding="utf-8") as f:
        html = f.read()
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    start = html.find("window.SF_BOOKS = ")
    if start < 0:
        return False
    end = html.find(";\n", start)
    if end < 0:
        return False
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    new_html = html[:start] + "window.SF_BOOKS = " + payload + html[end:]
    if new_html == html:
        print("UNCHANGED:", path)
        return True
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_html)
    print("REFRESHED inline data:", path)
    return True


def patch(path, prefix, inline, force):
    with open(path, encoding="utf-8") as f:
        html = f.read()
    if MARK in html:
        if force:
            print("FORCE requested but corner already present — refusing to duplicate:", path)
            return
        if inline:
            rewrite_inline_json(path)
        else:
            print("SKIP (already patched):", path)
        return

    if html.count("</style>") != 1:
        raise SystemExit("style anchor not unique in " + path)
    html = html.replace("</style>", CSS + "\n</style>", 1)

    marker = "      <!-- 유튜브 예배 영상 -->"
    if marker not in html:
        raise SystemExit("word-tab anchor missing in " + path)
    html = html.replace(marker, WORD_PANEL.replace("MARK", "<!-- 금주의 책 소개") + marker, 1)

    marker2 = "      <!-- 2. 말씀묵상 & 기도나눔 -->"
    if marker2 not in html:
        raise SystemExit("home anchor missing in " + path)
    html = html.replace(marker2, HOME_CARD.replace("MARK", "<!-- 금주의 책 소개") + marker2, 1)

    js = JS.replace("BK_SRC_DATA", prefix + "data/books.json")
    if inline:
        with open(DATA, encoding="utf-8") as f:
            data = json.load(f)
        js = "window.SF_BOOKS = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n" + js

    head, sep, tail = html.rpartition("</script>")
    if not sep:
        raise SystemExit("script anchor missing in " + path)
    html = head + "</script><script>" + js + "\n</script>" + tail

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("PATCHED:", path)


def main():
    force = "--force" in sys.argv
    for path, prefix, inline in TARGETS:
        patch(path, prefix, inline, force)


if __name__ == "__main__":
    main()
