# -*- coding: utf-8 -*-
"""
本地存档模块
保存和加载游戏数据
"""

import json
import os
from config import SAVE_FILE, INITIAL_COINS


class GameStorage:
    """游戏存档管理器"""
    
    def __init__(self):
        self.save_file = SAVE_FILE
        self.default_data = {
            'coins': INITIAL_COINS,
            'total_games': 0,
            'total_wins': 0,
            'max_win_streak': 0,
            'current_streak': 0,
            'difficulty': 'normal',
        }
        
    def save_game(self, player, difficulty='normal'):
        """
        保存游戏数据
        :param player: 玩家对象
        :param difficulty: 游戏难度
        """
        data = {
            'coins': player.coins,
            'total_games': player.total_games,
            'total_wins': player.total_wins,
            'max_win_streak': getattr(player, 'max_win_streak', 0),
            'current_streak': player.win_streak,
            'difficulty': difficulty,
        }
        
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存失败: {e}")
            return False
            
    def load_game(self):
        """
        加载游戏数据
        :return: 游戏数据字典
        """
        if not os.path.exists(self.save_file):
            return self.default_data.copy()
            
        try:
            with open(self.save_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            for key in self.default_data:
                if key not in data:
                    data[key] = self.default_data[key]
            return data
        except Exception as e:
            print(f"加载失败: {e}")
            return self.default_data.copy()
            
    def apply_to_player(self, player, data):
        """
        将存档数据应用到玩家
        :param player: 玩家对象
        :param data: 存档数据
        """
        player.coins = data.get('coins', INITIAL_COINS)
        player.total_games = data.get('total_games', 0)
        player.total_wins = data.get('total_wins', 0)
        player.win_streak = data.get('current_streak', 0)
        player.max_win_streak = data.get('max_win_streak', 0)
        
    def reset_save(self):
        """重置存档"""
        try:
            if os.path.exists(self.save_file):
                os.remove(self.save_file)
            return True
        except Exception as e:
            print(f"重置失败: {e}")
            return False
            
    def get_statistics(self):
        """获取统计数据"""
        data = self.load_game()
        win_rate = data['total_wins'] / data['total_games'] if data['total_games'] > 0 else 0
        return {
            'coins': data['coins'],
            'total_games': data['total_games'],
            'total_wins': data['total_wins'],
            'win_rate': win_rate,
            'max_win_streak': data['max_win_streak'],
            'current_streak': data['current_streak'],
            'difficulty': data['difficulty'],
        }
