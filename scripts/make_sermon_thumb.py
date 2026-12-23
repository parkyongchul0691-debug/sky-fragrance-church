#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""순천하늘향기교회 설교 영상 썸네일 생성기 — 광양사랑의교회(겨울 랜턴) 스타일

글자 없는 16:9 겨울 배경 그림(downloads/thumb-ref/bg-winter-lantern.png) 위에
설교 제목·날짜·예배명·성경본문·설교자·교회 로고를 Pillow 로 직접 그려
1920×1080 JPEG 썸네일을 만든다. 한글 폰트를 직접 렌더하므로 글자 깨짐이 없다.

■ 다음 주에 쓰는 법 — 날짜·예배명·제목·본문만 바꿔 실행하면 된다.

  python3 scripts/make_sermon_thumb.py \
    --date "2026년 12월 27일" --service "주일낮예배" \
    --title "새 일을 행하리니" --scripture "이사야 43:14~21" \
    --out files/sunday-worship-2026-12-27-poster.jpg

  · 제목이 길어 두 줄로 나누고 싶으면 --title-line 을 두 번 준다( --title 대신 ).
  · 설교자 기본값은 "박용철 목사", 표어 기본값은 "사람을 세우는 공동체".
  · 배경 그림을 바꾸려면 --bg, 총회 마크를 바꾸려면 --mark 를 지정한다.

■ 글자 배치(1920×1080 기준) — 광양사랑의교회 12.20 썸네일 참고
  좌상단  표어(작은 흰 글씨 + 짙은 남색 외곽선)
  우상단  날짜 / 예배명 2줄(오른쪽 정렬, 짙은 보라 글씨 + 흰 외곽선)
  중앙    설교 제목(보라 그라데이션 + 두꺼운 흰 외곽선 + 그림자)
  우중하  * 성경본문 : … / * 설교자 : … 2줄(짙은 네이비 + 얇은 흰 외곽선)
  우하단  예장통합 총회 마크 + "순천하늘향기교회" 정자체 로고(초록 계열)
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
SITE_DIR = SCRIPT_DIR.parent                      # documents/sky-fragrance-site
WORKSPACE = SITE_DIR.parents[1]                   # 작업실 루트

DEFAULT_BG = WORKSPACE / "downloads" / "thumb-ref" / "bg-winter-lantern.png"
DEFAULT_MARK = SITE_DIR / "images" / "pck-mark.png"

W, H = 1920, 1080
SS = 2                                            # 2배로 그린 뒤 줄여 글자 테두리를 매끄럽게

# ── 폰트(우선순위대로 찾는다) ───────────────────────────────────────────────
FONT_CANDIDATES = {
    "serif_black": [
        WORKSPACE / "scratch" / "fonts" / "NotoSerifCJKkr-Black.otf",
        Path("/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf"),
        WORKSPACE / "assets" / "fonts" / "NotoSansKR.ttf",
    ],
    "serif_regular": [
        Path("/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf"),
        WORKSPACE / "scratch" / "fonts" / "GowunBatang-Bold.ttf",
        WORKSPACE / "assets" / "fonts" / "NotoSansKR.ttf",
    ],
    "sans_black": [
        WORKSPACE / "scratch" / "fonts" / "NotoSansCJKkr-Black.otf",
        WORKSPACE / "assets" / "fonts" / "NotoSansKR.ttf",
    ],
    "sans_bold": [
        WORKSPACE / "work-nameplate" / "NotoSansKR-Bold.ttf",
        WORKSPACE / "scratch" / "fonts" / "NotoSansKR-var.ttf",
        WORKSPACE / "assets" / "fonts" / "NotoSansKR.ttf",
    ],
}

_font_path_cache: dict[str, Path] = {}


def font_path(kind: str) -> Path:
    if kind not in _font_path_cache:
        for p in FONT_CANDIDATES[kind]:
            if p.exists():
                _font_path_cache[kind] = p
                break
        else:
            raise FileNotFoundError(f"{kind} 폰트를 찾지 못했습니다: {FONT_CANDIDATES[kind]}")
    return _font_path_cache[kind]


_font_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def get_font(kind: str, size_1920: float) -> ImageFont.FreeTypeFont:
    """1920×1080 좌표 기준 글자 크기를 받아 SS 배율이 적용된 폰트를 돌려준다."""
    px = max(1, int(round(size_1920 * SS)))
    key = (kind, px)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(str(font_path(kind)), px)
    return _font_cache[key]


