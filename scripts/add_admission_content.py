# -*- coding: utf-8 -*-
"""모집 페이지(admission/index.html)에 옛 팜플렛에서 확인한 철학·교육내용·공동체·장학을 넣는다."""
import sys

CSS_ADD = '''  /* ───── 인재상 · CLEAN · 교과 목록 (2026-12-10 추가) ───── */
  .vision { margin-top: 18px; padding: 18px 18px 16px; border-radius: 14px;
            background: var(--accent-soft); border: 1px solid #ecdfcc; }
  .vision p { margin: 0; font-size: 16px; font-weight: 700; color: var(--brand-deep); line-height: 1.7; letter-spacing: -0.02em; }
  .portraits { display: grid; gap: 8px; margin: 13px 0 0; padding: 0; list-style: none; }
  @media (min-width: 600px) { .portraits { grid-template-columns: 1fr 1fr; } }
  .portraits li { background: var(--surface); border: 1px solid var(--line); border-radius: 12px; padding: 11px 14px; }
  .portraits b { display: block; font-size: 14px; color: var(--brand-deep); }
  .portraits span { display: block; margin-top: 2px; font-size: 12px; color: var(--ink-muted); }
  .clean-list { display: grid; gap: 1px; margin: 16px 0 0; padding: 0; list-style: none;
                background: var(--line); border: 1px solid var(--line); border-radius: 14px; overflow: hidden; }
  .clean-list li { display: flex; align-items: baseline; gap: 9px; background: var(--surface-soft); padding: 11px 15px; font-size: 13px; }
  .clean-list b { flex: 0 0 auto; width: 20px; height: 20px; border-radius: 50%; background: var(--brand-soft);
                  color: var(--brand); font-size: 11.5px; display: grid; place-items: center; }
  .clean-list em { font-style: normal; font-weight: 800; color: var(--brand-deep); }
  .clean-list small { font-size: 11.5px; font-weight: 700; color: var(--ink-faint); }
  .clean-list span { color: var(--ink-muted); }
  .subj { display: grid; gap: 1px; margin: 10px 0 0; background: var(--line); border: 1px solid var(--line);
          border-radius: 14px; overflow: hidden; }
  @media (min-width: 700px) { .subj { grid-template-columns: 1fr 1fr; } }
  .subj div { background: var(--surface-soft); padding: 12px 15px; }
  .subj dt { font-size: 13px; font-weight: 800; color: var(--brand-deep); }
  .subj dd { margin: 2px 0 0; font-size: 12.5px; color: var(--ink-muted); line-height: 1.6; }
  .card-h { margin: 0 0 4px; font-size: 16px; font-weight: 800; color: var(--brand-deep); letter-spacing: -0.02em; }

'''

VISION = '''      <div class="vision">
        <p>어깨동무는 학교를 세우기 위해 시작되지 않았습니다.<br><b>사람을 세우기 위해</b> 시작되었습니다.</p>
        <ul class="portraits">
          <li><b>하나님을 사랑하는 사람</b><span>예배와 말씀 안에서 하나님을 알아 갑니다.</span></li>
          <li><b>자기다움을 회복하는 사람</b><span>비교가 아니라 자기 속도로 자기 모습을 찾아갑니다.</span></li>
          <li><b>이웃을 섬기는 사람</b><span>함께 살아가는 법을 몸으로 익힙니다.</span></li>
          <li><b>세상을 돌보는 사람</b><span>자연과 사람을 아끼는 마음을 기릅니다.</span></li>
        </ul>
      </div>
'''

CLEAN_OLD = '''      <div class="clean-row" aria-label="CLEAN EDUCATION 다섯 원리">
        <span>C 공동체</span>
        <span>L 리더십</span>
        <span>E 경험학습</span>
        <span>A 개별학습</span>
        <span>N 자연학습</span>
      </div>
      <p class="open-note">
        다섯 원리(CLEAN EDUCATION)를 축으로 교과와 경험, 개별 학습을 함께 엮어 갑니다.
        교장은 박용철 목사입니다.
      </p>'''
CLEAN_NEW = '''      <ul class="clean-list" aria-label="CLEAN EDUCATION 다섯 원리">
        <li><b>C</b><em>Community</em><small>공동체</small><span>공동체가 답이다</span></li>
        <li><b>L</b><em>Leadership</em><small>리더십</small><span>리더십은 여전히 필요하다</span></li>
        <li><b>E</b><em>Experience</em><small>경험학습</small><span>경험만큼 강렬한 것은 없다</span></li>
        <li><b>A</b><em>Accelerated</em><small>개별학습</small><span>개인은 존중받아 마땅하다</span></li>
        <li><b>N</b><em>Nature</em><small>자연학습</small><span>자연이 진정한 인간을 만든다</span></li>
      </ul>
      <p class="open-note">
        순전한 하나님의 말씀에 기초한 기독교 세계관을 축으로, 이 다섯 원리로 교과와 경험, 개별 학습을 함께 엮어 갑니다.
        교장은 박용철 목사입니다.
      </p>'''

