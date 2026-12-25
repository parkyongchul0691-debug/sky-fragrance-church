#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""성탄절 축하예배 영상(2026-12-25)을 홈(PC index.html·모바일 m/index.html)과 성탄 주보 페이지에 연결한다."""
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent

ARIA = ("2026.12.25 성탄절 축하예배 · 촛불과 말씀의 낭독예배 — 성탄 주보 순서지와 예배 PPT, "
        "「2026 성탄절 예배 전 찬양」(4분)으로 만든 성탄절 예배 영상")
CAP = ("<b>2026.12.25 성탄절 축하예배 · 촛불과 말씀의 낭독예배</b> · 성탄 주보 순서지와 예배 PPT, "
       "「2026 성탄절 예배 전 찬양」(4분)으로 만든 성탄절 예배 영상")


def video_block(indent: str, pre: str) -> str:
    i = indent
    return (f'{i}<video controls playsinline preload="metadata" poster="{pre}files/christmas-worship-2026-12-25-poster.jpg?v=20261225" '
            f'width="1920" height="1080" aria-label="{ARIA}">\n'
            f'{i}  <source src="{pre}files/christmas-worship-2026-12-25.mp4" type="video/mp4">\n'
            f'{i}  이 브라우저에서는 영상 재생이 지원되지 않습니다. <a href="{pre}files/christmas-worship-2026-12-25.mp4" target="_blank" rel="noopener">영상 파일 열기</a>\n'
            f'{i}</video>')


def patch_index(path: Path, pre: str):
    s = path.read_text(encoding="utf-8")
    n0 = len(s)

    # ── 1) 홈 「생명의 말씀들」 카드의 이번 주 예배 영상 (맨 위)
    old_home = (
        '          <div class="yt-lead">\n'
        '            <video controls playsinline preload="metadata" poster="files/sunday-worship-2026-12-20-poster.jpg?v=20261223" width="1920" height="1080" aria-label="2026.12.20 주일예배 설교 · 박용철 목사 · 귀를 기울여야 합니다 (이사야 55:1~13) (설교 음성과 예배 PPT로 다시 만든 영상)">\n'
        '              <source src="files/sunday-worship-2026-12-20.mp4" type="video/mp4">\n'
        '              이 브라우저에서는 영상 재생이 지원되지 않습니다. <a href="files/sunday-worship-2026-12-20.mp4" target="_blank" rel="noopener">영상 파일 열기</a>\n'
        '            </video>\n'
        '          </div>\n'
        '          <p class="yt-player-cap"><b>2026.12.20 주일예배 · 박용철 목사</b> · 「귀를 기울여야 합니다」 (이사야 55:1~13) · 설교 음성과 예배 PPT로 다시 만든 설교 영상</p>\n'
        '          <div class="yt-h-actions">\n'
        '            <button class="yt-more" type="button" onclick="goThursday()">🎬 12.17 목요열린예배 말씀 영상 보기 <span aria-hidden="true">›</span></button>\n'
        '            <a class="yt-channel" href="files/sunday-worship-2026-12-20.mp4" target="_blank" rel="noopener">영상만 크게 보기 ↗</a>\n'
        '            <button class="yt-more" type="button" onclick="goTab(\'word\')">영상 더 보기 <span aria-hidden="true">›</span></button>\n'
        '          </div>\n'
    )
    new_home = (
        '          <div class="yt-lead">\n'
        + video_block('            ', pre) + '\n'
        '          </div>\n'
        f'          <p class="yt-player-cap">{CAP}</p>\n'
        '          <div class="yt-h-actions">\n'
        '            <button class="yt-more" type="button" onclick="goWordVideo()">🎬 생명의 말씀 · 예배 영상 더 보기 <span aria-hidden="true">›</span></button>\n'
        f'            <a class="yt-channel" href="{pre}files/christmas-worship-2026-12-25.mp4" target="_blank" rel="noopener">영상만 크게 보기 ↗</a>\n'
        f'            <a class="yt-channel" href="{pre}jubo/christmas/" target="_blank" rel="noopener">🕯️ 성탄 주보 순서지 ↗</a>\n'
        '          </div>\n'
    )
    if pre:
        old_home = old_home.replace('href="files/', 'href="../files/').replace('src="files/', 'src="../files/').replace('poster="files/', 'poster="../files/')
    assert s.count(old_home) == 1, ("home block count", s.count(old_home))
    s = s.replace(old_home, new_home)

    # ── 2) 「생명의 말씀 & 예배 나눔」 탭의 이번 주 예배 영상 + 지난 설교 목록 맨 위에 12.20 추가
    old_feat = (
        '          <div class="yt-lead">\n'
        '            <video controls playsinline preload="metadata" poster="files/sunday-worship-2026-12-20-poster.jpg?v=20261223" width="1920" height="1080" aria-label="2026.12.20 주일예배 설교 · 박용철 목사 · 귀를 기울여야 합니다 (이사야 55:1~13) (설교 음성과 예배 PPT로 다시 만든 영상)">\n'
        '              <source src="files/sunday-worship-2026-12-20.mp4" type="video/mp4">\n'
        '              이 브라우저에서는 영상 재생이 지원되지 않습니다. <a href="files/sunday-worship-2026-12-20.mp4" target="_blank" rel="noopener">영상 파일 열기</a>\n'
        '            </video>\n'
        '          </div>\n'
        '          <div class="yt-side">\n'
        '            <div class="yt-side-label">지난 설교 영상</div>\n'
        '            <li><a class="yt-item" href="files/sunday-worship-2026-12-13.mp4" target="_blank" rel="noopener">\n'
    )
    new_feat = (
        '          <div class="yt-lead">\n'
        + video_block('            ', pre) + '\n'
        '          </div>\n'
        '          <div class="yt-side">\n'
        '            <div class="yt-side-label">지난 설교 영상</div>\n'
        f'            <li><a class="yt-item" href="{pre}files/sunday-worship-2026-12-20.mp4" target="_blank" rel="noopener">\n'
        f'              <span class="yt-thumb"><img src="{pre}files/sunday-worship-2026-12-20-poster.jpg?v=20261223" alt="2026.12.20 주일예배 설교 · 박용철 목사 영상 포스터" loading="lazy" decoding="async" width="160" height="90"></span>\n'
        '              <span class="yt-item-txt"><b>주일예배 · 귀를 기울여야 합니다</b><small>2026.12.20</small></span>\n'
        '            </a></li>\n'
        f'            <li><a class="yt-item" href="{pre}files/sunday-worship-2026-12-13.mp4" target="_blank" rel="noopener">\n'
    )
    if pre:
        old_feat = old_feat.replace('href="files/', 'href="../files/').replace('src="files/', 'src="../files/').replace('poster="files/', 'poster="../files/')
    assert s.count(old_feat) == 1, ("feature block count", s.count(old_feat))
    s = s.replace(old_feat, new_feat)

    old_cap = ('<p class="yt-player-cap" style="margin-top: 8px;"><b>2026.12.20 주일예배 · 박용철 목사</b> · 「귀를 기울여야 합니다」 (이사야 55:1~13) · 설교 음성과 잔잔한 배경음악, 예배 PPT 슬라이드로 다시 만든 주일예배 영상입니다.</p>')
    new_cap = f'<p class="yt-player-cap" style="margin-top: 8px;">{CAP}입니다.</p>'
    assert s.count(old_cap) == 1, ("cap count", s.count(old_cap))
    s = s.replace(old_cap, new_cap)

    # ── 3) 홈 「생명의 말씀들」 카드 맨 위 설교 목록(sermon-lead)은 12.20 설교 그대로 둔다.
    path.write_text(s, encoding="utf-8")
    print(path.name, n0, "->", len(s))


