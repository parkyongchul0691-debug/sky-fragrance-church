# -*- coding: utf-8 -*-
"""모집 페이지·자료실 연락처 010-6644-2326 통일 + 졸업생 진학 이력 추가"""
import re

NEW = "010-6644-2326"
OLD = "070-4843-7505"

# ── 구조 변경: 모집 페이지 연락처 dl ─────────────────────────────
ADM_DL_OLD = '''            <dt>전화</dt>
            <dd>
              <a href="tel:07048437505">070-4843-7505</a><small>학교 대표</small>
            </dd>
            <dd style="margin-top:6px">
              <a href="tel:01066442326">010-6644-2326</a><small>교장 박용철 목사</small>
            </dd>'''
ADM_DL_NEW = '''            <dt>전화</dt>
            <dd>
              <a href="tel:01066442326">010-6644-2326</a><small>학교 대표 · 교장 박용철 목사</small>
            </dd>'''

# ── 구조 변경: 신청 완료 안내 문단 ──────────────────────────────
ADM_NOTE_OLD = '''        온라인 신청이 어려우시면 전화(<a href="tel:07048437505" style="color:var(--brand);font-weight:700">070-4843-7505</a>)
        또는 문자(<a href="sms:01066442326" style="color:var(--brand);font-weight:700">010-6644-2326</a>)로도 상담을 신청하실 수 있습니다.'''
ADM_NOTE_NEW = '''        온라인 신청이 어려우시면 전화 또는 문자(<a href="tel:01066442326" style="color:var(--brand);font-weight:700">010-6644-2326</a>)로도 상담을 신청하실 수 있습니다.'''

# ── 구조 변경: 자료실 문의 카드 (전화/휴대폰 두 줄 → 한 줄) ─────────
PROMO_DL_OLD = '''        <div><dt>전화</dt><dd><a href="tel:07048437505">070-4843-7505</a><small>학교 대표</small></dd></div>
        <div><dt>휴대폰</dt><dd><a href="tel:01066442326">010-6644-2326</a><small>교장 박용철 목사</small></dd></div>'''
PROMO_DL_NEW = '''        <div><dt>전화</dt><dd><a href="tel:01066442326">010-6644-2326</a><small>학교 대표 · 교장 박용철 목사</small></dd></div>'''

# ── 졸업생 진학 이력 ─────────────────────────────────────────
GRAD_2024_OLD = '''        <div class="grad">
          <div class="yr"><b>2024</b><span>제2회</span></div>
          <div class="gd">
            <b>두 번째 졸업생</b>
            <span><em>한국폴리텍</em> 진학</span>
          </div>
        </div>'''
GRAD_2024_NEW = '''        <div class="grad">
          <div class="yr"><b>2024</b><span>제2회</span></div>
          <div class="gd">
            <b>두 번째 졸업생</b>
            <span><em>한국폴리텍</em> · <em>한동대학교</em> 진학</span>
          </div>
        </div>
        <div class="grad">
          <div class="yr"><b>2025</b><span>제3회</span></div>
          <div class="gd">
            <b>세 번째 졸업생</b>
            <span><em>몽골국제대학</em> 진학</span>
          </div>
        </div>'''

QA_OLD = "지금까지 졸업생은 2023년 제1회(몽골국제대학 진학), 2024년 제2회(한국폴리텍 진학)입니다."
QA_NEW = "지금까지 졸업생은 2023년 제1회(몽골국제대학 진학), 2024년 제2회(한국폴리텍·한동대학교 진학), 2025년 제3회(몽골국제대학 진학)입니다."

BLOG1_OLD = "2023년 첫 졸업생은 몽골국제대학으로, 2024년 두 번째 졸업생은 한국폴리텍으로 진학했습니다. 숫자가 많은 학교는 아닙니다. 대신 한 사람 한 사람이 어디로 갔는지 지금도 기억합니다."
BLOG1_NEW = "2023년 첫 졸업생은 몽골국제대학으로, 2024년 두 번째 졸업생은 한국폴리텍과 한동대학교로, 2025년 세 번째 졸업생은 몽골국제대학으로 진학했습니다. 숫자가 많은 학교는 아닙니다. 대신 한 사람 한 사람이 어디로 갔는지 지금도 기억합니다."

