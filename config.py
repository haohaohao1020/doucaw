# -*- coding: utf-8 -*-
"""
斗牛牛游戏配置文件
包含所有游戏常量、颜色配置、UI参数等
"""

import pygame

# ==================== 游戏基础配置 ====================
GAME_TITLE = "斗牛牛 - 四人对战"
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
INITIAL_COINS = 10000
MIN_BET = 100
MAX_BET = 5000

# ==================== 颜色配置 ====================
COLORS = {
    'bg_green': (30, 90, 50),
    'bg_dark': (20, 60, 35),
    'card_white': (255, 255, 255),
    'card_back': (50, 80, 160),
    'card_back_pattern': (30, 50, 120),
    'spade': (0, 0, 0),
    'heart': (200, 0, 0),
    'club': (0, 0, 0),
    'diamond': (200, 0, 0),
    'gold': (255, 215, 0),
    'silver': (192, 192, 192),
    'text_white': (255, 255, 255),
    'text_yellow': (255, 255, 0),
    'text_red': (255, 50, 50),
    'text_green': (50, 255, 50),
    'button_normal': (70, 130, 180),
    'button_hover': (100, 160, 210),
    'button_disabled': (100, 100, 100),
    'shadow': (0, 0, 0, 100),
    'panel_bg': (40, 40, 40, 200),
    'highlight': (255, 255, 100),
}

# ==================== 卡牌配置 ====================
CARD_WIDTH = 80
CARD_HEIGHT = 115
CARD_RADIUS = 8
CARD_SPACING = 15
SUITS = ['spade', 'heart', 'club', 'diamond']
SUIT_SYMBOLS = {'spade': '♠', 'heart': '♥', 'club': '♣', 'diamond': '♦'}
RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
RANK_VALUES = {
    'A': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9,
    '10': 10, 'J': 10, 'Q': 10, 'K': 10
}
RANK_ORDER = {'A': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9,
              '10': 10, 'J': 11, 'Q': 12, 'K': 13}
SUIT_ORDER = {'spade': 4, 'heart': 3, 'club': 2, 'diamond': 1}

# ==================== 牌型配置 ====================
HAND_TYPES = {
    'wuxiaoniu': {'name': '五小牛', 'multiplier': 6, 'rank': 14},
    'wuhuaniu': {'name': '五花牛', 'multiplier': 5, 'rank': 13},
    'sihuaniu': {'name': '四花牛', 'multiplier': 4, 'rank': 12},
    'niuniu': {'name': '牛牛', 'multiplier': 3, 'rank': 11},
    'niu9': {'name': '牛九', 'multiplier': 2, 'rank': 10},
    'niu8': {'name': '牛八', 'multiplier': 2, 'rank': 9},
    'niu7': {'name': '牛七', 'multiplier': 2, 'rank': 8},
    'niu6': {'name': '牛六', 'multiplier': 1, 'rank': 7},
    'niu5': {'name': '牛五', 'multiplier': 1, 'rank': 6},
    'niu4': {'name': '牛四', 'multiplier': 1, 'rank': 5},
    'niu3': {'name': '牛三', 'multiplier': 1, 'rank': 4},
    'niu2': {'name': '牛二', 'multiplier': 1, 'rank': 3},
    'niu1': {'name': '牛一', 'multiplier': 1, 'rank': 2},
    'wuniu': {'name': '无牛', 'multiplier': 1, 'rank': 1},
}

# ==================== 玩家位置配置 ====================
PLAYER_POSITIONS = {
    'bottom': {'x': SCREEN_WIDTH // 2, 'y': SCREEN_HEIGHT - 100, 'angle': 0},
    'top': {'x': SCREEN_WIDTH // 2, 'y': 100, 'angle': 0},
    'left': {'x': 100, 'y': SCREEN_HEIGHT // 2, 'angle': 0},
    'right': {'x': SCREEN_WIDTH - 100, 'y': SCREEN_HEIGHT // 2, 'angle': 0},
}

PLAYER_NAMES = {
    'bottom': '玩家',
    'top': 'AI-东风',
    'left': 'AI-南风',
    'right': 'AI-西风',
}

# ==================== 游戏阶段 ====================
GAME_PHASES = [
    'init', 'qiangzhuang', 'xiazhu', 'fapai', 'couniu', 'liangpai', 'jiesuan', 'end'
]

# ==================== AI配置 ====================
AI_DIFFICULTY = {
    'easy': {'qiangzhuang_rate': 0.3, 'bet_multiplier': 0.5, 'delay': (1.5, 2.5)},
    'normal': {'qiangzhuang_rate': 0.5, 'bet_multiplier': 1.0, 'delay': (1.0, 2.0)},
    'hard': {'qiangzhuang_rate': 0.7, 'bet_multiplier': 1.5, 'delay': (0.5, 1.5)},
}

# ==================== 动画配置 ====================
ANIMATION_SPEED = {
    'deal_card': 0.3,
    'flip_card': 0.2,
    'move_chip': 0.5,
    'coin_jump': 0.3,
}

# ==================== 存档配置 ====================
SAVE_FILE = 'douniuniu_save.json'

# ==================== 初始化Pygame字体 ====================
def init_fonts():
    """初始化字体"""
    pygame.font.init()
    fonts = {
        'small': pygame.font.SysFont('microsoftyahei', 16),
        'normal': pygame.font.SysFont('microsoftyahei', 20),
        'medium': pygame.font.SysFont('microsoftyahei', 24),
        'large': pygame.font.SysFont('microsoftyahei', 32),
        'xlarge': pygame.font.SysFont('microsoftyahei', 48),
        'card': pygame.font.SysFont('arial', 24, bold=True),
        'card_small': pygame.font.SysFont('arial', 14, bold=True),
    }
    return fonts