def patch_jubo():
    p = SITE / "jubo" / "christmas" / "index.html"
    s = p.read_text(encoding="utf-8")
    old = '  <a href="#step-01">예배의 순서</a>\n  <a href="#pdf">인쇄용 PDF</a>\n'
    new = '  <a href="#step-01">예배의 순서</a>\n  <a href="#video">예배 영상</a>\n  <a href="#pdf">인쇄용 PDF</a>\n'
    assert s.count(old) == 1
    s = s.replace(old, new)
    anchor = '  <!-- ───── 인쇄용 PDF ───── -->\n'
    section = (
        '  <!-- ───── 성탄절 축하예배 영상 ───── -->\n'
        '  <section class="card" id="video">\n'
        '    <span class="label">WORSHIP VIDEO</span>\n'
        '    <h2>성탄절 축하예배 영상</h2>\n'
        '    <p class="sub-note">성탄 주보 순서지와 예배 PPT, 「2026 성탄절 예배 전 찬양」(4분)으로 만든 성탄절 예배 영상입니다. 순서지를 따라 촛불을 밝히며 함께 보실 수 있습니다.</p>\n'
        '    <details class="video" open>\n'
        '      <summary><span aria-hidden="true">▶</span> 성탄절 축하예배 영상 · 4분</summary>\n'
        f'{video_block("      ", "../../")}\n'
        '      <div class="video-links">\n'
        '        <a class="btn ghost" href="../../files/christmas-worship-2026-12-25.mp4" target="_blank" rel="noopener">영상만 크게 보기 ↗</a>\n'
        '        <a class="btn ghost" href="https://schfch.kr/#word-video" target="_blank" rel="noopener">홈페이지 예배 영상 ↗</a>\n'
        '      </div>\n'
        '    </details>\n'
        '  </section>\n\n'
    )
    assert s.count(anchor) == 1
    s = s.replace(anchor, section + anchor)
    p.write_text(s, encoding="utf-8")
    print("jubo/christmas patched")


if __name__ == "__main__":
    patch_index(SITE / "index.html", "")
    patch_index(SITE / "m" / "index.html", "../")
    patch_jubo()