def rgb(hex_color: str) -> tuple[int, int, int]:
    c = hex_color.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    r, g, b = rgb(hex_color)
    return r, g, b, alpha


# ── 위치 계산: 글자 잉크(실제로 그려지는 부분) 기준 정렬 ────────────────────
def _ink_pos(font: ImageFont.FreeTypeFont, text: str, *, left=None, right=None,
             center_x=None, top=None, bottom=None, center_y=None) -> tuple[float, float]:
    """font.getbbox(text) 잉크 상자를 기준으로 draw.text 의 (x, y) 를 계산한다."""
    b = font.getbbox(text)           # (left, top, right, bottom) — 기준점 (0,0)
    if left is not None:
        x = left - b[0]
    elif right is not None:
        x = right - b[2]
    elif center_x is not None:
        x = center_x - (b[0] + b[2]) / 2.0
    else:
        raise ValueError("left/right/center_x 중 하나를 주세요")
    if top is not None:
        y = top - b[1]
    elif bottom is not None:
        y = bottom - b[3]
    elif center_y is not None:
        y = center_y - (b[1] + b[3]) / 2.0
    else:
        raise ValueError("top/bottom/center_y 중 하나를 주세요")
    return x, y


def ink_height(font: ImageFont.FreeTypeFont, text: str) -> float:
    b = font.getbbox(text)
    return float(b[3] - b[1])


def ink_width(font: ImageFont.FreeTypeFont, text: str) -> float:
    b = font.getbbox(text)
    return float(b[2] - b[0])


# ── 그라데이션 ──────────────────────────────────────────────────────────────
def _vgradient(width: int, height: int, stops: list[tuple[float, str]]) -> Image.Image:
    """stops: [(위치 0~1, '#RRGGBB'), ...] 세로 그라데이션 이미지(RGB)."""
    stops = sorted(stops)
    grad = Image.new("RGB", (1, height))
    px = grad.load()
    colors = [(pos, rgb(col)) for pos, col in stops]
    for i in range(height):
        t = i / max(1, height - 1)
        for k in range(len(colors) - 1):
            p0, c0 = colors[k]
            p1, c1 = colors[k + 1]
            if p0 <= t <= p1:
                f = 0.0 if p1 == p0 else (t - p0) / (p1 - p0)
                px[0, i] = tuple(int(round(c0[j] + (c1[j] - c0[j]) * f)) for j in range(3))
                break
        else:
            px[0, i] = colors[-1][1]
    return grad.resize((width, height))


# ── 글자 그리기(그림자 → 외곽선 → 채움) ────────────────────────────────────
def draw_text(canvas: Image.Image, text: str, font: ImageFont.FreeTypeFont,
              x: float, y: float, *, fill: str | tuple | None = None,
              gradient: list[tuple[float, str]] | None = None,
              stroke_color: str = "#FFFFFF", stroke_width: float = 0.0,
              shadow: dict | None = None) -> None:
    """(x, y) 는 draw.text 기준점(SS 배율 적용된 캔버스 좌표)."""
    sw = int(round(stroke_width * SS))

    # 1) 그림자(부드러운 번짐)
    if shadow:
        col = rgba(shadow.get("color", "#281E5A"), shadow.get("alpha", 110))
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        ox, oy = shadow.get("dx", 0) * SS, shadow.get("dy", 6) * SS
        d.text((x + ox, y + oy), text, font=font, fill=col,
               stroke_width=sw + int(round(shadow.get("spread", 0) * SS)), stroke_fill=col)
        lay = lay.filter(ImageFilter.GaussianBlur(shadow.get("blur", 10) * SS))
        canvas.alpha_composite(lay)

    # 2) 흰 외곽선(글자보다 살짝 두껍게 칠한 뒤)
    if sw > 0:
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        sc = rgba(stroke_color)
        d.text((x, y), text, font=font, fill=sc, stroke_width=sw, stroke_fill=sc)
        canvas.alpha_composite(lay)

    # 3) 글자 채움(단색 또는 세로 그라데이션)
    if gradient:
        mask = Image.new("L", canvas.size, 0)
        ImageDraw.Draw(mask).text((x, y), text, font=font, fill=255)
        box = mask.getbbox()
        if box is None:
            return
        gy0, gy1 = box[1], box[3]
        strip = _vgradient(canvas.width, gy1 - gy0, gradient)
        grad_full = Image.new("RGB", canvas.size)
        grad_full.paste(strip, (0, gy0))
        fill_layer = grad_full.convert("RGBA")
        fill_layer.putalpha(mask)
        canvas.alpha_composite(fill_layer)
    else:
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.text((x, y), text, font=font, fill=rgba(fill or "#1A1A1A"))
        canvas.alpha_composite(lay)


