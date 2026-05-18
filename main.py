import core
import sys
import time
import random
import pygame
import sqlite3
import os
from modules.sprites import Dinosaur, Cactus, Ptera, Ground, Cloud, preload_resources
from modules.interface import GameStartInterface, GameEndInterface, ModeSelectInterface


def ai_demo():
    """AI演示模式 - 观看训练好的AI玩游戏"""
    model_path = "dino_model_best.pt"
    if not os.path.exists(model_path):
        print("未找到AI模型文件！请先进行AI训练。")
        return
    
    import torch
    from dqn_agent import DQNAgent
    from dino_env import DinoGameEnv
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    agent = DQNAgent(device=device)
    agent.load(model_path)
    agent.epsilon = 0
    
    env = DinoGameEnv(render=True)
    state = env.reset()
    done = False
    obstacles_passed = 0
    
    print("AI演示模式 - 按ESC或关闭窗口退出")
    
    while not done:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    done = True
        
        if not done:
            action = agent.act(state, training=False)
            state, _, done, info = env.step(action)
            obstacles_passed = info['obstacles_passed']
    
    env.close()
    print(f"AI演示结束: 通过 {obstacles_passed} 个障碍, 得分 {info['score']}")


def main(highest_score):
    """
    游戏主函数
    Args:
        highest_score (int): 历史最高分
    Returns:
        tuple: (是否继续游戏, 当前最高分)
    """
    screen = pygame.display.get_surface()
    
    sounds = {}
    for key, path in core.AUDIO_PATHS.items():
        try:
            sounds[key] = pygame.mixer.Sound(path)
        except Exception as e:
            print(f"Warning: Could not load sound {key}: {e}")
    
    GameStartInterface(screen, sounds, core)

    # 初始化游戏对象
    score = 0
    game_speed = 10
    dino = Dinosaur(core.IMAGE_PATHS['dino'])
    ground = Ground(core.IMAGE_PATHS['ground'], position=(0, int(core.SCREENSIZE[1] * 0.93)))

    # 创建精灵组管理障碍物
    cloud_sprites_group = pygame.sprite.Group()
    cactus_sprites_group = pygame.sprite.Group()
    ptera_sprites_group = pygame.sprite.Group()

    # 游戏计时器
    add_obstacle_timer = 0
    score_timer = 0
    cloud_timer = 0
    clock = pygame.time.Clock()

    # 实现游戏主循环
    while True:
        # 1. 事件处理
        for event in pygame.event.get():
            # 处理退出事件
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            # 处理跳跃事件（空格键或上箭头）
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    dino.jump(sounds)
                # 处理下蹲事件（下箭头）
                elif event.key == pygame.K_DOWN:
                    dino.duck()
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN:
                    dino.unduck()

        # 2. 清空屏幕
        screen.fill(core.BACKGROUND_COLOR)

        # 3. 生成云朵
        # 随机生成云朵，最多5个
        cloud_timer += 1
        if cloud_timer >= random.randint(100, 200) and len(cloud_sprites_group) < 5:
            cloud_timer = 0
            cloud = Cloud(core.IMAGE_PATHS['cloud'],
                         (core.SCREENSIZE[0], random.randint(50, 200)))
            cloud_sprites_group.add(cloud)

        # 4. 生成障碍物
        # 根据计时器随机生成仙人掌或翼龙
        # 提示：80%概率生成仙人掌，20%概率生成翼龙
        add_obstacle_timer += 1
        if add_obstacle_timer >= random.randint(60, 150):
            add_obstacle_timer = 0
            rand_val = random.random()
            if rand_val < 0.8:
                cactus_y = 565
                cactus = Cactus(core.IMAGE_PATHS['cacti'],
                               (core.SCREENSIZE[0], cactus_y))
                cactus.speed = -game_speed
                cactus_sprites_group.add(cactus)
            else:
                ptera_y = random.choice([480, 510, 540])
                ptera = Ptera(core.IMAGE_PATHS['ptera'],
                            (core.SCREENSIZE[0], ptera_y))
                ptera.speed = -game_speed
                ptera_sprites_group.add(ptera)

        # 5. 更新所有游戏对象
        # 更新恐龙、地面、云朵、障碍物
        dino.update()
        ground.update()
        cloud_sprites_group.update()
        cactus_sprites_group.update()
        ptera_sprites_group.update()

        # 6. 计分逻辑
        # 实现分数递增，每100分播放音效，每1000分提升游戏速度
        score_timer += 1
        if score_timer >= 6:
            score_timer = 0
            score += 1
            if score % 100 == 0:
                if sounds.get('point'):
                    sounds['point'].play()
                if score % 1000 == 0:
                    game_speed += 1

        # 7. 碰撞检测
        # 检测恐龙与仙人掌、翼龙的碰撞
        for cactus in cactus_sprites_group:
            if pygame.sprite.collide_mask(dino, cactus):
                dino.die(sounds)
                break
        for ptera in ptera_sprites_group:
            if pygame.sprite.collide_mask(dino, ptera):
                dino.die(sounds)
                break

        # 8. 绘制所有元素
        # 按层次绘制云朵、地面、障碍物、恐龙、计分板
        cloud_sprites_group.draw(screen)
        ground.draw(screen)
        cactus_sprites_group.draw(screen)
        ptera_sprites_group.draw(screen)
        dino.draw(screen)
        
        # 绘制计分板
        score_font = pygame.font.Font(core.FONT_PATHS['joystix'], 36)
        score_text = score_font.render(str(score).zfill(5), True, core.BLACK)
        screen.blit(score_text, (core.SCREENSIZE[0] - 160, 25))
        
        if highest_score > 0:
            hi_text = score_font.render(f"HI {str(highest_score).zfill(5)}", True, core.BLACK)
            screen.blit(hi_text, (core.SCREENSIZE[0] - 340, 25))

        # 9. 更新显示和控制帧率
        pygame.display.flip()
        clock.tick(core.FPS)

        # 10. 检查游戏结束
        if dino.is_dead:
            # 将分数保存到数据库
            if score > highest_score:
                highest_score = score
            break

    # 显示游戏结束界面
    return GameEndInterface(screen, core, score, highest_score), highest_score


if __name__ == '__main__':
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS record (unix_timestamp INT PRIMARY KEY, score SMALLINT NOT NULL);")
    
    while True:
        pygame.init()
        pygame.mixer.init()
        screen = pygame.display.set_mode(core.SCREENSIZE)
        pygame.display.set_caption('Dino Rush')
        
        preload_resources(core.IMAGE_PATHS)
        
        c.execute("SELECT MAX(score) FROM record;")
        rows = c.fetchall()
        highest_score = 0
        for row in rows:
            hs = row[0]
            if hs and str(hs).isdigit():
                highest_score = hs
        
        mode = ModeSelectInterface(screen, core, highest_score)
        
        if mode == 'train':
            pygame.quit()
            from train import train
            print("开始AI训练...")
            train()
        elif mode == 'demo':
            pygame.quit()
            ai_demo()
        else:
            play_again = True
            while play_again:
                flag, highest_score = main(highest_score)
                if not flag:
                    play_again = False
                else:
                    c.execute("INSERT INTO record (unix_timestamp, score) VALUES (?, ?);",
                              (int(time.time()), highest_score))
                    conn.commit()
            pygame.quit()
    
    conn.commit()
    conn.close()
