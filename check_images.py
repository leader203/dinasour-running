import pygame
import io
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPM
import core

pygame.init()
_ = pygame.display.set_mode((400, 300))

def load_svg_raw(path):
    drawing = svg2rlg(path)
    return drawing.width, drawing.height

print("=== SVG原始尺寸 ===")
w, h = load_svg_raw(core.IMAGE_PATHS['dino'][0])
print(f"dino.svg: {w:.1f}x{h:.1f} -> 每帧: {w/5:.1f}x{h:.1f}")

w, h = load_svg_raw(core.IMAGE_PATHS['dino'][1])
print(f"dino_ducking.svg: {w:.1f}x{h:.1f} -> 每帧: {w/2:.1f}x{h:.1f}")

w, h = load_svg_raw(core.IMAGE_PATHS['ptera'])
print(f"ptera.svg: {w:.1f}x{h:.1f} -> 每帧: {w/2:.1f}x{h:.1f}")

for path in core.IMAGE_PATHS['cacti']:
    w, h = load_svg_raw(path)
    name = path.split('\\')[-1]
    print(f"{name}: {w:.1f}x{h:.1f}")

w, h = load_svg_raw(core.IMAGE_PATHS['ground'])
print(f"ground.svg: {w:.1f}x{h:.1f}")

w, h = load_svg_raw(core.IMAGE_PATHS['cloud'])
print(f"cloud.svg: {w:.1f}x{h:.1f}")

w, h = load_svg_raw(core.IMAGE_PATHS['replay'])
print(f"replay.svg: {w:.1f}x{h:.1f}")

pygame.quit()
