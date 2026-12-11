# -*- coding: utf-8 -*-
"""「선교 동역자 기도편지」 란 + 한눈에 보는 교회 빠른 길잡이 (2026-12-11)

index.html(PC) 과 m/index.html(모바일) 에 같은 내용을 넣는다.
모바일 파일은 이미지·PDF 경로에 '../' 가 붙는다.
"""
import io
import re
import sys

# ────────────────────────── CSS ──────────────────────────
CSS = '''  .cf-quote span { display: block; margin-top: 3px; font-size: 10px; font-weight: 800; color: var(--brand); }

  /* ===== 선교 동역자 기도편지 (2026-12-11) ===== */
  .ml-fill { padding: 9px 10px 8px; }
  .ml-count { margin-left: 2px; padding: 0 5px; border-radius: 999px; background: var(--accent-soft); color: var(--brand-deep); font-size: 9px; font-weight: 800; }
  .ml-list { list-style: none; margin: 6px 0 0; padding: 0; display: flex; flex-direction: column; gap: 4px; }
  .ml-item {
    display: flex; align-items: center; gap: 7px; width: 100%;
    padding: 5px 7px; border-radius: 9px; text-align: left;
    background: var(--surface); border: 1px solid var(--line); color: inherit;
    transition: border-color .15s, background .15s;
  }
  .ml-item:hover, .ml-item:focus-visible { border-color: var(--brand); background: var(--brand-soft); }
  .ml-flag { flex: none; font-size: 14px; line-height: 1; }
  .ml-body { flex: 1; min-width: 0; display: block; }
  .ml-top { display: block; font-size: 10.8px; font-weight: 800; color: var(--ink); line-height: 1.25; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .ml-top small { font-size: 9.5px; font-weight: 700; color: var(--ink-faint); }
  .ml-sum { display: block; margin-top: 1px; font-size: 9.8px; line-height: 1.3; color: var(--ink-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .ml-go { flex: none; padding: 2px 6px; border-radius: 999px; background: var(--brand); color: #fff; font-size: 8.5px; font-weight: 800; letter-spacing: .02em; }
  .ml-more { margin-top: 7px; }

  /* 선교 탭 — 편지 전체 보기 */
  .ml-grid { display: grid; gap: 12px; margin-top: 14px; }
  @media (min-width: 760px) { .ml-grid { grid-template-columns: 1fr 1fr; } }
  .ml-card { display: flex; flex-direction: column; background: var(--surface-soft); border: 1px solid var(--line); border-radius: 13px; padding: 14px 15px; }
  .ml-card-head { display: flex; align-items: center; gap: 9px; }
  .ml-card-head .ml-flag { font-size: 21px; }
  .ml-card-head b { display: block; font-size: 14.5px; color: var(--brand-deep); letter-spacing: -.01em; }
  .ml-card-head .ml-meta { display: block; margin-top: 1px; font-size: 11.5px; font-weight: 700; color: var(--ink-faint); }
  .ml-card-sum { margin: 9px 0 0; font-size: 12.5px; line-height: 1.7; color: var(--ink-muted); word-break: keep-all; }
  .ml-prayer { margin: 10px 0 0; padding: 9px 11px; border-radius: 10px; background: var(--surface); border: 1px solid var(--line); }
  .ml-prayer b { font-size: 11.5px; color: var(--brand); letter-spacing: .01em; }
  .ml-prayer ul { margin: 5px 0 0; padding-left: 16px; }
  .ml-prayer li { font-size: 11.5px; line-height: 1.55; color: var(--ink-muted); word-break: keep-all; }
  .ml-prayer li + li { margin-top: 2px; }
  .ml-card .ml-open { margin-top: auto; align-self: flex-start; }
  .ml-card .ml-prayer + .ml-open { margin-top: 10px; }
  .ml-photo { display: block; width: 100%; margin: 0 0 10px; padding: 0; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; background: var(--surface); }
  .ml-photo img { display: block; width: 100%; height: auto; }
  .ml-photo-note { font-size: 12px; color: var(--ink-faint); }

  /* ===== 한눈에 보는 교회 · 빠른 길잡이 (2026-12-11) ===== */
  .quick-guide {
    margin: 0 0 10px; padding: 11px 12px 12px; border-radius: 14px;
    background: var(--surface-glass); border: 1px solid var(--line); box-shadow: var(--shadow);
    -webkit-backdrop-filter: blur(10px) saturate(1.05); backdrop-filter: blur(10px) saturate(1.05);
  }
  .qg-kicker { display: block; font-size: 10.5px; font-weight: 800; letter-spacing: .04em; color: var(--accent); }
  .qg-title { margin: 2px 0 0; font-size: 15px; font-weight: 800; letter-spacing: -.02em; color: var(--ink); }
  .qg-facts { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 7px; }
  .qg-fact {
    display: inline-flex; align-items: center; gap: 4px; padding: 4px 9px; border-radius: 999px;
    background: var(--brand-soft); border: 1px solid var(--brand-soft); color: var(--brand-deep);
    font-size: 11px; font-weight: 800; line-height: 1.3;
  }
  .qg-fact.ghost { background: var(--surface); border-color: var(--line); color: var(--ink-muted); }
  .qg-fact b { font-size: 10px; font-weight: 800; color: var(--brand); }
  .qg-links { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; margin-top: 9px; }
  @media (min-width: 640px) { .qg-links { grid-template-columns: repeat(5, minmax(0, 1fr)); } }
  @media (min-width: 1020px) { .qg-links { grid-template-columns: repeat(9, minmax(0, 1fr)); } }
  html[data-view="mobile"] .qg-links { grid-template-columns: repeat(3, minmax(0, 1fr)) !important; }
  .qg-link {
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3px;
    padding: 8px 3px; border-radius: 10px; border: 1px solid var(--line); background: var(--surface);
    font-size: 10.5px; font-weight: 800; line-height: 1.2; color: var(--ink); text-align: center;
    word-break: keep-all; transition: border-color .15s, background .15s, color .15s;
  }
  .qg-link .ico { font-size: 16px; line-height: 1; }
  .qg-link:hover, .qg-link:focus-visible { border-color: var(--brand); background: var(--brand-soft); color: var(--brand-deep); }
  .qg-link.hot { background: var(--brand); border-color: var(--brand); color: #fff; }
  .qg-link.hot:hover { background: var(--brand-deep); border-color: var(--brand-deep); color: #fff; }

  /* ===== 오시는 길 — 지도·주소·전화 바로가기 (2026-12-11) ===== */
  .loc-box { margin: 0 0 18px; padding: 13px 14px; border-radius: 13px; background: var(--surface-soft); border: 1px solid var(--line); }
  .loc-row { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; }
  .loc-label { font-size: 11px; font-weight: 800; color: var(--accent); }
  .loc-row strong { flex: 1 1 auto; min-width: 0; font-size: 13.5px; letter-spacing: -.01em; color: var(--ink); word-break: keep-all; }
  .loc-copy { flex: none; padding: 5px 11px; border-radius: 999px; background: var(--brand); color: #fff; font-size: 11.5px; font-weight: 800; }
  .loc-copy:hover { background: var(--brand-deep); }
  .loc-actions { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; margin-top: 10px; }
  @media (min-width: 560px) { .loc-actions { grid-template-columns: repeat(5, minmax(0, 1fr)); } }
  .loc-btn {
    display: flex; align-items: center; justify-content: center; gap: 4px;
    padding: 9px 6px; border-radius: 10px; border: 1px solid var(--line); background: var(--surface);
    font-size: 12px; font-weight: 800; color: var(--ink); text-align: center; word-break: keep-all;
  }
  .loc-btn.naver { background: #03c75a; border-color: #03c75a; color: #fff; }
  .loc-btn.kakao { background: #fee500; border-color: #fee500; color: #191919; }
  .loc-btn.tel { background: var(--brand-soft); border-color: var(--brand-soft); color: var(--brand-deep); }
  .loc-btn:hover { filter: brightness(.97); }
  .loc-note { margin: 10px 0 0; font-size: 11.5px; line-height: 1.6; color: var(--ink-faint); word-break: keep-all; }
  .inline-link { padding: 0; border: 0; background: none; color: var(--brand); font: inherit; font-weight: 800; text-decoration: underline; cursor: pointer; }

'''

