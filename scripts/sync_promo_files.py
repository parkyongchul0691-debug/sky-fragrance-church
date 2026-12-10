# -*- coding: utf-8 -*-
"""documents/odm-2027-recruitment 산출물을 사이트 promo/files/ 로 옮긴다.
   PDF·PNG 는 그대로 복사하고, JPG 썸네일은 기존 파일과 같은 픽셀 크기로 다시 만든다.
"""
import os
import shutil
from PIL import Image

SRC = "/workspace/documents/odm-2027-recruitment"
OUT = os.path.join(SRC, "out")
PREV = os.path.join(SRC, "preview")
DST = "/workspace/documents/sky-fragrance-site/promo/files"

COPIES = {
    "poster_A2.pdf": "poster-a2.pdf",
    "poster_A3.pdf": "poster-a3.pdf",
    "flyer_A4_trifold.pdf": "flyer-a4-trifold.pdf",
    "pamphlet_A4_6p.pdf": "pamphlet-a4-6p.pdf",
    "sns_feed_1080x1080.png": "sns-feed-1080x1080.png",
    "sns_feed_1080x1350.png": "sns-feed-1080x1350.png",
    "sns_story_1_1080x1920.png": "sns-story-1.png",
    "sns_story_2_1080x1920.png": "sns-story-2.png",
    "sns_story_3_1080x1920.png": "sns-story-3.png",
}
for i in range(1, 7):
    COPIES[f"sns_card_{i:02d}_1080x1080.png"] = f"cardnews-{i:02d}.png"

THUMBS = {
    "poster-a2-preview.jpg": os.path.join(PREV, "poster_A2_preview.png"),
    "poster-a3-preview.jpg": os.path.join(PREV, "poster_A3_preview.png"),
    "flyer-outside-preview.jpg": os.path.join(PREV, "flyer_outside_preview.png"),
    "flyer-inside-preview.jpg": os.path.join(PREV, "flyer_inside_preview.png"),
    "sns-thumb-feed-sq.jpg": os.path.join(OUT, "sns_feed_1080x1080.png"),
    "sns-thumb-feed-v.jpg": os.path.join(OUT, "sns_feed_1080x1350.png"),
}
for i in range(1, 4):
    THUMBS[f"sns-thumb-story-{i}.jpg"] = os.path.join(OUT, f"sns_story_{i}_1080x1920.png")
for i in range(1, 7):
    THUMBS[f"cardnews-thumb-{i:02d}.jpg"] = os.path.join(OUT, f"sns_card_{i:02d}_1080x1080.png")

# 새로 만드는 썸네일 (기존 파일이 없어 크기를 직접 정한다)
NEW_THUMBS = {
    f"pamphlet-p{i}-preview.jpg": (os.path.join(PREV, f"pamphlet_p{i}_preview.png"), (360, 509))
    for i in range(1, 7)
}


def main():
    for s, d in COPIES.items():
        shutil.copy2(os.path.join(OUT, s), os.path.join(DST, d))
        print("copy", d)
    for d, s in THUMBS.items():
        target = os.path.join(DST, d)
        size = Image.open(target).size            # 기존 크기 유지 (HTML width/height 와 맞춤)
        im = Image.open(s).convert("RGB")
        w, h = size
        # 비율 유지 + 중앙 크롭
        r = max(w / im.width, h / im.height)
        im2 = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        left = (im2.width - w) // 2
        top = (im2.height - h) // 2
        im2.crop((left, top, left + w, top + h)).save(target, "JPEG", quality=86, optimize=True)
        print("thumb", d, size)
    for d, (s, size) in NEW_THUMBS.items():
        target = os.path.join(DST, d)
        w, h = size
        im = Image.open(s).convert("RGB")
        r = max(w / im.width, h / im.height)
        im2 = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        left = (im2.width - w) // 2
        top = (im2.height - h) // 2
        im2.crop((left, top, left + w, top + h)).save(target, "JPEG", quality=88, optimize=True)
        print("new thumb", d, size)


if __name__ == "__main__":
    main()
