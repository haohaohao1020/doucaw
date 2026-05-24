# -*- coding: utf-8 -*-
"""
玩家模块
包含玩家基类、人类玩家类、AI玩家类
"""

import random
from config import INITIAL_COINS, MIN_BET, MAX_BET, AI_DIFFICULTY
from rules import HandEvaluator, NiuAlgorithm


class Player:
    """玩家基类"""
    
    def __init__(self, player_id, name, position, is_ai=False):
        """
        初始化玩家
        :param player_id: 玩家ID
        :param name: 玩家昵称
        :param position: 玩家位置 ('bottom', 'top', 'left', 'right')
        :param is_ai: 是否是AI玩家
        """
        self.player_id = player_id
        self.name = name
        self.position = position
        self.is_ai = is_ai
        
        self.coins = INITIAL_COINS
        self.cards = []
        self.selected_cards = []
        self.hand_type = None
        self.hand_info = None
        self.bet = 0
        self.is_banker = False
        self.is_ready = False
        self.has_qiangzhuang = False
        self.want_qiangzhuang = False
        
        self.win_streak = 0
        self.total_wins = 0
        self.total_games = 0
        
    def reset_for_new_round(self):
        """新一轮开始时重置状态"""
        self.cards = []
        self.selected_cards = []
        self.hand_type = None
        self.hand_info = None
        self.bet = 0
        self.is_banker = False
        self.is_ready = False
        self.has_qiangzhuang = False
        self.want_qiangzhuang = False
        
    def receive_cards(self, cards):
        """接收发牌"""
        self.cards.extend(cards)
        
    def select_card(self, card):
        """选择一张牌（用于凑牛）"""
        if card in self.selected_cards:
            self.selected_cards.remove(card)
            return False
        elif len(self.selected_cards) < 3:
            self.selected_cards.append(card)
            return True
        return False
    
    def clear_selected(self):
        """清空选中的牌"""
        self.selected_cards = []
        
    def check_selected_niu(self):
        """检查选中的3张牌是否能凑牛"""
        if len(self.selected_cards) != 3:
            return False
        total = sum(card.value for card in self.selected_cards)
        return total % 10 == 0
    
    def evaluate_hand(self):
        """评估手牌"""
        if len(self.cards) == 5:
            self.hand_type, self.hand_info, _, _, _, _ = HandEvaluator.evaluate_hand(self.cards)
        return self.hand_type
    
    def place_bet(self, amount):
        """下注"""
        amount = max(MIN_BET, min(amount, self.coins, MAX_BET))
        self.bet = amount
        return amount
    
    def update_coins(self, amount):
        """更新金币"""
        self.coins += amount
        if amount > 0:
            self.total_wins += 1
            self.win_streak += 1
        else:
            self.win_streak = 0
        self.total_games += 1
        
    def is_bankrupt(self):
        """是否破产"""
        return self.coins < MIN_BET
    
    def get_statistics(self):
        """获取玩家统计数据"""
        win_rate = self.total_wins / self.total_games if self.total_games > 0 else 0
        return {
            'coins': self.coins,
            'total_games': self.total_games,
            'total_wins': self.total_wins,
            'win_rate': win_rate,
            'win_streak': self.win_streak,
        }


class HumanPlayer(Player):
    """人类玩家类"""
    
    def __init__(self, player_id, name, position):
        super().__init__(player_id, name, position, is_ai=False)


class AIPlayer(Player):
    """AI玩家类"""
    
    def __init__(self, player_id, name, position, difficulty='normal'):
        """
        初始化AI玩家
        :param difficulty: 难度 ('easy', 'normal', 'hard')
        """
        super().__init__(player_id, name, position, is_ai=True)
        self.difficulty = difficulty
        self.ai_config = AI_DIFFICULTY[difficulty]
        self.action_delay = self.ai_config['delay']
        
    def set_difficulty(self, difficulty):
        """设置AI难度"""
        self.difficulty = difficulty
        self.ai_config = AI_DIFFICULTY[difficulty]
        self.action_delay = self.ai_config['delay']
        
    def decide_qiangzhuang(self, cards=None):
        """
        AI决定是否抢庄
        :param cards: 可选的预览牌（如果有）
        :return: 是否抢庄
        """
        base_rate = self.ai_config['qiangzhuang_rate']
        
        if cards and len(cards) >= 2:
            hand_score = NiuAlgorithm.get_potential_niu(cards) if len(cards) == 5 else 5
            score_factor = hand_score / 14.0
            final_rate = base_rate * (0.5 + score_factor)
        else:
            final_rate = base_rate
        
        if self.difficulty == 'hard':
            final_rate += random.uniform(-0.1, 0.2)
        elif self.difficulty == 'easy':
            final_rate += random.uniform(-0.2, 0.1)
        
        self.want_qiangzhuang = random.random() < final_rate
        self.has_qiangzhuang = True
        return self.want_qiangzhuang
    
    def decide_bet(self, cards=None):
        """
        AI决定下注金额
        :param cards: 手牌（用于评估）
        :return: 下注金额
        """
        if cards and len(cards) == 5:
            hand_type, hand_info, _, _, _, _ = HandEvaluator.evaluate_hand(cards)
            hand_rank = hand_info['rank']
            
            if hand_rank >= 11:
                bet_level = 3
            elif hand_rank >= 8:
                bet_level = 2
            elif hand_rank >= 4:
                bet_level = 1
            else:
                bet_level = 0
        else:
            bet_level = random.randint(0, 2)
        
        bet_multiplier = self.ai_config['bet_multiplier']
        
        if bet_level == 3:
            base_bet = min(MAX_BET, self.coins * 0.3)
        elif bet_level == 2:
            base_bet = min(MAX_BET // 2, self.coins * 0.15)
        elif bet_level == 1:
            base_bet = min(MAX_BET // 4, self.coins * 0.08)
        else:
            base_bet = MIN_BET
        
        final_bet = int(base_bet * bet_multiplier)
        final_bet = max(MIN_BET, min(final_bet, self.coins, MAX_BET))
        
        if self.difficulty == 'hard' and bet_level >= 2:
            final_bet = int(final_bet * random.uniform(1.0, 1.5))
        elif self.difficulty == 'easy':
            final_bet = int(final_bet * random.uniform(0.7, 1.0))
        
        final_bet = max(MIN_BET, min(final_bet, self.coins, MAX_BET))
        self.bet = final_bet
        return final_bet
    
    def auto_select_cards(self):
        """
        AI自动选择最优的3张牌凑牛
        :return: 选中的三张牌
        """
        three, two, niu, hand_type = NiuAlgorithm.get_best_combination(self.cards)
        
        if three:
            self.selected_cards = three
        else:
            self.selected_cards = self.cards[:3]
        
        return self.selected_cards
    
    def get_action_delay(self):
        """获取AI动作延迟时间"""
        return random.uniform(*self.action_delay)
