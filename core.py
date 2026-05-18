import os

# 游戏窗口配置
SCREENSIZE = (1200, 600)   # 窗口宽度和高度
FPS = 60                   # 游戏帧率

# 音频资源路径
AUDIO_PATHS = {
    'die': os.path.join(os.getcwd(), 'resources/audios/die.wav'),
    'jump': os.path.join(os.getcwd(), 'resources/audios/jump.wav'),
    'point': os.path.join(os.getcwd(), 'resources/audios/point.wav')
}
# 图片资源路径
IMAGE_PATHS = {
    'cacti': [
        os.path.join(os.getcwd(), 'resources/images/cacti-big-cropped.svg'),
        os.path.join(os.getcwd(), 'resources/images/cacti-big-cropped (1).svg'),
        os.path.join(os.getcwd(), 'resources/images/cacti-big-cropped (2).svg'),
        os.path.join(os.getcwd(), 'resources/images/cacti-big-cropped (3).svg'),
        os.path.join(os.getcwd(), 'resources/images/cacti-small-cropped.svg'),
        os.path.join(os.getcwd(), 'resources/images/cacti-small-cropped (1).svg'),
        os.path.join(os.getcwd(), 'resources/images/cacti-small-cropped (2).svg')
    ],
    'cloud': os.path.join(os.getcwd(), 'resources/images/cloud.svg'),
    'dino': [
        os.path.join(os.getcwd(), 'resources/images/dino.svg'),
        os.path.join(os.getcwd(), 'resources/images/dino_ducking.svg')
    ],
    'ground': os.path.join(os.getcwd(), 'resources/images/ground-4x.svg'),
    'ptera': os.path.join(os.getcwd(), 'resources/images/ptera.svg'),
    'replay': os.path.join(os.getcwd(), 'resources/images/replay.svg')
}
# 字体资源路径
FONT_PATHS = {
    'joystix': os.path.join(os.getcwd(), 'resources/fonts/JoystixMonospace-Regular.ttf')
}

# 颜色定义
BACKGROUND_COLOR = (235, 235, 235)  # 浅灰色背景
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