# ── 이미지(총회 마크) 붙이기 ────────────────────────────────────────────────
def paste_mark(canvas: Image.Image, mark: Image.Image, x: float, y: float,
               shadow: dict | None = None) -> None:
    if shadow:
        col = rgba(shadow.get("color", "#1C2B45"))
        alpha_scale = shadow.get("alpha", 110) / 255.0
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sil = Image.new("RGBA", mark.size, col[:3] + (255,))
        sil.putalpha(mark.split()[3].point(lambda v: int(v * alpha_scale)))
        lay.alpha_composite(sil, (int(x + shadow.get("dx", 0) * SS),
                                  int(y + shadow.get("dy", 6) * SS)))
        lay = lay.filter(ImageFilter.GaussianBlur(shadow.get("blur", 8) * SS))
        canvas.alpha_composite(lay)
    canvas.alpha_composite(mark, (int(round(x)), int(round(y))))


def soft_glow(canvas: Image.Image, bbox_xyxy: tuple[float, float, float, float],
              color: str = "#FFFFFF", alpha: int = 60, blur: float = 36) -> None:
    """글자 뒤에 은은한 흰 빛(haze)을 깔아 복잡한 배경 위 가독성을 돕는다."""
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = bbox_xyxy
    d.ellipse([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=rgba(color, alpha))
    lay = lay.filter(ImageFilter.GaussianBlur(blur * SS))
    canvas.alpha_composite(lay)


# ── 레이아웃 상수(1920×1080 기준) ──────────────────────────────────────────
LAYOUT = {
    "slogan": dict(x=104, center_y=90, size=44),
    "date": dict(right=1772, center_y=140, size=44),
    "service": dict(right=1772, center_y=200, size=62),
    "title_center_y": 347,
    "title_two_line_center_y": 388,   # 두 줄일 때는 우상단 날짜·예배명을 피해 아래로
    "title_max_width": 1440,
    "title_max_size": 158,
    "title_two_line_max_size": 120,   # 두 줄일 때는 조금 작게
    "title_line_gap": 1.16,          # 줄 간격(글자 크기 배수)
    "info": dict(x=1072, center_y1=626, center_y2=698, size=50),
    "logo": dict(right=1780, center_y=930, mark_h=112, size=68, gap=18),
}

TITLE_GRADIENT = [(0.0, "#B737CC"), (0.5, "#9C27B0"), (1.0, "#7A1AA0")]
LOGO_GRADIENT = [(0.0, "#3D9163"), (0.55, "#2C6E4A"), (1.0, "#1B4631")]
TITLE_SHADOW = dict(dx=0, dy=7, blur=12, color="#3B2378", alpha=115)
SOFT_SHADOW = dict(dx=0, dy=4, blur=6, color="#1B2B55", alpha=95)


def _title_size_for(lines: list[str], max_width: float, max_size: float) -> float:
    """줄 중 가장 넓은 줄이 max_width 안에 들어오는 최대 글자 크기."""
    probe = get_font("serif_black", 60)
    widest = max(ink_width(probe, ln) for ln in lines) / SS   # 1920 좌표 기준
    if widest <= 0:
        return max_size
    return min(max_size, max_width * 60.0 / widest)


def split_two_lines(title: str, base_size: float) -> list[str]:
    """제목을 어절 경계에서 가장 균형 잡힌 두 줄로 나눈다."""
    words = title.split()
    if len(words) < 2:
        return [title]
    probe = get_font("serif_black", base_size)
    best = None
    for i in range(1, len(words)):
        l1, l2 = " ".join(words[:i]), " ".join(words[i:])
        widest = max(ink_width(probe, l1), ink_width(probe, l2))
        if best is None or widest < best[0]:
            best = (widest, [l1, l2])
    return best[1]


def make_thumbnail(*, title: str | None = None, title_lines: list[str] | None = None,
                   date: str, service: str, scripture: str, preacher: str,
                   out: Path, bg: Path = DEFAULT_BG, mark: Path = DEFAULT_MARK,
                   slogan: str = "사람을 세우는 공동체", church: str = "순천하늘향기교회",
                   quality: int = 85, subsampling: int = 2):
    # 1) 배경
    bg_img = Image.open(bg).convert("RGB")
    canvas = bg_img.resize((W * SS, H * SS), Image.LANCZOS).convert("RGBA")

    # 2) 좌상단 표어 — 흰 글씨 + 짙은 남색 외곽선
    L = LAYOUT["slogan"]
    f = get_font("sans_black", L["size"])
    x, y = _ink_pos(f, slogan, left=L["x"] * SS, center_y=L["center_y"] * SS)
    draw_text(canvas, slogan, f, x, y, fill="#FFFFFF", stroke_color="#18335C",
              stroke_width=4.5, shadow=dict(dx=0, dy=4, blur=5, color="#0D2245", alpha=120))

    # 3) 우상단 날짜 / 예배명 (오른쪽 정렬, 짙은 보라 + 흰 외곽선)
    #    소나무 가지 위라 뒤에 아주 옅은 흰 빛을 깔아 글자가 살게 한다.
    D = LAYOUT["date"]
    Sv = LAYOUT["service"]
    fd = get_font("sans_bold", D["size"])
    fs = get_font("serif_black", Sv["size"])
    date_w, sv_w = ink_width(fd, date) / SS, ink_width(fs, service) / SS
    glow_x0 = min(D["right"] - date_w, Sv["right"] - sv_w) - 46
    soft_glow(canvas, (glow_x0, D["center_y"] - 62, Sv["right"] + 46, Sv["center_y"] + 68),
              color="#FFFFFF", alpha=76, blur=34)

    x, y = _ink_pos(fd, date, right=D["right"] * SS, center_y=D["center_y"] * SS)
    draw_text(canvas, date, fd, x, y, fill="#2B1D60", stroke_color="#FFFFFF",
              stroke_width=5, shadow=dict(dx=0, dy=5, blur=6, color="#2A1B5E", alpha=110))
    x, y = _ink_pos(fs, service, right=Sv["right"] * SS, center_y=Sv["center_y"] * SS)
    draw_text(canvas, service, fs, x, y, fill="#3A1E70", stroke_color="#FFFFFF",
              stroke_width=6.5, shadow=TITLE_SHADOW)

    # 4) 중앙 설교 제목
    if title_lines:
        lines = [ln for ln in title_lines if ln.strip()]
    else:
        title = (title or "").strip()
        if not title:
            raise ValueError("--title 또는 --title-line 을 주세요")
        one_size = _title_size_for([title], LAYOUT["title_max_width"], LAYOUT["title_max_size"])
        # 한 줄이 너무 작아지면(120px 미만) 두 줄로 나눠 크게 보여 준다.
        if one_size < 120:
            lines = split_two_lines(title, 60)
        else:
            lines = [title]

    cap = LAYOUT["title_max_size"] if len(lines) == 1 else LAYOUT["title_two_line_max_size"]
    size = _title_size_for(lines, LAYOUT["title_max_width"], cap)
    title_cy = LAYOUT["title_center_y"] if len(lines) == 1 else LAYOUT["title_two_line_center_y"]
    ft = get_font("serif_black", size)
    step = size * LAYOUT["title_line_gap"] * SS
    cy0 = title_cy * SS
    centers = [cy0 + (i - (len(lines) - 1) / 2.0) * step for i in range(len(lines))]

    # 제목 뒤 은은한 흰 빛 (밝은 배경이라도 글자 윤곽을 살린다)
    widest = max(ink_width(ft, ln) for ln in lines) / SS
    block_half_h = (len(lines) - 1) / 2.0 * size * LAYOUT["title_line_gap"] + size * 0.5
    soft_glow(canvas, ((W - widest) / 2 - 70, title_cy - block_half_h - 30,
                       (W + widest) / 2 + 70, title_cy + block_half_h + 30),
              color="#FFFFFF", alpha=70, blur=40)

    for ln, cy in zip(lines, centers):
        x, y = _ink_pos(ft, ln, center_x=(W * SS) / 2.0, center_y=cy)
        draw_text(canvas, ln, ft, x, y, gradient=TITLE_GRADIENT,
                  stroke_color="#FFFFFF", stroke_width=10, shadow=TITLE_SHADOW)

    # 5) 우중하단 성경본문 · 설교자
    I = LAYOUT["info"]
    fi = get_font("serif_regular", I["size"])
    info_lines = [f"* 성경본문 : {scripture}", f"* 설교자 : {preacher}"]
    for ln, cy in zip(info_lines, (I["center_y1"], I["center_y2"])):
        x, y = _ink_pos(fi, ln, left=I["x"] * SS, center_y=cy * SS)
        draw_text(canvas, ln, fi, x, y, fill="#12254A", stroke_color="#FFFFFF",
                  stroke_width=3, shadow=dict(dx=0, dy=3, blur=4, color="#12254A", alpha=80))

    # 6) 우하단 총회 마크 + 교회 이름
    G = LAYOUT["logo"]
    fg = get_font("serif_black", G["size"])
    name_w = ink_width(fg, church) / SS
    name_left = G["right"] - name_w
    x, y = _ink_pos(fg, church, right=G["right"] * SS, center_y=G["center_y"] * SS)
    draw_text(canvas, church, fg, x, y, gradient=LOGO_GRADIENT, stroke_color="#FFFFFF",
              stroke_width=5, shadow=dict(dx=0, dy=5, blur=7, color="#173A2A", alpha=120))

    m = Image.open(mark).convert("RGBA")
    mh = int(round(G["mark_h"] * SS))
    mw = int(round(m.width * mh / m.height))
    m = m.resize((mw, mh), Image.LANCZOS)
    mx = (name_left - G["gap"]) * SS - mw
    my = G["center_y"] * SS - mh / 2.0
    paste_mark(canvas, m, mx, my, shadow=dict(dx=0, dy=5, blur=7, color="#1C3A5A", alpha=95))

    # 7) 2배 캔버스를 1920×1080 으로 줄이고 JPEG 저장
    out_img = canvas.resize((W, H), Image.LANCZOS).convert("RGB")
    out.parent.mkdir(parents=True, exist_ok=True)
    out_img.save(out, "JPEG", quality=quality, optimize=True, progressive=True,
                 subsampling=subsampling)
    return out


def main():
    ap = argparse.ArgumentParser(description="순천하늘향기교회 설교 썸네일 생성기")
    ap.add_argument("--title", help="설교 제목(한 줄)")
    ap.add_argument("--title-line", action="append", default=None,
                    help="제목을 여러 줄로 지정할 때 반복(예: --title-line '첫 줄' --title-line '둘째 줄')")
    ap.add_argument("--date", required=True, help='예: "2026년 12월 27일"')
    ap.add_argument("--service", default="주일낮예배", help="예배명 (기본: 주일낮예배)")
    ap.add_argument("--scripture", required=True, help='성경본문 (예: "이사야 43:14~21")')
    ap.add_argument("--preacher", default="박용철 목사", help="설교자 (기본: 박용철 목사)")
    ap.add_argument("--slogan", default="사람을 세우는 공동체", help="교회 표어")
    ap.add_argument("--church", default="순천하늘향기교회", help="교회 이름")
    ap.add_argument("--out", required=True, help="저장할 JPEG 경로")
    ap.add_argument("--bg", default=str(DEFAULT_BG), help="글자 없는 배경 그림")
    ap.add_argument("--mark", default=str(DEFAULT_MARK), help="총회 마크 PNG")
    ap.add_argument("--quality", type=int, default=85, help="JPEG 품질(기본 85)")
    args = ap.parse_args()

    p = Path(args.out)
    if not p.is_absolute():
        p = SITE_DIR / p if (SITE_DIR / p).parent.exists() else Path.cwd() / p
    out = make_thumbnail(title=args.title, title_lines=args.title_line, date=args.date,
                         service=args.service, scripture=args.scripture,
                         preacher=args.preacher, out=p, bg=Path(args.bg),
                         mark=Path(args.mark), slogan=args.slogan, church=args.church,
                         quality=args.quality)
    print(f"saved: {out}  ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
