import pygame
import core
from modules.sprites import load_svg_image

pygame.init()
screen = pygame.display.set_mode(core.SCREENSIZE)

print('Testing dino.svg...')
img = load_svg_image(core.IMAGE_PATHS['dino'][0])
print(f'  Size: {img.get_size()}')

print('Testing ground...')
img = load_svg_image(core.IMAGE_PATHS['ground'], (2400, 48))
print(f'  Size: {img.get_size()}')

print('Testing cactus images...')
for path in core.IMAGE_PATHS['cacti'][:3]:
    img = load_svg_image(path)
    print(f'  {path.split("/")[-1]}: {img.get_size()}')

print('Testing ptera...')
img = load_svg_image(core.IMAGE_PATHS['ptera'])
print(f'  Size: {img.get_size()}')

print('All tests passed!')
pygame.quit()