BLOG3_OLD = "실제로 2023년 제1회 졸업생은 몽골국제대학으로, 2024년 제2회 졸업생은 한국폴리텍으로 진학했습니다. 숫자가 많은 학교는 아닙니다. 대신 한 사람 한 사람의 다음 자리를 함께 준비했습니다."
BLOG3_NEW = "실제로 2023년 제1회 졸업생은 몽골국제대학으로, 2024년 제2회 졸업생은 한국폴리텍·한동대학교로, 2025년 제3회 졸업생은 몽골국제대학으로 진학했습니다. 숫자가 많은 학교는 아닙니다. 대신 한 사람 한 사람의 다음 자리를 함께 준비했습니다."

CAP_OLD = "2023년 첫 졸업생은 몽골국제대학으로,<br>2024년 두 번째 졸업생은 한국폴리텍으로 갔습니다.<br>많지 않은 숫자, 대신 한 사람 한 사람."
CAP_NEW = "2023년 첫 졸업생은 몽골국제대학으로,<br>2024년 두 번째 졸업생은 한국폴리텍·한동대학교로,<br>2025년 세 번째 졸업생은 몽골국제대학으로 갔습니다.<br>많지 않은 숫자, 대신 한 사람 한 사람."

CAP_SRC_OLD = "2023년 첫 졸업생은 몽골국제대학으로,\n2024년 두 번째 졸업생은 한국폴리텍으로 갔습니다.\n많지 않은 숫자, 대신 한 사람 한 사람."
CAP_SRC_NEW = "2023년 첫 졸업생은 몽골국제대학으로,\n2024년 두 번째 졸업생은 한국폴리텍·한동대학교로,\n2025년 세 번째 졸업생은 몽골국제대학으로 갔습니다.\n많지 않은 숫자, 대신 한 사람 한 사람."


def phones(t):
    t = t.replace("tel:" + OLD.replace("-", ""), "tel:" + NEW.replace("-", ""))
    t = re.sub(OLD + r"\s*[·/,]\s*" + NEW, NEW, t)
    t = t.replace(OLD, NEW)
    for _ in range(3):
        t = re.sub(NEW + r"\s*([·/,])\s*" + NEW, NEW, t)
    return t


def grad(t):
    for a, b in ((GRAD_2024_OLD, GRAD_2024_NEW), (QA_OLD, QA_NEW), (BLOG1_OLD, BLOG1_NEW),
                 (BLOG3_OLD, BLOG3_NEW), (CAP_OLD, CAP_NEW), (CAP_SRC_OLD, CAP_SRC_NEW)):
        t = t.replace(a, b)
    return t


def report(p, t):
    print(p, "| old:", t.count(OLD), "| dup:", len(re.findall(NEW + r"\s*[·/,]\s*" + NEW, t)),
          "| 한국폴리텍:", t.count("한국폴리텍"), "| 2025년:", t.count("2025년"))


def main():
    # 모집 페이지 (PC) — 모바일판은 scripts/build_mobile_admission.py 로 다시 만든다
    p = "admission/index.html"
    t = open(p, encoding="utf-8").read()
    assert ADM_DL_OLD in t and ADM_NOTE_OLD in t and GRAD_2024_OLD in t
    t = t.replace(ADM_DL_OLD, ADM_DL_NEW).replace(ADM_NOTE_OLD, ADM_NOTE_NEW)
    t = grad(phones(t))
    open(p, "w", encoding="utf-8").write(t)
    report(p, t)

    for p in ("promo/index.html", "m/promo/index.html"):
        t = open(p, encoding="utf-8").read()
        assert PROMO_DL_OLD in t
        t = t.replace(PROMO_DL_OLD, PROMO_DL_NEW)
        t = grad(phones(t))
        open(p, "w", encoding="utf-8").write(t)
        report(p, t)


if __name__ == "__main__":
    main()
