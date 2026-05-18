import random
import pygame
import os


# 全局图片缓存
_image_cache = {}


def load_svg(path, size=None):
    """加载SVG图片并转换为Pygame Surface"""
    cache_key = (path, size)
    if cache_key in _image_cache:
        return _image_cache[cache_key]
    
    # pygame 2.x 支持直接加载SVG
    surface = pygame.image.load(path)
    
    # 转换为带透明通道的surface
    surface = surface.convert_alpha()
    
    if size:
        surface = pygame.transform.scale(surface, size)
    
    _image_cache[cache_key] = surface
    return surface


def preload_resources(image_paths):
    """预加载所有资源到缓存"""
    load_svg(image_paths['dino'][0])
    load_svg(image_paths['dino'][1])
    load_svg(image_paths['ground'])
    load_svg(image_paths['cloud'])
    for path in image_paths['cacti']:
        load_svg(path)
    load_svg(image_paths['ptera'])
    load_svg(image_paths['replay'])


class Dinosaur(pygame.sprite.Sprite):
    """恐龙角色类"""
    def __init__(self, imagepaths, position=(40, 560), size=[(66, 70), (88, 70)], **kwargs):
        pygame.sprite.Sprite.__init__(self)

        self.images = []
        image = load_svg(imagepaths[0])
        for i in range(5):
            frame = image.subsurface((i * 44, 0), (44, 47))
            frame = pygame.transform.scale(frame, size[0])
            self.images.append(frame)
        
        image = load_svg(imagepaths[1])
        for i in range(2):
            frame = image.subsurface((i * 59, 0), (59, 47))
            frame = pygame.transform.scale(frame, size[1])
            self.images.append(frame)

        self.image_idx = 0
        self.image = self.images[self.image_idx]
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.bottom = position
        self.mask = pygame.mask.from_surface(self.image)

        self.init_position = position
        self.refresh_rate = 5
        self.refresh_counter = 0
        self.speed = 14
        self.gravity = 0.5
        self.is_jumping = False
        self.is_ducking = False
        self.is_dead = False
        self.movement = [0, 0]

    def jump(self, sounds):
        if not self.is_jumping and not self.is_dead and not self.is_ducking:
            self.is_jumping = True
            self.movement[1] = -self.speed
            if sounds and 'jump' in sounds:
                sounds['jump'].play()

    def duck(self):
        if not self.is_jumping and not self.is_dead:
            self.is_ducking = True

    def unduck(self):
        self.is_ducking = False

    def die(self, sounds):
        self.is_dead = True
        if sounds and 'die' in sounds:
            sounds['die'].play()

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def loadImage(self):
        self.image = self.images[self.image_idx]
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        if self.is_dead:
            return

        if self.is_jumping:
            self.movement[1] += self.gravity
            self.rect.bottom += self.movement[1]
            if self.rect.bottom >= self.init_position[1]:
                self.rect.bottom = self.init_position[1]
                self.is_jumping = False
                self.movement[1] = 0

        self.refresh_counter += 1
        if self.refresh_counter >= self.refresh_rate:
            self.refresh_counter = 0
            if self.is_ducking:
                self.image_idx = 5 + (self.image_idx - 5 + 1) % 2 if self.image_idx >= 5 else 5
            else:
                self.image_idx = (self.image_idx + 1) % 5
            self.loadImage()


class Cactus(pygame.sprite.Sprite):
    """仙人掌障碍物类"""
    def __init__(self, imagepaths, position=(1200, 565), sizes=[(50, 50), (35, 35)], **kwargs):
        pygame.sprite.Sprite.__init__(self)

        # 随机选择一个仙人掌图片
        chosen_path = random.choice(imagepaths)
        img = load_svg(chosen_path)
        
        # 根据图片名称和随机因素决定大小
        if 'small' in chosen_path:
            # 小仙人掌有50%概率变大
            if random.random() < 0.5:
                size = (45, 45)
            else:
                size = sizes[1]
        else:
            # 大仙人掌有30%概率变得更大
            if random.random() < 0.3:
                size = (60, 60)
            else:
                size = sizes[0]
        
        self.image = pygame.transform.scale(img, size)
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.bottom = position
        self.mask = pygame.mask.from_surface(self.image)

        self.speed = -10

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def update(self):
        self.rect.left += self.speed
        if self.rect.right < 0:
            self.kill()


class Ptera(pygame.sprite.Sprite):
    """翼龙障碍物类"""
    def __init__(self, imagepath, position, size=(35, 32), **kwargs):
        pygame.sprite.Sprite.__init__(self)

        image = load_svg(imagepath)
        self.images = []
        for i in range(2):
            frame = image.subsurface((i * 23, 0), (23, 21))
            frame = pygame.transform.scale(frame, size)
            self.images.append(frame)
        
        self.image_idx = 0
        self.image = self.images[self.image_idx]
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.centery = position
        self.mask = pygame.mask.from_surface(self.image)

        self.speed = -10
        self.refresh_rate = 10
        self.refresh_counter = 0

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def update(self):
        self.rect.left += self.speed
        self.refresh_counter += 1
        if self.refresh_counter >= self.refresh_rate:
            self.refresh_counter = 0
            self.image_idx = (self.image_idx + 1) % len(self.images)
            self.loadImage()
        if self.rect.right < 0:
            self.kill()

    def loadImage(self):
        self.image = self.images[self.image_idx]
        self.mask = pygame.mask.from_surface(self.image)


class Ground(pygame.sprite.Sprite):
    """地面类"""
    def __init__(self, imagepath, position, **kwargs):
        pygame.sprite.Sprite.__init__(self)
        
        self.image = load_svg(imagepath)
        scale = 2400 / self.image.get_width()
        new_height = int(self.image.get_height() * scale)
        self.image = pygame.transform.scale(self.image, (2400, new_height))
        
        self.rect1 = self.image.get_rect()
        self.rect1.left, self.rect1.top = position
        self.rect2 = self.image.get_rect()
        self.rect2.left, self.rect2.top = self.rect1.right, position[1]
        
        self.speed = -10

    def update(self):
        self.rect1.left += self.speed
        self.rect2.left += self.speed
        if self.rect1.right <= 0:
            self.rect1.left = self.rect2.right
        if self.rect2.right <= 0:
            self.rect2.left = self.rect1.right

    def draw(self, screen):
        screen.blit(self.image, self.rect1)
        screen.blit(self.image, self.rect2)


class Cloud(pygame.sprite.Sprite):
    """云朵类"""
    def __init__(self, imagepath, position, size=(44, 15), **kwargs):
        pygame.sprite.Sprite.__init__(self)
        
        self.image = load_svg(imagepath, size)
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.top = position
        
        self.speed = -1

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def update(self):
        self.rect.left += self.speed
        if self.rect.right < 0:
            self.kill()


class Scoreboard(pygame.sprite.Sprite):
    """计分板类"""
    def __init__(self, score, fontpath, position, is_highest=False):
        pygame.sprite.Sprite.__init__(self)
        
        self.font = pygame.font.Font(fontpath, 30)
        if is_highest:
            text = f"HI {str(score).zfill(5)}"
        else:
            text = str(score).zfill(5)
        
        self.image = self.font.render(text, True, (0, 0, 0))
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.top = position

    def draw(self, screen):
        screen.blit(self.image, self.rect)
