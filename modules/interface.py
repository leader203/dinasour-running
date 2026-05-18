import sys
import pygame
from modules.sprites import Dinosaur, load_svg


def GameStartInterface(screen, sounds, cfg):
    """游戏开始界面"""
    title_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 60)
    title_text = title_font.render("D I N O  R U S H", True, cfg.BLACK)
    title_rect = title_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 150))
    
    subtitle_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 20)
    designer_text = subtitle_font.render("DESIGNED BY xxxx", True, cfg.BLACK)
    designer_rect = designer_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 250))
    
    dino = Dinosaur(cfg.IMAGE_PATHS['dino'])
    dino.rect.left = cfg.SCREENSIZE[0] // 2 - dino.rect.width // 2
    dino.rect.bottom = int(cfg.SCREENSIZE[1] * 0.93) + 25
    
    ground_image = load_svg(cfg.IMAGE_PATHS['ground'])
    # 缩放地面
    scale = 2400 / ground_image.get_width()
    new_height = int(ground_image.get_height() * scale)
    ground_image = pygame.transform.scale(ground_image, (2400, new_height))
    ground_rect = ground_image.get_rect()
    ground_rect.left, ground_rect.top = (0, int(cfg.SCREENSIZE[1] * 0.93))
    
    clock = pygame.time.Clock()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    return True
        
        dino.refresh_counter += 1
        if dino.refresh_counter >= dino.refresh_rate:
            dino.refresh_counter = 0
            dino.image_idx = (dino.image_idx + 1) % 5
            dino.loadImage()
        
        ground_rect.left += -10
        if ground_rect.right <= 0:
            ground_rect.left = 0
        
        screen.fill(cfg.BACKGROUND_COLOR)
        screen.blit(ground_image, ground_rect)
        screen.blit(ground_image, (ground_rect.right, ground_rect.top))
        dino.draw(screen)
        screen.blit(title_text, title_rect)
        screen.blit(designer_text, designer_rect)
        
        pygame.display.flip()
        clock.tick(cfg.FPS)


def GameEndInterface(screen, cfg, score, highest_score):
    """游戏结束界面"""
    replay_image = load_svg(cfg.IMAGE_PATHS['replay'], (60, 60))
    replay_rect = replay_image.get_rect()
    replay_rect.center = (cfg.SCREENSIZE[0] // 2, cfg.SCREENSIZE[1] // 2 + 80)
    
    game_over_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 50)
    game_over_text = game_over_font.render("GAME OVER", True, cfg.BLACK)
    game_over_rect = game_over_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 150))
    
    score_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 30)
    score_text = score_font.render(f"SCORE: {score}", True, cfg.BLACK)
    score_rect = score_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 220))
    
    if highest_score > 0 and highest_score != score:
        hi_text = score_font.render(f"HIGH SCORE: {highest_score}", True, cfg.BLACK)
        hi_rect = hi_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 260))
    
    hint_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 18)
    hint_text = hint_font.render("PRESS [SPACE]/[ UP ] TO CONTINUE", True, cfg.BLACK)
    hint_rect = hint_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, cfg.SCREENSIZE[1] // 2 + 150))
    
    clock = pygame.time.Clock()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    return True
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if replay_rect.collidepoint(event.pos):
                    return True
        
        screen.fill(cfg.BACKGROUND_COLOR)
        screen.blit(game_over_text, game_over_rect)
        screen.blit(score_text, score_rect)
        if highest_score > 0 and highest_score != score:
            screen.blit(hi_text, hi_rect)
        screen.blit(hint_text, hint_rect)
        screen.blit(replay_image, replay_rect)
        
        pygame.display.flip()
        clock.tick(cfg.FPS)
