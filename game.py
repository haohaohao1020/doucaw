# -*- coding: utf-8 -*-
"""
游戏主流程控制器
管理完整的游戏流程：开局→抢庄→下注→发牌→凑牛→亮牌→结算→下一局
"""

import random
from card import Deck
from player import HumanPlayer, AIPlayer
from rules import Settlement, HandEvaluator
from config import PLAYER_NAMES, PLAYER_POSITIONS, MIN_BET


class GameController:
    """游戏主控制器"""
    
    def __init__(self):
        """初始化游戏控制器"""
        self.deck = Deck()
        self.players = {}
        self.banker = None
        self.phase = 'init'
        self.round = 0
        self.settlement_results = {}
        self.current_qiangzhuang_index = 0
        self.qiangzhuang_order = ['bottom', 'top', 'left', 'right']
        
        self.create_players()
        
    def create_players(self):
        """创建4个玩家"""
        self.players['bottom'] = HumanPlayer(0, PLAYER_NAMES['bottom'], 'bottom')
        self.players['top'] = AIPlayer(1, PLAYER_NAMES['top'], 'top', difficulty='normal')
        self.players['left'] = AIPlayer(2, PLAYER_NAMES['left'], 'left', difficulty='normal')
        self.players['right'] = AIPlayer(3, PLAYER_NAMES['right'], 'right', difficulty='normal')
        
    def set_ai_difficulty(self, difficulty):
        """设置所有AI的难度"""
        for pos in ['top', 'left', 'right']:
            if isinstance(self.players[pos], AIPlayer):
                self.players[pos].set_difficulty(difficulty)
                
    def start_new_round(self):
        """开始新一轮游戏"""
        self.round += 1
        self.phase = 'init'
        self.banker = None
        self.settlement_results = {}
        self.current_qiangzhuang_index = 0
        
        for player in self.players.values():
            player.reset_for_new_round()
            
        self.deck.reset()
        self.deck.shuffle()
        
        return True
        
    def start_qiangzhuang(self):
        """开始抢庄阶段"""
        self.phase = 'qiangzhuang'
        self.current_qiangzhuang_index = 0
        return self.get_current_qiangzhuang_player()
        
    def get_current_qiangzhuang_player(self):
        """获取当前需要抢庄的玩家"""
        if self.current_qiangzhuang_index < len(self.qiangzhuang_order):
            pos = self.qiangzhuang_order[self.current_qiangzhuang_index]
            return self.players[pos]
        return None
        
    def player_qiangzhuang(self, player, want_zhuang):
        """玩家抢庄决策"""
        player.want_qiangzhuang = want_zhuang
        player.has_qiangzhuang = True
        self.current_qiangzhuang_index += 1
        
        if self.current_qiangzhuang_index >= len(self.qiangzhuang_order):
            return self.determine_banker()
        return None
        
    def determine_banker(self):
        """确定庄家"""
        candidates = [p for p in self.players.values() if p.want_qiangzhuang]
        
        if not candidates:
            candidates = list(self.players.values())
            
        self.banker = random.choice(candidates)
        self.banker.is_banker = True
        self.phase = 'xiazhu'
        
        return self.banker
        
    def start_xiazhu(self):
        """开始下注阶段"""
        self.phase = 'xiazhu'
                
    def player_bet(self, player, amount):
        """玩家下注"""
        if not player.is_banker:
            return player.place_bet(amount)
        return 0
        
    def all_bet_done(self):
        """检查是否所有闲家都已下注"""
        for player in self.players.values():
            if not player.is_banker and player.bet == 0:
                return False
        return True
        
    def start_fapai(self):
        """开始发牌阶段"""
        self.phase = 'fapai'
        for player in self.players.values():
            cards = self.deck.draw_cards(5)
            player.receive_cards(cards)
            player.evaluate_hand()
        return True
        
    def start_couniu(self):
        """开始凑牛阶段"""
        self.phase = 'couniu'
        for player in self.players.values():
            if isinstance(player, AIPlayer):
                player.auto_select_cards()
                player.is_ready = True
        return True
        
    def player_couniu_done(self, player):
        """玩家凑牛完成"""
        if len(player.selected_cards) == 3 or len(player.cards) == 5:
            player.is_ready = True
        return player.is_ready
        
    def all_couniu_done(self):
        """检查是否所有玩家都已凑牛完成"""
        for player in self.players.values():
            if not player.is_ready:
                return False
        return True
        
    def start_liangpai(self):
        """开始亮牌阶段"""
        self.phase = 'liangpai'
        for player in self.players.values():
            player.evaluate_hand()
        return True
        
    def start_jiesuan(self):
        """开始结算阶段"""
        self.phase = 'jiesuan'
        self.settlement_results = {}
        
        if not self.banker:
            return {}
            
        banker_cards = self.banker.cards
        banker_total_games = self.banker.total_games
        banker_wins = self.banker.total_wins
        banker_streak = self.banker.win_streak
        
        for pos, player in self.players.items():
            if not player.is_banker:
                player_total_games = player.total_games
                player_wins = player.total_wins
                player_streak = player.win_streak
                
                win_lose, player_type, banker_type, is_win = Settlement.settle_player_vs_banker(
                    player.cards, banker_cards, player.bet
                )
                
                is_tie = (win_lose == 0)
                
                if not is_tie:
                    player.coins += win_lose
                    self.banker.coins -= win_lose
                    
                    if win_lose > 0:
                        player.total_wins += 1
                        player.win_streak += 1
                    else:
                        player.win_streak = 0
                    player.total_games += 1
                    
                    if -win_lose > 0:
                        self.banker.total_wins += 1
                        self.banker.win_streak += 1
                    else:
                        self.banker.win_streak = 0
                else:
                    player.total_games = player_total_games
                    player.total_wins = player_wins
                    player.win_streak = player_streak
                
                self.settlement_results[pos] = {
                    'player': player.name,
                    'win_lose': win_lose,
                    'player_hand': player.hand_info['name'] if player.hand_info else '无牛',
                    'banker_hand': self.banker.hand_info['name'] if self.banker.hand_info else '无牛',
                    'is_win': is_win,
                    'is_tie': is_tie,
                    'bet': player.bet,
                }
        
        if not all(r.get('is_tie', False) for r in self.settlement_results.values()):
            self.banker.total_games = banker_total_games + 1
        else:
            self.banker.total_games = banker_total_games
            self.banker.total_wins = banker_wins
            self.banker.win_streak = banker_streak
                
        return self.settlement_results
        
    def end_round(self):
        """结束本轮"""
        self.phase = 'end'
        return True
        
    def get_player_by_position(self, position):
        """根据位置获取玩家"""
        return self.players.get(position)
        
    def get_non_banker_players(self):
        """获取所有闲家"""
        return [p for p in self.players.values() if not p.is_banker]
        
    def get_game_state(self):
        """获取游戏状态"""
        return {
            'round': self.round,
            'phase': self.phase,
            'banker': self.banker.name if self.banker else None,
            'players': {
                pos: {
                    'name': p.name,
                    'coins': p.coins,
                    'bet': p.bet,
                    'is_banker': p.is_banker,
                    'hand_type': p.hand_info['name'] if p.hand_info else None,
                    'card_count': len(p.cards),
                    'is_ready': p.is_ready,
                }
                for pos, p in self.players.items()
            },
            'settlement': self.settlement_results,
        }
        
    def check_bankruptcy(self):
        """检查是否有玩家破产"""
        bankrupt = []
        for player in self.players.values():
            if player.is_bankrupt():
                bankrupt.append(player)
        return bankrupt
        
    def revive_player(self, player, coins=MIN_BET * 10):
        """复活破产玩家"""
        player.coins = coins
        player.win_streak = 0
