# -*- coding: utf-8 -*-
"""모바일 웹 주보 · 성탄축하예배 순서지 QR 카드 (1000×1200 PNG) 생성.

  python3 scripts/make_jubo_qr.py

결과:
  downloads/jubo-qr/schfch-jubo-qr.png          → https://schfch.kr/jubo/
  downloads/jubo-qr/schfch-jubo-christmas-qr.png → https://schfch.kr/jubo/christmas/
"""
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
ROOT = SITE.parent.parent            # 워크스페이스 루트
OUT = ROOT / "downloads" / "jubo-qr"
OUT.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path("/usr/share/fonts/pickle-hwp")
SANS = str(FONT_DIR / "NotoSansCJKkr-Regular.ttf")
SERIF = str(FONT_DIR / "NotoSerifCJKkr-Regular.ttf")

W, H = 1000, 1200
CREAM = (251, 246, 233)
GREEN = (21, 64, 47)
GREEN_DEEP = (13, 44, 33)
GREEN_SOFT = (46, 107, 83)
GOLD = (180, 138, 44)
GOLD_DARK = (124, 92, 20)
GOLD_LIGHT = (217, 190, 120)
GOLD_PALE = (240, 230, 203)
MUTED = (86, 99, 91)
WHITE = (255, 255, 255)


def font(path, size):
    return ImageFont.truetype(path, size)


def center(draw, y, text, fnt, fill, stroke=0, stroke_fill=None):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill,
              stroke_width=stroke, stroke_fill=stroke_fill or fill)


def make_qr(url, size):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2, box_size=10)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=GREEN, back_color=WHITE).convert("RGB")
    mods = qr.modules_count + 2 * qr.border
    target = (size // mods) * mods
    img = img.resize((target, target), Image.NEAREST)
    return img


def build(url, title, date_line, tip, out_name):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # 테두리 (바깥 굵은 선 · 안쪽 가는 선)
    d.rounded_rectangle((34, 34, W - 34, H - 34), radius=28, outline=GOLD, width=4)
    d.rounded_rectangle((50, 50, W - 50, H - 50), radius=18, outline=GOLD_LIGHT, width=2)

    # 교회 로고
    logo = Image.open(SITE / "images" / "church-logo.png").convert("RGBA").resize((100, 100), Image.LANCZOS)
    bg = Image.new("RGBA", (100, 100), WHITE + (255,))
    bg.alpha_composite(logo)
    img.paste(bg.convert("RGB"), ((W - 100) // 2, 68))

    # 교회명 · 표어
    center(d, 176, "순천하늘향기교회", font(SERIF, 50), GREEN_DEEP, stroke=1, stroke_fill=GREEN_DEEP)
    center(d, 246, "2026 표어 · 사람을 세우는 공동체", font(SANS, 22), GOLD_DARK)

    # 제목 · 날짜
    center(d, 286, title, font(SERIF, 44), GREEN, stroke=1, stroke_fill=GREEN)
    center(d, 352, date_line, font(SANS, 25), MUTED)

    # QR 흰 박스
    box = 616
    bx, by = (W - box) // 2, 396
    d.rounded_rectangle((bx, by, bx + box, by + box), radius=30, fill=WHITE, outline=GOLD_LIGHT, width=3)
    qr = make_qr(url, box - 84)
    img.paste(qr, (bx + (box - qr.width) // 2, by + (box - qr.height) // 2))

    # URL · 안내 · 주소
    site_line = url.replace("https://", "").rstrip("/")
    center(d, 1030, site_line, font(SANS, 34), GOLD_DARK, stroke=1, stroke_fill=GOLD_DARK)
    center(d, 1082, tip, font(SANS, 24), GREEN_SOFT)
    center(d, 1122, "전남 순천시 삼산로 102 송암빌딩 3층 · 010-6644-2326 · 070-4843-7505", font(SANS, 20), MUTED)

    path = OUT / out_name
    img.save(path, "PNG", optimize=True)
    print("wrote", path, img.size)


if __name__ == "__main__":
    build(
        "https://schfch.kr/jubo/",
        "주일 웹 주보",
        "2026년 12월 20일 주일 · 제10권 51호 · 대림절 넷째 주일",
        "휴대폰 카메라로 QR을 비추면 주보가 바로 열립니다",
        "schfch-jubo-qr.png",
    )
    build(
        "https://schfch.kr/jubo/christmas/",
        "성탄축하예배 순서지",
        "2026년 12월 25일(금) 오전 11시 · 촛불과 말씀의 낭독 예배",
        "휴대폰 카메라로 QR을 비추면 순서지가 바로 열립니다",
        "schfch-jubo-christmas-qr.png",
    )