# ─────────────── 홈 카드 안의 선교 동역자 기도편지 ───────────────
HOME_BLOCK = '''        <div class="card-fill ml-fill">
          <div class="cf-head"><span class="cf-tag">선교</span>선교 동역자 기도편지<span class="ml-count">4</span></div>
          <ul class="ml-list">
            <li>
              <a class="ml-item" href="{P}files/mission/vancouver-park-2026-10.pdf" target="_blank" rel="noopener">
                <span class="ml-flag" aria-hidden="true">🇨🇦</span>
                <span class="ml-body">
                  <span class="ml-top">박주현·문미정 선교사 <small>밴쿠버 · 10.06</small></span>
                  <span class="ml-sum">한인교회 개척 · 원주민 5개 교회와 5년째 동역</span>
                </span>
                <span class="ml-go">PDF</span>
              </a>
            </li>
            <li>
              <a class="ml-item" href="{P}files/mission/philippines-kim-2026-report.pdf" target="_blank" rel="noopener">
                <span class="ml-flag" aria-hidden="true">🇵🇭</span>
                <span class="ml-body">
                  <span class="ml-top">김승석·이춘실 선교사 <small>필리핀 세부 · 9월</small></span>
                  <span class="ml-sum">유스·로뎀나무 22명 · CTU 캠퍼스사역</span>
                </span>
                <span class="ml-go">PDF</span>
              </a>
            </li>
            <li>
              <a class="ml-item" href="{P}files/mission/hanoi-2026-09.pdf" target="_blank" rel="noopener">
                <span class="ml-flag" aria-hidden="true">🇻🇳</span>
                <span class="ml-body">
                  <span class="ml-top">하노이 쌀집 사역팀 <small>베트남 하노이 · 9월</small></span>
                  <span class="ml-sum">HIS 14기 입학 · Worship School 16년째</span>
                </span>
                <span class="ml-go">PDF</span>
              </a>
            </li>
            <li>
              <button class="ml-item" type="button" onclick="openMissionPhotos()">
                <span class="ml-flag" aria-hidden="true">🇰🇭</span>
                <span class="ml-body">
                  <span class="ml-top">김성인 선교사 <small>캄보디아 · 10.07</small></span>
                  <span class="ml-sum">스와이 쩨쩨중앙교회 70% 건축 · 방과후학교</span>
                </span>
                <span class="ml-go">사진</span>
              </button>
            </li>
          </ul>
          <button class="cf-btn ghost ml-more" type="button" onclick="goMission()">선교 탭에서 기도제목까지 보기 <span aria-hidden="true">›</span></button>
        </div>
'''

