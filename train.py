import pygame
import torch
import os
import time
import numpy as np
from dino_env import DinoGameEnv
from dqn_agent import DQNAgent


def evaluate_agent(agent, num_episodes=5):
    """评估智能体"""
    env = DinoGameEnv(render=False)
    total_obstacles = []
    
    for _ in range(num_episodes):
        state = env.reset()
        done = False
        
        while not done:
            action = agent.act(state, training=False)
            state, _, done, info = env.step(action)
        
        total_obstacles.append(info['obstacles_passed'])
    
    return np.mean(total_obstacles)


def train(episodes=2000, render_every=100):
    """训练AI"""
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"设备: {device}")
    print("=" * 70)
    print("开始训练恐龙AI...")
    print("=" * 70)
    
    env = DinoGameEnv(render=False)
    agent = DQNAgent(device=device)
    
    best_avg_obstacles = 0
    best_obstacles = 0
    history_obstacles = []
    no_improve_count = 0
    start_time = time.time()
    
    for episode in range(1, episodes + 1):
        state = env.reset()
        done = False
        
        while not done:
            action = agent.act(state, training=True)
            next_state, reward, done, info = env.step(action)
            agent.remember(state, action, reward, next_state, done)
            agent.learn()
            state = next_state
        
        obstacles_passed = info['obstacles_passed']
        history_obstacles.append(obstacles_passed)
        
        if obstacles_passed > best_obstacles:
            best_obstacles = obstacles_passed
        
        avg_obstacles = np.mean(history_obstacles[-100:])
        
        if episode % 50 == 0:
            eval_score = evaluate_agent(agent, num_episodes=5)
            
            if eval_score > best_avg_obstacles:
                best_avg_obstacles = eval_score
                agent.best_score = eval_score
                agent.save("dino_model_best.pt")
                no_improve_count = 0
                improve_marker = " *新最佳*"
            else:
                no_improve_count += 1
                improve_marker = ""
            
            elapsed = time.time() - start_time
            m, s = divmod(int(elapsed), 60)
            
            print(f"回合 {episode:4d} | "
                  f"通过: {obstacles_passed:3d} | "
                  f"平均: {avg_obstacles:5.1f} | "
                  f"评估: {eval_score:5.1f} | "
                  f"最佳: {best_avg_obstacles:5.1f} | "
                  f"ε: {agent.epsilon:.3f} | "
                  f"时间: {m:02d}:{s:02d}{improve_marker}")
            
            if no_improve_count >= 10:
                print(f"\n>>> 连续{no_improve_count}次无改进，降低学习率...")
                for param_group in agent.optimizer.param_groups:
                    param_group['lr'] *= 0.5
                no_improve_count = 0
        
        if episode % render_every == 0:
            print(f"\n>>> 测试当前模型...")
            test_env = DinoGameEnv(render=True)
            test_state = test_env.reset()
            test_done = False
            
            while not test_done:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        test_done = True
                
                if not test_done:
                    action = agent.act(test_state, training=False)
                    test_state, _, test_done, test_info = test_env.step(action)
            
            test_env.close()
            print(f">>> 测试结果: 通过 {test_info['obstacles_passed']} 个障碍\n")
    
    agent.save("dino_model_final.pt")
    print("=" * 70)
    print(f"训练完成!")
    print(f"最佳评估分数: {best_avg_obstacles:.1f}")
    print(f"单次最高通过: {best_obstacles}")
    print("=" * 70)


def test_model(model_path="dino_model_best.pt"):
    """测试模型"""
    if not os.path.exists(model_path):
        print(f"模型文件不存在: {model_path}")
        return
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    agent = DQNAgent(device=device)
    agent.load(model_path)
    agent.epsilon = 0
    
    env = DinoGameEnv(render=True)
    state = env.reset()
    done = False
    
    print("AI演示 - 按ESC或关闭窗口退出")
    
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
    
    env.close()
    print(f"演示结束: 通过 {info['obstacles_passed']} 个障碍, 得分 {info['score']}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        test_model(sys.argv[2] if len(sys.argv) > 2 else "dino_model_best.pt")
    else:
        train()
