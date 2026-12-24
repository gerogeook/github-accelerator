#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成GitHub加速工具图标"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_icon():
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 深色圆形背景（GitHub品牌色 #24292e）
    margin = 8
    draw.ellipse([margin, margin, size - margin, size - margin], fill=(36, 41, 46, 255))

    # 绘制简化版GitHub猫头鹰轮廓
    cx, cy = size // 2, size // 2 + 5
    head_r = 52

    # 头部
    draw.ellipse([cx - head_r, cy - head_r, cx + head_r, cy + head_r],
                 fill=(255, 255, 255, 255))

    # 左耳
    draw.polygon([(cx - 38, cy - 45), (cx - 52, cy - 78), (cx - 18, cy - 60)],
                 fill=(255, 255, 255, 255))
    # 右耳
    draw.polygon([(cx + 38, cy - 45), (cx + 52, cy - 78), (cx + 18, cy - 60)],
                 fill=(255, 255, 255, 255))

    # 眼睛
    eye_r = 9
    draw.ellipse([cx - 24 - eye_r, cy - 12 - eye_r, cx - 24 + eye_r, cy - 12 + eye_r],
                 fill=(36, 41, 46, 255))
    draw.ellipse([cx + 24 - eye_r, cy - 12 - eye_r, cx + 24 + eye_r, cy - 12 + eye_r],
                 fill=(36, 41, 46, 255))

    # 身体（小圆弧）
    body_w = 70
    body_h = 35
    draw.rounded_rectangle([cx - body_w // 2, cy + 30, cx + body_w // 2, cy + 30 + body_h],
                           radius=15, fill=(255, 255, 255, 255))

    # 保存为ICO（多尺寸）
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
    img.save(icon_path, format='ICO',
             sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print(f"图标已生成: {icon_path}")
    return icon_path


if __name__ == "__main__":
    create_icon()
