#!/usr/bin/env python3
"""앱 아이콘 생성 (표준 라이브러리만 사용).
둥근 사각형 복숭아색 배경 + 흰 하트. 결과: PNG 4종."""
import struct, zlib

def heart_inside(X, Y):
    # 하트 음함수: (x^2+y^2-1)^3 - x^2*y^3 <= 0
    return (X*X + Y*Y - 1)**3 - X*X * (Y**3) <= 0

def lerp(a, b, t):
    return int(round(a + (b - a) * t))

def make_png(size, maskable=False):
    r = 0.0 if maskable else size * 0.22
    # 배경 그라디언트 색 (top-left -> bottom-right)
    c0 = (240, 164, 143)  # #f0a48f
    c1 = (232, 146, 124)  # #e8927c
    bg = (251, 247, 242)  # 캔버스 밖(투명 대신 앱 배경색)
    cx = size / 2.0
    cy = size * 0.46
    scale = size * (0.30 if maskable else 0.34)

    rows = bytearray()
    for py in range(size):
        rows.append(0)  # filter type 0
        for px in range(size):
            # 둥근 사각형 마스크
            inside_rect = True
            if r > 0:
                dx = dy = 0
                if px < r and py < r:
                    dx, dy = r - px, r - py
                elif px > size - r and py < r:
                    dx, dy = px - (size - r), r - py
                elif px < r and py > size - r:
                    dx, dy = r - px, py - (size - r)
                elif px > size - r and py > size - r:
                    dx, dy = px - (size - r), py - (size - r)
                if dx*dx + dy*dy > r*r:
                    inside_rect = False
            if not inside_rect:
                rows += bytes((bg[0], bg[1], bg[2], 0))  # 투명
                continue
            # 배경 그라디언트
            t = (px + py) / (2.0 * size)
            R, G, B = lerp(c0[0], c1[0], t), lerp(c0[1], c1[1], t), lerp(c0[2], c1[2], t)
            # 하트 (안티앨리어싱: 4x 슈퍼샘플)
            hits = 0
            for sxo in (0.25, 0.75):
                for syo in (0.25, 0.75):
                    X = (px + sxo - cx) / scale
                    Y = (cy - (py + syo)) / scale
                    if heart_inside(X, Y):
                        hits += 1
            if hits:
                a = hits / 4.0
                R = lerp(R, 255, a); G = lerp(G, 255, a); B = lerp(B, 255, a)
            rows += bytes((R, G, B, 255))

    def chunk(typ, data):
        return (struct.pack(">I", len(data)) + typ + data +
                struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff))

    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(rows), 9)
    return sig + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")

for sz, name, mask in [(180,"icon-180.png",False),(192,"icon-192.png",False),
                       (512,"icon-512.png",False),(512,"icon-512-maskable.png",True)]:
    with open(name, "wb") as f:
        f.write(make_png(sz, mask))
    print("wrote", name)
