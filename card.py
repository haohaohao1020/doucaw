# -*- coding: utf-8 -*-
"""
卡牌模块
包含单张卡牌类(Card)和牌组类(Deck)
"""

import random
from config import SUITS, RANKS, RANK_VALUES, RANK_ORDER, SUIT_ORDER, SUIT_SYMBOLS


class Card:
    """单张扑克牌类"""
    
    def __init__(self, suit, rank):
        """
        初始化卡牌
        :param suit: 花色 ('spade', 'heart', 'club', 'diamond')
        :param rank: 点数 ('A', '2', ..., '10', 'J', 'Q', 'K')
        """
        self.suit = suit
        self.rank = rank
        self.value = RANK_VALUES[rank]
        self.rank_order = RANK_ORDER[rank]
        self.suit_order = SUIT_ORDER[suit]
        self.symbol = SUIT_SYMBOLS[suit]
        self.is_red = suit in ['heart', 'diamond']
        
    def __str__(self):
        return f"{self.symbol}{self.rank}"
    
    def __repr__(self):
        return f"Card('{self.suit}', '{self.rank}')"
    
    def get_info(self):
        """获取卡牌完整信息"""
        return {
            'suit': self.suit,
            'rank': self.rank,
            'value': self.value,
            'symbol': self.symbol,
            'is_red': self.is_red,
        }


class Deck:
    """牌组类 - 管理52张扑克牌"""
    
    def __init__(self):
        """初始化牌组，创建52张牌"""
        self.cards = []
        self.create_deck()
        
    def create_deck(self):
        """创建一副完整的扑克牌（52张）"""
        self.cards = []
        for suit in SUITS:
            for rank in RANKS:
                self.cards.append(Card(suit, rank))
                
    def shuffle(self, times=3):
        """
        洗牌
        :param times: 洗牌次数，默认3次
        """
        for _ in range(times):
            random.shuffle(self.cards)
            
    def draw_card(self):
        """
        抽一张牌
        :return: Card对象或None（牌组为空时）
        """
        if len(self.cards) > 0:
            return self.cards.pop()
        return None
    
    def draw_cards(self, count):
        """
        抽多张牌
        :param count: 抽牌数量
        :return: Card对象列表
        """
        cards = []
        for _ in range(count):
            card = self.draw_card()
            if card:
                cards.append(card)
        return cards
    
    def remaining(self):
        """剩余牌数"""
        return len(self.cards)
    
    def reset(self):
        """重置牌组"""
        self.create_deck()
        self.shuffle()
        
    def __str__(self):
        return f"Deck with {len(self.cards)} cards remaining"
