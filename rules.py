# -*- coding: utf-8 -*-
"""
游戏规则核心模块
包含牌型判断、凑牛算法、比牌逻辑、结算规则等
"""

from itertools import combinations
from config import HAND_TYPES


class HandEvaluator:
    """牌型评估器 - 判断牌型并计算大小"""
    
    @staticmethod
    def get_card_total(cards):
        """计算卡牌总点数"""
        return sum(card.value for card in cards)
    
    @staticmethod
    def get_max_card(cards):
        """获取最大的单张牌（用于比牌）"""
        if not cards:
            return None
        return max(cards, key=lambda c: (c.rank_order, c.suit_order))
    
    @staticmethod
    def is_wuxiaoniu(cards):
        """
        判断是否是五小牛
        五小牛：5张牌点数全部 ≤5，且总点数 ≤10
        """
        if len(cards) != 5:
            return False
        all_small = all(card.value <= 5 for card in cards)
        total = HandEvaluator.get_card_total(cards)
        return all_small and total <= 10
    
    @staticmethod
    def is_wuhuaniu(cards):
        """
        判断是否是五花牛
        五花牛：5张牌全部是 J、Q、K
        """
        if len(cards) != 5:
            return False
        return all(card.rank in ['J', 'Q', 'K'] for card in cards)
    
    @staticmethod
    def is_sihuaniu(cards):
        """
        判断是否是四花牛
        四花牛：4张 J/Q/K + 1张 10
        """
        if len(cards) != 5:
            return False
        jqk_count = sum(1 for card in cards if card.rank in ['J', 'Q', 'K'])
        ten_count = sum(1 for card in cards if card.rank == '10')
        return jqk_count == 4 and ten_count == 1
    
    @staticmethod
    def find_niu_combination(cards):
        """
        查找能凑牛的三张牌组合
        返回：(是否有牛, 三张牌组合, 剩余两张牌, 牛数)
        """
        if len(cards) != 5:
            return False, None, None, 0
        
        best_niu = 0
        best_three = None
        best_two = None
        
        for three_cards in combinations(cards, 3):
            total = HandEvaluator.get_card_total(three_cards)
            if total % 10 == 0:
                two_cards = [c for c in cards if c not in three_cards]
                two_total = HandEvaluator.get_card_total(two_cards)
                niu = two_total % 10
                niu = 10 if niu == 0 else niu
                if niu > best_niu:
                    best_niu = niu
                    best_three = list(three_cards)
                    best_two = two_cards
        
        if best_three is not None:
            return True, best_three, best_two, best_niu
        
        return False, None, None, 0
    
    @staticmethod
    def evaluate_hand(cards):
        """
        评估5张牌的牌型
        返回：牌型key, 牌型信息, 最大牌, 牛数, 三张牌组合, 两张牌组合
        """
        if len(cards) != 5:
            return 'wuniu', HAND_TYPES['wuniu'], None, 0, None, None
        
        max_card = HandEvaluator.get_max_card(cards)
        
        if HandEvaluator.is_wuxiaoniu(cards):
            return 'wuxiaoniu', HAND_TYPES['wuxiaoniu'], max_card, 10, None, None
        
        if HandEvaluator.is_wuhuaniu(cards):
            return 'wuhuaniu', HAND_TYPES['wuhuaniu'], max_card, 10, None, None
        
        if HandEvaluator.is_sihuaniu(cards):
            return 'sihuaniu', HAND_TYPES['sihuaniu'], max_card, 10, None, None
        
        has_niu, three_cards, two_cards, niu = HandEvaluator.find_niu_combination(cards)
        
        if has_niu:
            if niu == 10:
                return 'niuniu', HAND_TYPES['niuniu'], max_card, 10, three_cards, two_cards
            else:
                hand_key = f'niu{niu}'
                return hand_key, HAND_TYPES[hand_key], max_card, niu, three_cards, two_cards
        
        return 'wuniu', HAND_TYPES['wuniu'], max_card, 0, None, None
    
    @staticmethod
    def compare_hands(player1_cards, player2_cards):
        """
        比较两手牌的大小
        返回：1表示player1大，-1表示player2大，0表示平局
        """
        hand1_type, hand1_info, hand1_max, _, _, _ = HandEvaluator.evaluate_hand(player1_cards)
        hand2_type, hand2_info, hand2_max, _, _, _ = HandEvaluator.evaluate_hand(player2_cards)
        
        if hand1_info['rank'] > hand2_info['rank']:
            return 1
        elif hand1_info['rank'] < hand2_info['rank']:
            return -1
        else:
            if hand1_max.rank_order > hand2_max.rank_order:
                return 1
            elif hand1_max.rank_order < hand2_max.rank_order:
                return -1
            else:
                if hand1_max.suit_order > hand2_max.suit_order:
                    return 1
                elif hand1_max.suit_order < hand2_max.suit_order:
                    return -1
                else:
                    return 0


class NiuAlgorithm:
    """凑牛算法工具类"""
    
    @staticmethod
    def get_all_combinations(cards):
        """获取所有3张牌的组合"""
        return list(combinations(cards, 3))
    
    @staticmethod
    def check_three_cards(three_cards):
        """检查三张牌是否能凑牛"""
        total = sum(card.value for card in three_cards)
        return total % 10 == 0
    
    @staticmethod
    def get_best_combination(cards):
        """
        获取最优的凑牛组合
        返回：(三张牌, 两张牌, 牛数, 牌型)
        """
        if len(cards) != 5:
            return None, None, 0, 'wuniu'
        
        hand_type, _, _, niu, three, two = HandEvaluator.evaluate_hand(cards)
        return three, two, niu, hand_type
    
    @staticmethod
    def get_potential_niu(cards):
        """
        评估牌的潜在价值（用于AI抢庄判断）
        返回评分越高，牌型越好
        """
        if len(cards) != 5:
            return 0
        
        hand_type, hand_info, _, _, _, _ = HandEvaluator.evaluate_hand(cards)
        return hand_info['rank']


class Settlement:
    """结算类"""
    
    @staticmethod
    def calculate_win_lose(player_bet, player_hand_type, banker_hand_type, is_player_win):
        """
        计算输赢金额
        :param player_bet: 玩家下注金额
        :param player_hand_type: 玩家牌型
        :param banker_hand_type: 庄家牌型
        :param is_player_win: 玩家是否赢
        :return: 输赢金额（正数赢，负数输）
        """
        player_multiplier = HAND_TYPES[player_hand_type]['multiplier']
        banker_multiplier = HAND_TYPES[banker_hand_type]['multiplier']
        
        if is_player_win:
            return player_bet * player_multiplier
        else:
            return -player_bet * banker_multiplier
    
    @staticmethod
    def settle_player_vs_banker(player_cards, banker_cards, player_bet):
        """
        闲家与庄家结算
        :param player_cards: 闲家的牌
        :param banker_cards: 庄家的牌
        :param player_bet: 闲家下注金额
        :return: (输赢金额, 闲家牌型, 庄家牌型, 是否赢)
        """
        player_hand_type, _, _, _, _, _ = HandEvaluator.evaluate_hand(player_cards)
        banker_hand_type, _, _, _, _, _ = HandEvaluator.evaluate_hand(banker_cards)
        
        result = HandEvaluator.compare_hands(player_cards, banker_cards)
        is_player_win = result > 0
        is_tie = result == 0
        
        if is_tie:
            return 0, player_hand_type, banker_hand_type, False
        
        win_lose = Settlement.calculate_win_lose(
            player_bet, player_hand_type, banker_hand_type, is_player_win
        )
        
        return win_lose, player_hand_type, banker_hand_type, is_player_win
