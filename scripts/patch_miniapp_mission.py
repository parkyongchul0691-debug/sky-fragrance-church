# -*- coding: utf-8 -*-
"""미니앱(순천하늘향기교회 인라인 페이지)에 같은 선교 동역자 기도편지·빠른 길잡이를 넣는다.

미니앱은 네트워크가 막혀 있어 사진을 직접 띄우지 않고, 원문 사진은
schfch.kr 주소로 여는 링크로 연결한다.
"""
import io
import sys
sys.path.insert(0, 'scripts')
import patch_mission_letters as base

PATH = '../../mini-apps/sky-fragrance-church-inline/index.html'
ABS = 'https://schfch.kr/'

JS_PHOTOS = '''/* 캄보디아 선교사 편지 — 원문 사진은 schfch.kr에서 연다 */
var MISSION_PHOTOS = [
  { src: 'https://schfch.kr/files/mission/cambodia-kim-2026-10-1.jpg', cap: '캄보디아 김성인 선교사 기도편지 · 1쪽' },
  { src: 'https://schfch.kr/files/mission/cambodia-kim-2026-10-2.jpg', cap: '캄보디아 김성인 선교사 기도편지 · 2쪽 (기도제목)' }
];

function openMissionPhotos() {
  var body = document.getElementById('modal-body');
  if (!body) return;
  document.getElementById('modal-title').textContent = '캄보디아 김성인 선교사 기도편지 (2026. 10. 07)';
  body.classList.add('rich');
  var h = '<p><strong>스와이 쩨쩨중앙교회</strong> 건축이 70% 진행되었고, 라 쏘피읍사역자가 개척한 뿐레이 교회와 방과후학교(영어·크메르어·한국어)를 함께 섬기고 있습니다.</p>';
  h += '<p>선교사님이 보내 주신 편지 원문은 아래에서 사진으로 열어 보실 수 있습니다.</p>';
  h += '<p><a class="file-btn solid" href="' + MISSION_PHOTOS[0].src + '" target="_blank" rel="noopener">🖼 편지 원문 사진 1 열기</a></p>';
  h += '<p><a class="file-btn solid" href="' + MISSION_PHOTOS[1].src + '" target="_blank" rel="noopener">🖼 사진 2 열기 (기도제목)</a></p>';
  h += '<p class="ml-photo-note">기도제목 — ① 사라·싸포안, 쓰레이나·다니엘, 봉피·봉랏, 끼어김·쓰레이온 가정이 온전한 교회 리더로 세워지도록 ② 계절근로자 사역이 이어지고 교회 성장과 전도사역에 선한 영향력을 끼치도록 ③ 매주 주일예배·수요예배·금요 심야기도회와 즐거운 예배 가운데 성령이 충만하도록 ④ 스와이쩨쩨중앙교회가 1월까지 순적하게 완공되고 필요한 성물이 채워지도록</p>';
  body.innerHTML = h;
  document.getElementById('modal').classList.add('open');
}
'''


def main():
    src = io.open(PATH, encoding='utf-8').read()
    orig = src

    def rep(old, new, label):
        nonlocal src
        assert old in src, 'MISSING: %s' % label
        src = src.replace(old, new, 1)

    rep('  .cf-quote span { display: block; margin-top: 3px; font-size: 10px; font-weight: 800; color: var(--brand); }\n',
        base.CSS, 'css')

    anchor = ('            <a class="cf-btn" href="%sfiles/prayer-letter-2026-12.pdf" target="_blank" rel="noopener">📄 기도편지 PDF 열기</a>\n'
              '          </div>\n        </div>\n' % ABS)
    rep(anchor, anchor + base.HOME_BLOCK.replace('{P}', ABS), 'home block')

    rep('    <div class="spot-pair">',
        base.QUICK_GUIDE.replace('{SCHOOL}', 'https://schfch.kr/school/') + '    <div class="spot-pair">',
        'quick guide')

    rep('    <div class="page-card">\n      <h2 class="page-title">다음세대 사역 &amp; 국내외 선교</h2>',
        base.MISSION_CARDS.replace('{P}', ABS) + '    <div class="page-card">\n      <h2 class="page-title">다음세대 사역 &amp; 국내외 선교</h2>',
        'mission cards')

    rep(base.INFO_OLD, base.INFO_NEW, 'info box')

    rep(base.VISIT_HEAD_OLD, base.VISIT_HEAD_NEW, 'visit head')

    rep('  <section id="view-visit" class="view-section">\n    <div class="page-card">',
        '  <section id="view-visit" class="view-section">\n    <div class="page-card" id="visit-loc">',
        'visit id')

    rep(base.HERO_OLD, base.HERO_NEW, 'hero pill')

    # JS: 이동 함수들은 그대로, 사진 모달만 미니앱용으로 바꾼다
    js = base.JS_NEW.replace('{P}', ABS)
    start = js.index('/* 캄보디아 선교사 편지 사진 2장')
    end = js.index('/* 주소 원클릭 복사 */')
    js = js[:start] + JS_PHOTOS + '\n' + js[end:]
    rep(base.JS_OLD, js, 'js')

    # 3단 카드 — 마지막 카드를 넓게 써 빈 칸 없애기
    rep('  .bento-grid { gap: 10px; }',
        '  .bento-grid { gap: 10px; }\n'
        '  @media (min-width: 1020px) { .bento-grid > article:nth-child(8) { grid-column: span 2; } }\n'
        '  html[data-view="pc"] .bento-grid > article:nth-child(8) { grid-column: span 2; }\n'
        '  html[data-view="mobile"] .bento-grid > article:nth-child(8) { grid-column: auto !important; }',
        'span last card')

    assert src != orig
    io.open(PATH, 'w', encoding='utf-8').write(src)
    print('patched mini-app', len(orig), '->', len(src))


if __name__ == '__main__':
    main()
