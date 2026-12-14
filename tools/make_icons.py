#!/usr/bin/env python3
"""보험금 청구 도우미 앱 아이콘 생성.

방패 + 체크 심볼. 512px 마스터를 4배 슈퍼샘플링으로 그린 뒤 축소해
icon-512.png / icon-192.png / apple-touch-icon.png(180) 를 만든다.
"""
import math
from PIL import Image, ImageDraw

OUT = __file__.rsplit("/tools/", 1)[0]
S = 512          # 최종 크기
K = 4            # 슈퍼샘플 배율
SS = S * K

BG_TOP = (18, 106, 95)
BG_BOT = (10, 58, 51)
CREAM = (247, 242, 231)
CHECK = (15, 81, 72)


def grad(size, top, bot):
    img = Image.new("RGB", (size, size), top)
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / (size - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (size, y)], fill=c)
    return img


def shield_points(x0, y0, x1, y1, r_top, r_bottom):
    """위 모서리가 둥근 방패 형태의 외곽 점 목록."""
    cx = (x0 + x1) / 2
    w = x1 - x0
    h = y1 - y0
    shoulder = y0 + h * 0.42   # 곧게 내려오는 옆면이 끝나는 높이
    pts = []

    # 왼쪽 위 둥근 모서리
    for i in range(0, 16):
        a = math.pi + (math.pi / 2) * (i / 15)
        pts.append((x0 + r_top + r_top * math.cos(a), y0 + r_top + r_top * math.sin(a)))
    # 위쪽 변
    pts.append((x1 - r_top, y0))
    # 오른쪽 위 둥근 모서리
    for i in range(0, 16):
        a = -math.pi / 2 + (math.pi / 2) * (i / 15)
        pts.append((x1 - r_top + r_top * math.cos(a), y0 + r_top + r_top * math.sin(a)))
    # 오른쪽 옆면
    pts.append((x1, shoulder))
    # 오른쪽 아래 곡선 → 아래 꼭짓점
    for i in range(1, 41):
        t = i / 40
        # quadratic bezier (x1, shoulder) -> ctrl (x1, y1-r_bottom) -> (cx, y1)
        p0 = (x1, shoulder)
        p1 = (x1 - w * 0.06, y1 - r_bottom)
        p2 = (cx, y1)
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    # 왼쪽 아래 곡선 (역순)
    for i in range(39, 0, -1):
        t = i / 40
        p0 = (x0, shoulder)
        p1 = (x0 + w * 0.06, y1 - r_bottom)
        p2 = (cx, y1)
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    pts.append((x0, shoulder))
    return pts


def draw_check(d, cx, cy, size, width, color):
    """둥근 끝의 체크 표시."""
    w = width
    pts = [
        (cx - size * 0.42, cy + size * 0.02),
        (cx - size * 0.10, cy + size * 0.34),
        (cx + size * 0.45, cy - size * 0.33),
    ]
    d.line(pts, fill=color, width=w, joint="curve")
    r = w / 2
    for (x, y) in (pts[0], pts[2]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def build_master(sym=1.0):
    img = grad(SS, BG_TOP, BG_BOT).convert("RGBA")
    d = ImageDraw.Draw(img)

    # 은은한 하이라이트 (부드럽게 번져 가장자리가 보이지 않게)
    from PIL import ImageFilter
    glow = Image.new("L", (SS, SS), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-SS * 0.30, -SS * 0.60, SS * 0.80, SS * 0.42], fill=30)
    glow = glow.filter(ImageFilter.GaussianBlur(0.10 * SS))
    img = Image.composite(Image.new("RGBA", (SS, SS), (255, 255, 255, 255)), img, glow)
    d = ImageDraw.Draw(img)

    # 방패 (중앙, 안전 영역 안)
    sw = 0.60 * SS * sym
    sh = 0.68 * SS * sym
    x0 = (SS - sw) / 2
    x1 = x0 + sw
    y0 = (SS - sh) / 2
    y1 = y0 + sh
    pts = shield_points(x0, y0, x1, y1, r_top=0.11 * SS, r_bottom=0.22 * SS)

    # 방패 뒤 그림자
    shadow = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.polygon([(x + 0.012 * SS, y + 0.020 * SS) for (x, y) in pts], fill=(0, 0, 0, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(0.014 * SS))
    img.alpha_composite(shadow)
    d = ImageDraw.Draw(img)

    d.polygon(pts, fill=CREAM)

    # 방패 안 체크
    draw_check(d, (x0 + x1) / 2, y0 + sh * 0.47, size=0.34 * SS, width=int(0.062 * SS), color=CHECK)

    return img


def main():
    master = build_master()
    master.resize((512, 512), Image.LANCZOS).save(f"{OUT}/icon-512.png", optimize=True)
    master.resize((192, 192), Image.LANCZOS).save(f"{OUT}/icon-192.png", optimize=True)
    master.resize((180, 180), Image.LANCZOS).save(f"{OUT}/apple-touch-icon.png", optimize=True)
    # maskable: 안전 원(지름 80%) 안에 심볼이 들어오도록 축소
    build_master(sym=0.80).resize((512, 512), Image.LANCZOS).save(f"{OUT}/icon-maskable-512.png", optimize=True)
    print("ok")


if __name__ == "__main__":
    main()