# ─────────────── 한눈에 보는 교회 · 빠른 길잡이 ───────────────
QUICK_GUIDE = '''    <!-- 한눈에 보는 교회 · 빠른 길잡이 (2026-12-11) -->
    <section class="quick-guide" aria-label="한눈에 보는 순천하늘향기교회 · 빠른 길잡이">
      <span class="qg-kicker">한눈에 보는 순천하늘향기교회</span>
      <p class="qg-title">처음 오셔도 3초면 파악되는 우리 교회</p>
      <div class="qg-facts">
        <span class="qg-fact">🕘 주일 오전 10:40 · 목요열린예배 오후 7:30</span>
        <button class="qg-fact ghost" type="button" onclick="copyAddress(this)">📍 전남 순천시 삼산로 102 송암빌딩 3층 <b>복사</b></button>
        <a class="qg-fact ghost" href="tel:07048437505">☎ 070-4843-7505</a>
      </div>
      <div class="qg-links">
        <button class="qg-link hot" type="button" onclick="goTab('bulletin')"><span class="ico" aria-hidden="true">📖</span>이번 주 주보</button>
        <button class="qg-link" type="button" onclick="goDailyWord()"><span class="ico" aria-hidden="true">🌅</span>오늘의 말씀</button>
        <button class="qg-link" type="button" onclick="goWordVideo()"><span class="ico" aria-hidden="true">🎬</span>예배 영상</button>
        <button class="qg-link" type="button" onclick="goBook()"><span class="ico" aria-hidden="true">📚</span>금주의 책</button>
        <button class="qg-link" type="button" onclick="goMission()"><span class="ico" aria-hidden="true">🙏</span>선교 기도편지</button>
        <a class="qg-link" href="{SCHOOL}"><span class="ico" aria-hidden="true">🏫</span>어깨동무학교</a>
        <button class="qg-link" type="button" onclick="goCamp()"><span class="ico" aria-hidden="true">🏕️</span>겨울캠프</button>
        <button class="qg-link" type="button" onclick="goVisit()"><span class="ico" aria-hidden="true">📍</span>오시는 길</button>
        <a class="qg-link" href="https://schfch.kr/support/"><span class="ico" aria-hidden="true">💝</span>후원 신청</a>
      </div>
    </section>

'''

