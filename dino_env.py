import pygame
import random
import numpy as np
import core
from modules.sprites import Dinosaur, Cactus, Ptera, Ground, load_svg, preload_resources


class DinoGameEnv:
    """游戏环境类"""
    
    def __init__(self, render=False):
        self.render = render
        if render:
            pygame.init()
            self.screen = pygame.display.set_mode(core.SCREENSIZE)
            pygame.display.set_caption('Dino Rush - AI Training')
            self.clock = pygame.time.Clock()
        
        preload_resources(core.IMAGE_PATHS)
        
        self.ground_y = 565
        self.base_speed = -8
        self.speed = self.base_speed
        self.reset()
    
    def reset(self):
        """重置游戏"""
        self.dino = Dinosaur(core.IMAGE_PATHS['dino'])
        self.ground = Ground(core.IMAGE_PATHS['ground'], position=(0, self.ground_y))
        self.cacti = pygame.sprite.Group()
        self.pteras = pygame.sprite.Group()
        
        self.score = 0
        self.done = False
        self.frame = 0
        self.obstacle_timer = 0
        self.speed = self.base_speed
        self.ground.speed = self.speed
        
        self.obstacles_passed = 0
        self.last_dino_y = self.dino.rect.bottom
        
        return self._get_state()
    
    def _get_state(self):
        """获取状态向量 - 7维"""
        obstacles = list(self.cacti.sprites()) + list(self.pteras.sprites())
        obstacles_sorted = sorted(obstacles, key=lambda x: x.rect.left)
        
        dino_x = self.dino.rect.right
        dino_y = self.dino.rect.bottom
        dino_vel_y = self.dino.movement[1]
        
        state = []
        
        state.append((dino_y - self.ground_y) / 100.0)
        
        state.append(dino_vel_y / 15.0)
        
        if len(obstacles_sorted) >= 1:
            obs1 = obstacles_sorted[0]
            dist = (obs1.rect.left - dino_x) / 600.0
            state.append(max(0.0, min(1.0, dist)))
            
            if isinstance(obs1, Cactus):
                state.append(0.0)
                state.append(obs1.rect.height / 60.0)
            else:
                state.append(1.0)
                state.append((self.ground_y - obs1.rect.centery) / 100.0)
        else:
            state.append(1.0)
            state.append(0.0)
            state.append(0.0)
        
        if len(obstacles_sorted) >= 2:
            obs2 = obstacles_sorted[1]
            dist2 = (obs2.rect.left - dino_x) / 600.0
            state.append(max(0.0, min(1.0, dist2)))
        else:
            state.append(1.0)
        
        state.append(abs(self.speed) / 15.0)
        
        return np.array(state, dtype=np.float32)
    
    def step(self, action):
        """执行动作"""
        self._apply_action(action)
        
        self.dino.update()
        self.ground.update()
        self.cacti.update()
        self.pteras.update()
        
        self._clean_obstacles()
        self._generate_obstacles()
        
        self.score += 1
        if self.score % 1000 == 0 and self.score > 0:
            self.speed -= 0.5
            self.ground.speed = self.speed
            for c in self.cacti:
                c.speed = self.speed
            for p in self.pteras:
                p.speed = self.speed
        
        passed_this_frame = self._check_obstacles_passed()
        if passed_this_frame:
            self.obstacles_passed += 1
        
        if self._check_collision():
            self.dino.is_dead = True
            self.done = True
        
        reward = self._calculate_reward(action, passed_this_frame)
        
        if self.render:
            self._render()
        
        self.frame += 1
        self.last_dino_y = self.dino.rect.bottom
        
        next_state = self._get_state() if not self.done else np.zeros(7, dtype=np.float32)
        return next_state, reward, self.done, {
            'score': self.score,
            'obstacles_passed': self.obstacles_passed
        }
    
    def _apply_action(self, action):
        """执行动作"""
        if action == 0:
            self.dino.unduck()
        elif action == 1:
            self.dino.jump({})
        elif action == 2:
            if not self.dino.is_jumping:
                self.dino.duck()
    
    def _check_obstacles_passed(self):
        """检查是否通过障碍物"""
        dino_x = self.dino.rect.right
        
        for c in self.cacti:
            if c.rect.right < dino_x and not getattr(c, 'passed', False):
                c.passed = True
                return True
        
        for p in self.pteras:
            if p.rect.right < dino_x and not getattr(p, 'passed', False):
                p.passed = True
                return True
        
        return False
    
    def _clean_obstacles(self):
        """清理越界障碍物"""
        for c in list(self.cacti):
            if c.rect.right < -100:
                self.cacti.remove(c)
        for p in list(self.pteras):
            if p.rect.right < -100:
                self.pteras.remove(p)
    
    def _generate_obstacles(self):
        """生成障碍物"""
        self.obstacle_timer += 1
        
        min_gap = int(max(30, 60 - abs(self.speed)))
        max_gap = int(max(80, 120 - abs(self.speed)))
        
        if self.obstacle_timer > random.randint(min_gap, max_gap):
            self.obstacle_timer = 0
            if random.random() < 0.75:
                cactus = Cactus(core.IMAGE_PATHS['cacti'],
                               position=(core.SCREENSIZE[0] + 50, self.ground_y))
                cactus.speed = self.speed
                cactus.passed = False
                self.cacti.add(cactus)
            else:
                y_pos = random.choice([self.ground_y - 100, self.ground_y - 70, self.ground_y - 40])
                ptera = Ptera(core.IMAGE_PATHS['ptera'],
                             position=(core.SCREENSIZE[0] + 50, y_pos))
                ptera.speed = self.speed
                ptera.passed = False
                self.pteras.add(ptera)
    
    def _check_collision(self):
        """检测碰撞"""
        for c in self.cacti:
            if pygame.sprite.collide_mask(self.dino, c):
                return True
        for p in self.pteras:
            if pygame.sprite.collide_mask(self.dino, p):
                return True
        return False
    
    def _calculate_reward(self, action, passed_obstacle):
        """计算奖励"""
        if self.done:
            return -1.0
        
        if passed_obstacle:
            return 1.0
        
        if self.dino.is_ducking:
            obstacles = list(self.cacti.sprites()) + list(self.pteras.sprites())
            obstacles_sorted = sorted(obstacles, key=lambda x: x.rect.left)
            
            need_duck = False
            for obs in obstacles_sorted:
                dist = obs.rect.left - self.dino.rect.right
                if 0 < dist < 200:
                    if isinstance(obs, Ptera) and obs.rect.centery > self.ground_y - 80:
                        need_duck = True
                        break
            
            if not need_duck:
                return -0.01
        
        return 0.001
    
    def _render(self):
        """渲染画面"""
        self.screen.fill(core.BACKGROUND_COLOR)
        self.ground.draw(self.screen)
        self.dino.draw(self.screen)
        self.cacti.draw(self.screen)
        self.pteras.draw(self.screen)
        
        font = pygame.font.Font(core.FONT_PATHS['joystix'], 30)
        score_text = font.render(f"Score: {self.score}", True, core.BLACK)
        self.screen.blit(score_text, (20, 20))
        
        passed_text = font.render(f"Passed: {self.obstacles_passed}", True, core.BLACK)
        self.screen.blit(passed_text, (20, 55))
        
        pygame.display.flip()
        self.clock.tick(60)
    
    def close(self):
        """关闭环境"""
        if self.render:
            pygame.quit()