SUBJECTS_BLOCK = '''      <h3 class="card-h" style="margin-top:24px">교과와 프로그램</h3>
      <p class="open-note" style="margin-top:2px">
        보통교과를 중심에 두고, 말씀과 손과 몸으로 익히는 시간을 함께 놓았습니다.
      </p>
      <dl class="subj">
        <div><dt>성경</dt><dd>QT · 성경암송 · 성경파노라마</dd></div>
        <div><dt>문학</dt><dd>장르별 독서 · 글쓰기 · 하브루타 토론 · 천로역정</dd></div>
        <div><dt>영어</dt><dd>SOT · English 4Skills · 필리핀 화상영어</dd></div>
        <div><dt>중국어</dt><dd>중국 문화 · 기초 회화</dd></div>
        <div><dt>역사</dt><dd>코너스톤 커리큘럼 · 고대사·서양사·한국사·교회사</dd></div>
        <div><dt>수학</dt><dd>대안수학교과서 (중등 · 고등)</dd></div>
        <div><dt>예체능</dt><dd>미술 · 1인 1악기 · 체육</dd></div>
        <div><dt>진로</dt><dd>진로적성·성격유형검사 · 직업탐색 · 진로코칭</dd></div>
        <div><dt>경험학습</dt><dd>국내·외 기독교 유적지·역사탐방 · 봉사 · 이동수업 · 전국 연합캠프</dd></div>
        <div><dt>ICT · Think wise</dt><dd>코딩 · 컴퓨터 실무 · 협업 프로젝트</dd></div>
        <div><dt>치료</dt><dd>푸드아트 · 놀이감정 · 미술치료</dd></div>
        <div><dt>예배</dt><dd>찬양노트 · 매주 목요일 열린예배</dd></div>
      </dl>'''

COMMUNITY_BLOCK = '''    <div class="card" style="margin-top:14px">
      <h3 class="card-h">함께하는 공동체 · 인증 프로그램</h3>
      <p class="open-note" style="margin-top:4px">
        혼자 세우는 학교가 아닙니다. 같은 마음으로 아이를 세우는 학교와 사람들이 함께합니다.
      </p>
      <dl class="subj">
        <div><dt>한국어깨동무사역원</dt><dd>판교 · 남양주 · 오산 · 순천 · 진해 · 창원 연대</dd></div>
        <div><dt>ACE SOTA KOREA</dt><dd>미국 A.C.E. Ministries의 SoT(School of Tomorrow®) K-12 커리큘럼 · 전 세계 140여 개국 활용</dd></div>
        <div><dt>국제청소년성취포상제</dt><dd>한국청소년활동진흥원 연계 인증</dd></div>
        <div><dt>청소년자기도전포상제</dt><dd>한국청소년활동진흥원 연계 인증</dd></div>
        <div><dt>번개탄TV</dt><dd>다음세대의 꿈을 키우는 Story 유튜브 방송</dd></div>
        <div><dt>학부모 성장공동체</dt><dd>매주 기도 · 매월 교육·독서·교제</dd></div>
        <div><dt>교사 학습공동체</dt><dd>CTC 기독교 세계관 · 전국 대안학교 교사 컨퍼런스</dd></div>
      </dl>
    </div>
'''

FEE_OLD = '''          <dt>등록금 · 장학</dt>
          <dd id="adm-fee">상담 시 안내</dd>'''
FEE_NEW = '''          <dt>등록금 · 장학</dt>
          <dd id="adm-fee">장학 — 교인 자녀 · 목회자·선교사 자녀 · 다자녀(2자녀 이상)<small>등록금과 장학 금액은 상담 시 안내</small></dd>'''


def main(paths):
    for p in paths:
        s = open(p, encoding="utf-8").read()
        n = s
        # CSS
        if ".clean-list" not in n:
            n = n.replace("  .cur-grid { display: grid; gap: 10px; margin-top: 4px; }",
                          CSS_ADD + "  .cur-grid { display: grid; gap: 10px; margin-top: 4px; }", 1)
        # 인재상
        anchor = '''        초등부터 고등까지를 하나로 이은 <b>6년 통합 과정</b>을 <b>통학형 전일제</b>로 운영합니다.
      </p>
'''
        if "class=\"vision\"" not in n:
            n = n.replace(anchor, anchor + VISION, 1)
        # CLEAN
        n = n.replace(CLEAN_OLD, CLEAN_NEW, 1)
        # 교과 목록 (교육과정 카드 끝)
        cur_anchor = '''             자기주도 학습(SOT)으로 스스로 계획하고 스스로 해내는 힘을 기릅니다.
             아이마다 다른 시간표가 자연스러운 학교입니다.</p>
        </div>
      </div>
'''
        if "교과와 프로그램" not in n:
            n = n.replace(cur_anchor, cur_anchor + SUBJECTS_BLOCK + "\n", 1)
        # 공동체 카드 (학교 소개 섹션 끝)
        about_end = '''        교장은 박용철 목사입니다.
      </p>
    </div>
  </section>
'''
        if "함께하는 공동체 · 인증 프로그램" not in n:
            n = n.replace(about_end, '''        교장은 박용철 목사입니다.
      </p>
    </div>
''' + COMMUNITY_BLOCK + '''  </section>
''', 1)
        # 장학 항목
        n = n.replace(FEE_OLD, FEE_NEW, 1)

        if n != s:
            open(p, "w", encoding="utf-8").write(n)
            print("updated", p)
        else:
            print("unchanged", p)


if __name__ == "__main__":
    main(sys.argv[1:])