# ─────────────── 선교 탭 — 편지 전체 보기 ───────────────
MISSION_CARDS = '''    <!-- 선교 동역자 기도편지 (2026-12-11) -->
    <article class="page-card" id="mission-letters">
      <h2 class="page-title">선교 동역자 기도편지</h2>
      <p class="page-sub">밴쿠버 · 필리핀 세부 · 하노이 · 캄보디아 — 함께 기도로 동역하는 선교사님들의 소식과 기도제목입니다. 편지 원문을 그대로 열어 보실 수 있습니다.</p>
      <div class="ml-grid">
        <div class="ml-card">
          <div class="ml-card-head">
            <span class="ml-flag" aria-hidden="true">🇨🇦</span>
            <div>
              <b>박주현·문미정 선교사</b>
              <span class="ml-meta">캐나다 밴쿠버 · 2026. 10. 06</span>
            </div>
          </div>
          <p class="ml-card-sum">한인교회(Go Church)를 개척해 밴쿠버 다민족과 원주민 마을을 섬기고 있습니다. 76명의 캐나다인으로 이루어진 5개 교회·1개 선교단체와 5년째 동역하고 있고, 11월 과테말라 목회자 세미나를 준비하며 2027년 5월에는 한국 방문과 영아캠프 사역을 계획하고 있습니다.</p>
          <div class="ml-prayer">
            <b>함께 기도해 주세요</b>
            <ul>
              <li>Go Church가 선교적인 교회로 계속 성장하도록</li>
              <li>밴쿠버 다민족을 위해 한 영혼, 한 영혼을 주께로 인도하도록</li>
              <li>적당한 예배 장소와 선교훈련이 가능한 장소를 찾도록</li>
              <li>지역사회 복음전도·제자훈련으로 다음세대 영적 리더를 세우도록</li>
              <li>함께 협력할 수 있는 동역자들을 계속 보내 주시도록</li>
            </ul>
          </div>
          <a class="file-btn solid ml-open" href="{P}files/mission/vancouver-park-2026-10.pdf" target="_blank" rel="noopener">📄 편지 원문 열기 (PDF)</a>
        </div>

        <div class="ml-card">
          <div class="ml-card-head">
            <span class="ml-flag" aria-hidden="true">🇵🇭</span>
            <div>
              <b>김승석·이춘실 선교사</b>
              <span class="ml-meta">필리핀 세부 · 2026년 9월 사역보고</span>
            </div>
          </div>
          <p class="ml-card-sum">World Mission Church에서 유스 사역을 감당하고, 가정 형편과 돌봄의 공백으로 학업과 건강에 어려움을 겪던 청소년·아이 22명을 로뎀나무사역으로 지원합니다. 2024년 9월 시작한 CTU Danao DSM 캠퍼스사역으로 대학생에게 복음을 전하고, 12월에는 까모테스섬 미션트립을 준비합니다.</p>
          <div class="ml-prayer">
            <b>함께 기도해 주세요</b>
            <ul>
              <li>모든 사역자가 성령의 충만함과 지혜·건강을 지켜 맡겨진 사명을 기쁨으로 감당하도록</li>
              <li>World Mission Church가 말씀과 기도, 전도와 섬김으로 건강한 교회로 성장하도록</li>
              <li>까모테스섬 미션트립의 일정·안전·재정과 현지 협력이 잘 준비되도록</li>
              <li>로뎀나무의 22명 모두가 학업을 이어가고 건강과 믿음 안에서 꿈을 키우도록</li>
              <li>CTU Danao 캠퍼스에 신실한 학생 리더가 세워지고 복음의 만남이 제자훈련으로 이어지도록</li>
            </ul>
          </div>
          <a class="file-btn solid ml-open" href="{P}files/mission/philippines-kim-2026-report.pdf" target="_blank" rel="noopener">📄 사역보고 원문 열기 (PDF)</a>
        </div>

        <div class="ml-card">
          <div class="ml-card-head">
            <span class="ml-flag" aria-hidden="true">🇻🇳</span>
            <div>
              <b>하노이 쌀집 사역팀</b>
              <span class="ml-meta">베트남 하노이 · 2026년 9월</span>
            </div>
          </div>
          <p class="ml-card-sum">HIS(하노이국제인학교) 14기 입학식으로 6명의 신입생을 맞이했고 3학년 5명이 목회 실습 중이며, HIS 졸업생들을 통해 개척된 24개 교회를 위해 기도하고 있습니다. 라오스·중국 접경 M지역에서 여름성경캠프를 열었고, 16년째 이어온 Worship School(하이퐁)과 다낭 7개국 연합캠프, 캄보디아 파송, 세움봉사단·청년중기봉사단 사역도 함께 감당했습니다.</p>
          <div class="ml-prayer">
            <b>함께 기도해 주세요</b>
            <ul>
              <li>등록하지 않은 곳에서도 예배와 성경을 가르칠 수 있도록, 학생들이 맘껏 배우고 훈련받도록</li>
              <li>후원기관과 후원교회·후원자들을 위해, 학교 운영 재정에 어려움이 없도록</li>
              <li>이 땅 위정자들과 교회 지도자·성도들을 위해</li>
            </ul>
          </div>
          <a class="file-btn solid ml-open" href="{P}files/mission/hanoi-2026-09.pdf" target="_blank" rel="noopener">📄 편지 원문 열기 (PDF)</a>
        </div>

        <div class="ml-card">
          <div class="ml-card-head">
            <span class="ml-flag" aria-hidden="true">🇰🇭</span>
            <div>
              <b>김성인 선교사 (이경미·주혜·주현·주안)</b>
              <span class="ml-meta">캄보디아 · 2026. 10. 07</span>
            </div>
          </div>
          <p class="ml-card-sum">성도 마샤·라의 결혼식과 사라전도사님의 둘째 딸 레베카 출산으로 교회가 기뻐했습니다. 프놈펜에서 7시간 떨어진 뿐레이에서 라 쏘피읍사역자가 개척한 교회를 돕고, 방과후학교에서 영어·크메르어·한국어를 가르치며, 3월에 시작한 스와이 쩨쩨중앙교회 건축이 70% 진행되었습니다.</p>
          <div class="ml-prayer">
            <b>함께 기도해 주세요</b>
            <ul>
              <li>사라·싸포안 가정, 쓰레이나·다니엘 가정, 봉피·봉랏 가정, 끼어김·쓰레이온 가정이 온전한 교회 리더로 세워지도록</li>
              <li>계절근로자 사역이 지속적으로 이어지고 교회 성장과 전도사역에 선한 영향력이 있도록</li>
              <li>매주 주일예배·수요예배·금요 심야기도회와 즐거운 예배 가운데 성령이 충만한 시간이 되도록</li>
              <li>스와이쩨쩨중앙교회가 1월까지 순적하게 완공되고 필요한 성물들이 채워지도록</li>
            </ul>
          </div>
          <a class="file-btn solid ml-open" href="{P}files/mission/cambodia-kim-2026-10-1.jpg" target="_blank" rel="noopener">🖼 편지 원문 사진 1 열기</a>
          <a class="file-btn ml-open2" href="{P}files/mission/cambodia-kim-2026-10-2.jpg" target="_blank" rel="noopener">🖼 사진 2 열기 (기도제목)</a>
        </div>
      </div>
      <p class="letter-meta">원문은 선교사님이 보내 주신 그대로이며, 개인 연락처·계좌 정보는 홈페이지에 옮겨 적지 않았습니다.</p>
    </article>

'''

