import sys
import pygame
from modules.sprites import Dinosaur, load_svg


def ModeSelectInterface(screen, cfg, highest_score=0):
    """模式选择界面 - 返回 'play', 'train' 或 'demo'"""
    title_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 50)
    title_text = title_font.render("D I N O  R U S H", True, cfg.BLACK)
    title_rect = title_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 70))
    
    hi_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 24)
    hi_text = hi_font.render(f"HI {str(highest_score).zfill(5)}", True, cfg.BLACK)
    hi_rect = hi_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 120))
    
    mode_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 28)
    
    play_text = mode_font.render("PLAY GAME", True, cfg.BLACK)
    play_rect = play_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 220))
    play_box = play_rect.inflate(40, 20)
    
    demo_text = mode_font.render("AI DEMO", True, cfg.BLACK)
    demo_rect = demo_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 300))
    demo_box = demo_rect.inflate(40, 20)
    
    train_text = mode_font.render("AI TRAINING", True, cfg.BLACK)
    train_rect = train_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 380))
    train_box = train_rect.inflate(40, 20)
    
    hint_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 18)
    hint_text = hint_font.render("CLICK TO SELECT MODE", True, cfg.BLACK)
    hint_rect = hint_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 470))
    
    dino = Dinosaur(cfg.IMAGE_PATHS['dino'])
    dino.rect.left = cfg.SCREENSIZE[0] // 2 - dino.rect.width // 2
    dino.rect.bottom = int(cfg.SCREENSIZE[1] * 0.93) + 25
    
    ground_image = load_svg(cfg.IMAGE_PATHS['ground'])
    scale = 2400 / ground_image.get_width()
    new_height = int(ground_image.get_height() * scale)
    ground_image = pygame.transform.scale(ground_image, (2400, new_height))
    ground_rect = ground_image.get_rect()
    ground_rect.left, ground_rect.top = (0, int(cfg.SCREENSIZE[1] * 0.93))
    
    clock = pygame.time.Clock()
    
    while True:
        mouse_pos = pygame.mouse.get_pos()
        play_hover = play_box.collidepoint(mouse_pos)
        demo_hover = demo_box.collidepoint(mouse_pos)
        train_hover = train_box.collidepoint(mouse_pos)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if play_box.collidepoint(event.pos):
                    return 'play'
                elif demo_box.collidepoint(event.pos):
                    return 'demo'
                elif train_box.collidepoint(event.pos):
                    return 'train'
        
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
        
        if highest_score > 0:
            screen.blit(hi_text, hi_rect)
        
        play_color = (100, 100, 100) if play_hover else cfg.BLACK
        demo_color = (100, 100, 100) if demo_hover else cfg.BLACK
        train_color = (100, 100, 100) if train_hover else cfg.BLACK
        
        pygame.draw.rect(screen, play_color, play_box, 3)
        play_text_hover = mode_font.render("PLAY GAME", True, play_color)
        screen.blit(play_text_hover, play_rect)
        
        pygame.draw.rect(screen, demo_color, demo_box, 3)
        demo_text_hover = mode_font.render("AI DEMO", True, demo_color)
        screen.blit(demo_text_hover, demo_rect)
        
        pygame.draw.rect(screen, train_color, train_box, 3)
        train_text_hover = mode_font.render("AI TRAINING", True, train_color)
        screen.blit(train_text_hover, train_rect)
        
        screen.blit(hint_text, hint_rect)
        
        pygame.display.flip()
        clock.tick(cfg.FPS)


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
    """游戏结束界面 - 返回True继续游戏，返回False返回主菜单"""
    replay_image = load_svg(cfg.IMAGE_PATHS['replay'], (50, 50))
    replay_rect = replay_image.get_rect()
    replay_rect.center = (cfg.SCREENSIZE[0] // 2 - 60, cfg.SCREENSIZE[1] // 2 + 80)
    
    game_over_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 50)
    game_over_text = game_over_font.render("GAME OVER", True, cfg.BLACK)
    game_over_rect = game_over_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 150))
    
    score_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 30)
    score_text = score_font.render(f"SCORE: {score}", True, cfg.BLACK)
    score_rect = score_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 220))
    
    if highest_score > 0 and highest_score != score:
        hi_text = score_font.render(f"HIGH SCORE: {highest_score}", True, cfg.BLACK)
        hi_rect = hi_text.get_rect(center=(cfg.SCREENSIZE[0] // 2, 260))
    
    button_font = pygame.font.Font(cfg.FONT_PATHS['joystix'], 20)
    replay_btn_text = button_font.render("REPLAY", True, cfg.BLACK)
    replay_btn_rect = replay_rect.inflate(20, 10)
    
    back_btn_text = button_font.render("MENU", True, cfg.BLACK)
    back_btn_rect = back_btn_text.get_rect(center=(cfg.SCREENSIZE[0] // 2 + 60, cfg.SCREENSIZE[1] // 2 + 80))
    back_btn_box = back_btn_rect.inflate(20, 10)
    
    clock = pygame.time.Clock()
    
    while True:
        mouse_pos = pygame.mouse.get_pos()
        replay_hover = replay_btn_rect.collidepoint(mouse_pos)
        back_hover = back_btn_box.collidepoint(mouse_pos)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if replay_btn_rect.collidepoint(event.pos):
                    return True
                elif back_btn_box.collidepoint(event.pos):
                    return False
        
        screen.fill(cfg.BACKGROUND_COLOR)
        screen.blit(game_over_text, game_over_rect)
        screen.blit(score_text, score_rect)
        if highest_score > 0 and highest_score != score:
            screen.blit(hi_text, hi_rect)
        
        replay_color = (100, 100, 100) if replay_hover else cfg.BLACK
        pygame.draw.rect(screen, replay_color, replay_btn_rect, 2)
        screen.blit(replay_image, replay_rect)
        
        back_color = (100, 100, 100) if back_hover else cfg.BLACK
        pygame.draw.rect(screen, back_color, back_btn_box, 2)
        back_text = button_font.render("MENU", True, back_color)
        screen.blit(back_text, back_btn_rect)
        
        pygame.display.flip()
        clock.tick(cfg.FPS)