# ─────────────── 오시는 길 상단 ───────────────
VISIT_HEAD_OLD = '''      <h2 class="page-title">오시는 길 · 새가족 &amp; 기도요청</h2>
      <p class="page-sub">전라남도 순천시 삼산로 102 송암빌딩 3층 (용당동) · 070-4843-7505 / 010-6644-2326</p>
      <div class="map-links" style="margin-bottom: 18px;">
        <a class="map-chip m-call" href="tel:01066442326">전화 연결</a>
        <a class="map-chip m-naver" href="https://map.naver.com/p/search/%EC%88%9C%EC%B2%9C%EC%8B%9C%20%EC%82%BC%EC%82%B0%EB%A1%9C%20102" target="_blank">네이버 지도</a>
        <a class="map-chip m-kakao" href="https://map.kakao.com/?q=%EC%88%9C%EC%B2%9C%EC%8B%9C%20%EC%82%BC%EC%82%B0%EB%A1%9C%20102" target="_blank">카카오맵</a>
        <a class="map-chip m-google" href="https://www.google.com/maps/search/?api=1&query=%EC%A0%84%EB%82%A8+%EC%88%9C%EC%B2%9C%EC%8B%9C+%EC%82%BC%EC%82%B0%EB%A1%9C+102" target="_blank">구글 지도</a>
      </div>
'''

VISIT_HEAD_NEW = '''      <h2 class="page-title">오시는 길 · 새가족 &amp; 기도요청</h2>
      <p class="page-sub">전라남도 순천시 삼산로 102 송암빌딩 3층 (용당동) · 070-4843-7505 / 010-6644-2326</p>
      <div class="loc-box">
        <div class="loc-row">
          <span class="loc-label">📍 주소</span>
          <strong>전남 순천시 삼산로 102 송암빌딩 3층 (용당동)</strong>
          <button class="loc-copy" type="button" onclick="copyAddress(this)">주소 복사</button>
        </div>
        <div class="loc-actions">
          <a class="loc-btn naver" href="https://map.naver.com/p/search/%EC%88%9C%EC%B2%9C%EC%8B%9C%20%EC%82%BC%EC%82%B0%EB%A1%9C%20102" target="_blank" rel="noopener">네이버 지도</a>
          <a class="loc-btn kakao" href="https://map.kakao.com/?q=%EC%88%9C%EC%B2%9C%EC%8B%9C%20%EC%82%BC%EC%82%B0%EB%A1%9C%20102" target="_blank" rel="noopener">카카오맵</a>
          <a class="loc-btn" href="https://www.google.com/maps/search/?api=1&query=%EC%A0%84%EB%82%A8+%EC%88%9C%EC%B2%9C%EC%8B%9C+%EC%82%BC%EC%82%B0%EB%A1%9C+102" target="_blank" rel="noopener">구글 지도</a>
          <a class="loc-btn tel" href="tel:07048437505">☎ 070-4843-7505</a>
          <a class="loc-btn tel" href="tel:01066442326">📱 010-6644-2326</a>
        </div>
        <p class="loc-note">🕘 주일 낮 예배 오전 10:40 · 목요열린예배 오후 7:30 · 새벽기도 매일 05:30<br>🚗 주차는 건물 주변 공영·민영 주차장을 이용해 주세요 · 송암빌딩 3층</p>
      </div>
'''

# ─────────────── 선교 안내 박스에 한 줄 추가 ───────────────
INFO_OLD = '''            <li><strong>성서유니온</strong>: 말씀 묵상 사역 후원</li>
'''
INFO_NEW = '''            <li><strong>성서유니온</strong>: 말씀 묵상 사역 후원</li>
            <li><strong>선교 동역자 기도편지</strong>: 밴쿠버·필리핀 세부·하노이·캄보디아 네 곳 동역자의 소식과 기도제목 (<button class="inline-link" type="button" onclick="goMission()">기도편지 보기 ↗</button>)</li>
'''

# ─────────────── JS ───────────────
JS_OLD = '''/* 12월 기도편지 · 성탄 인사로 이동 */
function goLetter() {
  closeModal();
  goTab('bulletin');
  const el = document.getElementById('prayer-letter');
  if (el) setTimeout(function () { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 80);
}
'''

JS_NEW = JS_OLD + '''
/* 선교 동역자 기도편지로 이동 */
function goMission() {
  closeModal();
  goTab('nextgen');
  const el = document.getElementById('mission-letters');
  if (el) setTimeout(function () { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 80);
}

/* 오시는 길(지도·연락처)로 이동 */
function goVisit() {
  closeModal();
  goTab('visit');
  const el = document.getElementById('visit-loc');
  if (el) setTimeout(function () { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 80);
}

/* 오늘의 말씀 카드로 이동 */
function goDailyWord() {
  closeModal();
  goTab('word');
  setTimeout(function () { if (typeof dwScrollToPanel === 'function') dwScrollToPanel(); }, 80);
}

/* 캄보디아 선교사 편지 사진 2장 (모달 + 크게 보기) */
var MISSION_PHOTOS = [
  { src: '{P}files/mission/cambodia-kim-2026-10-1.jpg', cap: '캄보디아 김성인 선교사 기도편지 · 1쪽' },
  { src: '{P}files/mission/cambodia-kim-2026-10-2.jpg', cap: '캄보디아 김성인 선교사 기도편지 · 2쪽 (기도제목)' }
];

function openMissionPhoto(i) {
  var p = MISSION_PHOTOS[i];
  if (!p) return;
  closeModal();
  openLightbox(p.src, p.cap);
}

function openMissionPhotos() {
  var body = document.getElementById('modal-body');
  if (!body) return;
  document.getElementById('modal-title').textContent = '캄보디아 김성인 선교사 기도편지 (2026. 10. 07)';
  body.classList.add('rich');
  var h = '<p><strong>스와이 쩨쩨중앙교회</strong> 건축이 70% 진행되었고, 라 쏘피읍사역자가 개척한 뿐레이 교회와 방과후학교(영어·크메르어·한국어)를 함께 섬기고 있습니다. 아래 두 장이 선교사님이 보내 주신 편지 원문입니다.</p>';
  h += '<p class="ml-photo-note">사진을 누르면 크게 볼 수 있습니다.</p>';
  h += '<button type="button" class="ml-photo" onclick="openMissionPhoto(0)"><img src="' + MISSION_PHOTOS[0].src + '" alt="캄보디아 김성인 선교사 기도편지 1쪽" loading="lazy"></button>';
  h += '<button type="button" class="ml-photo" onclick="openMissionPhoto(1)"><img src="' + MISSION_PHOTOS[1].src + '" alt="캄보디아 김성인 선교사 기도편지 2쪽" loading="lazy"></button>';
  h += '<p class="ml-photo-note">기도제목 — ① 사라·싸포안, 쓰레이나·다니엘, 봉피·봉랏, 끼어김·쓰레이온 가정이 온전한 교회 리더로 세워지도록 ② 계절근로자 사역이 이어지고 교회 성장과 전도사역에 선한 영향력이 있도록 ③ 매주 주일예배·수요예배·금요 심야기도회와 즐거운 예배 가운데 성령이 충만하도록 ④ 스와이쩨쩨중앙교회가 1월까지 순적하게 완공되고 필요한 성물이 채워지도록</p>';
  body.innerHTML = h;
  document.getElementById('modal').classList.add('open');
}

/* 주소 원클릭 복사 */
function copyAddress(btn) {
  var addr = '전남 순천시 삼산로 102 송암빌딩 3층';
  var label = btn ? btn.innerHTML : '';
  function done() {
    if (!btn) return;
    if (!btn.dataset.label) btn.dataset.label = label;
    btn.innerHTML = '복사됨 ✓';
    setTimeout(function () { btn.innerHTML = btn.dataset.label; }, 1600);
  }
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(addr).then(done, function () {});
    } else {
      var ta = document.createElement('textarea');
      ta.value = addr; document.body.appendChild(ta); ta.select();
      document.execCommand('copy'); document.body.removeChild(ta); done();
    }
  } catch (e) {}
}
'''

HERO_OLD = '''      <button class="hero-pill" onclick="goTab('about')">예배 시간 안내</button>
'''
HERO_NEW = '''      <button class="hero-pill" onclick="goTab('about')">예배 시간 안내</button>
      <button class="hero-pill" onclick="goVisit()">📍 오시는 길</button>
'''


def patch(path, prefix, school_url):
    src = io.open(path, encoding='utf-8').read()
    orig = src

    def sub(old, new, label, count=1):
        body = src
        assert body.count(old) >= 1, 'MISSING: %s (%s)' % (label, path)
        return body.replace(old, new, count)

    # 1) CSS
    src = sub('  .cf-quote span { display: block; margin-top: 3px; font-size: 10px; font-weight: 800; color: var(--brand); }\n',
              CSS, 'css')

    # 2) 홈 카드 — 기도편지 PDF 버튼 아래
    anchor = ('            <a class="cf-btn" href="%sfiles/prayer-letter-2026-12.pdf" target="_blank" rel="noopener">📄 기도편지 PDF 열기</a>\n'
              '          </div>\n        </div>\n' % prefix)
    src = sub(anchor, anchor + HOME_BLOCK.replace('{P}', prefix), 'home mission block')

    # 3) 빠른 길잡이 — 히어로 바로 아래(홈 첫 영역)
    src = sub('    <div class="spot-pair">',
              QUICK_GUIDE.replace('{SCHOOL}', school_url) + '    <div class="spot-pair">',
              'quick guide')

    # 4) 선교 탭 카드
    src = sub('    <div class="page-card">\n      <h2 class="page-title">다음세대 사역 &amp; 국내외 선교</h2>',
              MISSION_CARDS.replace('{P}', prefix) + '    <div class="page-card">\n      <h2 class="page-title">다음세대 사역 &amp; 국내외 선교</h2>',
              'mission cards')

    # 5) 선교 안내 박스 한 줄
    src = sub(INFO_OLD, INFO_NEW, 'info box link')

    # 6) 오시는 길 상단
    src = sub(VISIT_HEAD_OLD, VISIT_HEAD_NEW, 'visit head')

    # 7) 오시는 길 카드 id
    src = sub('  <section id="view-visit" class="view-section">\n    <div class="page-card">',
              '  <section id="view-visit" class="view-section">\n    <div class="page-card" id="visit-loc">',
              'visit id')

    # 8) 히어로 알약
    src = sub(HERO_OLD, HERO_NEW, 'hero pill')

    # 9) JS
    src = sub(JS_OLD, JS_NEW.replace('{P}', prefix), 'js')

    # 10) 3단 카드 — 마지막 카드를 넓게 써 빈 칸 없애기
    src = sub('  .bento-grid { gap: 10px; }',
              '  .bento-grid { gap: 10px; }\n'
              '  @media (min-width: 1020px) { .bento-grid > article:nth-child(8) { grid-column: span 2; } }\n'
              '  html[data-view="pc"] .bento-grid > article:nth-child(8), html.force-pc .bento-grid > article:nth-child(8) { grid-column: span 2; }\n'
              '  html[data-view="mobile"] .bento-grid > article:nth-child(8) { grid-column: auto !important; }',
              'span last card')

    assert src != orig
    io.open(path, 'w', encoding='utf-8').write(src)
    print('patched', path, len(orig), '->', len(src))


if __name__ == '__main__':
    patch('index.html', '', 'https://schfch.kr/school/')
    patch('m/index.html', '../', 'https://schfch.kr/m/school/')
