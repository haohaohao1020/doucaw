# -*- coding: utf-8 -*-
"""
斗牛牛 - 四人对战游戏主程序
整合所有模块，实现完整游戏流程
"""

import pygame
import sys
import time

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GAME_TITLE, FPS, init_fonts,
    PLAYER_POSITIONS, COLORS, MIN_BET
)
from game import GameController
from ui import UIRenderer
from animation import AnimationManager
from storage import GameStorage
from player import AIPlayer


class DouNiuNiuGame:
    """斗牛牛游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()
        self.fonts = init_fonts()
        
        self.game_controller = GameController()
        self.ui_renderer = UIRenderer(self.screen, self.fonts)
        self.animation_manager = AnimationManager()
        self.storage = GameStorage()
        
        self.human_player = self.game_controller.get_player_by_position('bottom')
        self.load_game_data()
        
        self.phase_timers = {}
        self.ai_action_queue = []
        self.running = True
        self.difficulty = 'normal'
        self.game_over = False
        
        self.FAPAI_TIMER_EVENT = pygame.USEREVENT + 1
        self.LIANGPAI_TIMER_EVENT = pygame.USEREVENT + 2
        
        self.start_new_game()
        
    def load_game_data(self):
        """加载游戏存档"""
        data = self.storage.load_game()
        self.storage.apply_to_player(self.human_player, data)
        self.difficulty = data.get('difficulty', 'normal')
        self.game_controller.set_ai_difficulty(self.difficulty)
        
    def save_game_data(self):
        """保存游戏存档"""
        self.storage.save_game(self.human_player, self.difficulty)
        
    def start_new_game(self):
        """开始新游戏"""
        self.game_controller.start_new_round()
        self.animation_manager.clear()
        self.ai_action_queue = []
        
        pygame.time.set_timer(self.FAPAI_TIMER_EVENT, 0)
        pygame.time.set_timer(self.LIANGPAI_TIMER_EVENT, 0)
        
        self.game_controller.start_qiangzhuang()
        self.phase_timers['qiangzhuang'] = time.time()
        
        current_player = self.game_controller.get_current_qiangzhuang_player()
        if current_player and isinstance(current_player, AIPlayer):
            self.schedule_ai_qiangzhuang(current_player)
        
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.save_game_data()
                self.running = False
                
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.handle_mouse_click(event.pos)
                
            elif event.type == pygame.MOUSEMOTION:
                for btn in self.ui_renderer.buttons.values():
                    btn.handle_event(event)
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.save_game_data()
                    self.running = False
                    
            elif event.type == self.FAPAI_TIMER_EVENT:
                pygame.time.set_timer(self.FAPAI_TIMER_EVENT, 0)
                self.start_couniu_phase()
                
            elif event.type == self.LIANGPAI_TIMER_EVENT:
                pygame.time.set_timer(self.LIANGPAI_TIMER_EVENT, 0)
                self.start_jiesuan_phase()
                    
    def handle_mouse_click(self, pos):
        """处理鼠标点击"""
        phase = self.game_controller.phase
        
        if phase == 'qiangzhuang':
            self.handle_qiangzhuang_click(pos)
            
        elif phase == 'xiazhu':
            self.handle_xiazhu_click(pos)
            
        elif phase == 'couniu':
            self.handle_couniu_click(pos)
            
        elif phase == 'jiesuan':
            if self.ui_renderer.settlement_panel.visible:
                self.ui_renderer.settlement_panel.hide()
                
        elif phase == 'end':
            if self.game_over or self.ui_renderer.buttons['jixu'].rect.collidepoint(pos):
                self.storage.reset_save()
                self.game_controller = GameController()
                self.human_player = self.game_controller.get_player_by_position('bottom')
                self.ui_renderer = UIRenderer(self.screen, self.fonts)
                self.animation_manager = AnimationManager()
                self.storage = GameStorage()
                self.game_over = False
                self.start_new_game()
                
    def handle_qiangzhuang_click(self, pos):
        """处理抢庄阶段点击"""
        current_player = self.game_controller.get_current_qiangzhuang_player()
        if current_player and not current_player.is_ai:
            if self.ui_renderer.buttons['qiang'].rect.collidepoint(pos):
                self.process_qiangzhuang_decision(current_player, True)
                    
            elif self.ui_renderer.buttons['buqiang'].rect.collidepoint(pos):
                self.process_qiangzhuang_decision(current_player, False)
    
    def process_qiangzhuang_decision(self, player, want_zhuang):
        """处理抢庄决策"""
        banker = self.game_controller.player_qiangzhuang(player, want_zhuang)
        
        if banker:
            self.start_xiazhu_phase()
        else:
            next_player = self.game_controller.get_current_qiangzhuang_player()
            if next_player and isinstance(next_player, AIPlayer):
                self.schedule_ai_qiangzhuang(next_player)
    
    def schedule_ai_qiangzhuang(self, player):
        """调度AI抢庄"""
        delay = player.get_action_delay()
        self.ai_action_queue.append((time.time() + delay, 'qiangzhuang', player))
                    
    def handle_xiazhu_click(self, pos):
        """处理下注阶段点击"""
        if not self.human_player.is_banker and self.human_player.bet == 0:
            fake_event = type('Event', (), {'type': pygame.MOUSEBUTTONDOWN, 'pos': pos, 'button': 1})
            self.ui_renderer.betting_panel.handle_event(fake_event)
            
            if self.ui_renderer.buttons['xiapai'].rect.collidepoint(pos):
                bet = self.ui_renderer.betting_panel.bet_amount
                self.game_controller.player_bet(self.human_player, bet)
                
                if self.game_controller.all_bet_done():
                    self.start_fapai_phase()
                    
    def handle_couniu_click(self, pos):
        """处理凑牛阶段点击"""
        if not self.human_player.is_ready:
            card = self.ui_renderer.handle_card_click(pos, self.human_player)
            if card:
                self.human_player.select_card(card)
                
            if self.ui_renderer.buttons['liangpai'].rect.collidepoint(pos):
                self.human_player.is_ready = True
                if self.game_controller.all_couniu_done():
                    self.start_liangpai_phase()
                    
            elif self.ui_renderer.buttons['qingkong'].rect.collidepoint(pos):
                self.human_player.clear_selected()
                
    def schedule_ai_actions(self):
        """安排AI动作"""
        phase = self.game_controller.phase
        
        if phase == 'xiazhu':
            for player in self.game_controller.players.values():
                if isinstance(player, AIPlayer) and not player.is_banker and player.bet == 0:
                    delay = player.get_action_delay()
                    self.ai_action_queue.append((time.time() + delay, 'xiazhu', player))
                    
    def process_ai_actions(self):
        """处理AI动作队列"""
        current_time = time.time()
        actions_to_process = []
        
        for i, (execute_time, action_type, player) in enumerate(self.ai_action_queue):
            if current_time >= execute_time:
                actions_to_process.append((i, action_type, player))
        
        if not actions_to_process:
            return
        
        indices_to_remove = [i for i, _, _ in actions_to_process]
        
        for i, action_type, player in actions_to_process:
            if action_type == 'qiangzhuang':
                want_zhuang = player.decide_qiangzhuang()
                self.process_qiangzhuang_decision(player, want_zhuang)
                    
            elif action_type == 'xiazhu':
                player.decide_bet()
                if self.game_controller.all_bet_done():
                    self.start_fapai_phase()
                    return
        
        for i in reversed(sorted(indices_to_remove)):
            if i < len(self.ai_action_queue):
                self.ai_action_queue.pop(i)
            
    def start_xiazhu_phase(self):
        """开始下注阶段"""
        self.game_controller.start_xiazhu()
        
        if self.human_player.is_banker:
            self.schedule_ai_actions()
            if self.game_controller.all_bet_done():
                self.start_fapai_phase()
        else:
            self.schedule_ai_actions()
        
    def start_fapai_phase(self):
        """开始发牌阶段"""
        self.ai_action_queue = []
        self.game_controller.start_fapai()
        self.phase_timers['fapai'] = time.time()
        
        pygame.time.set_timer(self.FAPAI_TIMER_EVENT, 1500)
        
    def start_couniu_phase(self):
        """开始凑牛阶段"""
        self.game_controller.start_couniu()
        self.phase_timers['couniu'] = time.time()
        
        if self.game_controller.all_couniu_done():
            self.start_liangpai_phase()
        
    def start_liangpai_phase(self):
        """开始亮牌阶段"""
        self.game_controller.start_liangpai()
        self.phase_timers['liangpai'] = time.time()
        pygame.time.set_timer(self.LIANGPAI_TIMER_EVENT, 1500)
        
    def start_jiesuan_phase(self):
        """开始结算阶段"""
        results = self.game_controller.start_jiesuan()
        self.ui_renderer.settlement_panel.show(results)
        self.game_controller.end_round()
        self.save_game_data()
        
        self.check_bankruptcy()
        
    def check_bankruptcy(self):
        """检查是否有玩家破产"""
        bankrupt_players = []
        for player in self.game_controller.players.values():
            if player.is_bankrupt():
                bankrupt_players.append(player)
                
        if bankrupt_players:
            self.game_over = True
        else:
            self.game_over = False
        
    def update(self):
        """更新游戏状态"""
        dt = self.clock.get_time() / 1000.0
        self.animation_manager.update(dt)
        self.process_ai_actions()
            
    def render(self):
        """渲染游戏画面"""
        self.ui_renderer.draw_background()
        
        phase = self.game_controller.phase
        round_num = self.game_controller.round
        
        self.ui_renderer.draw_phase_info(phase, round_num)
        
        total_bet = sum(p.bet for p in self.game_controller.players.values())
        self.ui_renderer.draw_center_pot(total_bet)
        
        self.draw_players()
        self.draw_ui_controls()
        
        self.ui_renderer.settlement_panel.draw(self.screen)
        
        pygame.display.flip()
        
    def draw_players(self):
        """绘制所有玩家"""
        phase = self.game_controller.phase
        show_cards = phase in ['couniu', 'liangpai', 'jiesuan', 'end']
        face_up = phase in ['liangpai', 'jiesuan', 'end']
        
        for pos, player in self.game_controller.players.items():
            player_face_up = face_up
            if pos == 'bottom' and phase == 'couniu':
                player_face_up = True
                
            self.ui_renderer.player_areas[pos].draw(
                self.screen, player, 
                show_cards=show_cards, 
                face_up=player_face_up
            )
            
    def draw_ui_controls(self):
        """绘制UI控件"""
        phase = self.game_controller.phase
        
        if phase == 'qiangzhuang':
            current_player = self.game_controller.get_current_qiangzhuang_player()
            if current_player and not current_player.is_ai:
                self.ui_renderer.buttons['qiang'].enabled = True
                self.ui_renderer.buttons['buqiang'].enabled = True
                self.ui_renderer.buttons['qiang'].draw(self.screen)
                self.ui_renderer.buttons['buqiang'].draw(self.screen)
                
                hint_text = self.fonts['medium'].render("请选择是否抢庄", True, COLORS['text_yellow'])
                self.screen.blit(hint_text, (SCREEN_WIDTH // 2 - hint_text.get_width() // 2, SCREEN_HEIGHT - 140))
            else:
                wait_text = self.fonts['medium'].render("等待其他玩家选择...", True, COLORS['text_white'])
                self.screen.blit(wait_text, (SCREEN_WIDTH // 2 - wait_text.get_width() // 2, SCREEN_HEIGHT - 80))
                
        elif phase == 'xiazhu':
            if not self.human_player.is_banker:
                if self.human_player.bet == 0:
                    self.ui_renderer.betting_panel.draw(self.screen)
                    self.ui_renderer.buttons['xiapai'].draw(self.screen)
                else:
                    wait_text = self.fonts['medium'].render("等待其他玩家...", True, COLORS['text_white'])
                    self.screen.blit(wait_text, (SCREEN_WIDTH // 2 - wait_text.get_width() // 2, SCREEN_HEIGHT - 80))
            else:
                wait_text = self.fonts['medium'].render("你是庄家，等待闲家下注...", True, COLORS['text_white'])
                self.screen.blit(wait_text, (SCREEN_WIDTH // 2 - wait_text.get_width() // 2, SCREEN_HEIGHT - 80))
                    
        elif phase == 'couniu':
            if not self.human_player.is_ready:
                self.ui_renderer.buttons['liangpai'].draw(self.screen)
                self.ui_renderer.buttons['qingkong'].draw(self.screen)
                
                selected_count = len(self.human_player.selected_cards)
                hint = "已选择3张牌，可以亮牌" if selected_count == 3 else f"请选择3张牌凑牛 ({selected_count}/3)"
                hint_color = COLORS['text_green'] if self.human_player.check_selected_niu() and selected_count == 3 else COLORS['text_yellow']
                hint_text = self.fonts['medium'].render(hint, True, hint_color)
                self.screen.blit(hint_text, (SCREEN_WIDTH // 2 - hint_text.get_width() // 2, SCREEN_HEIGHT - 140))
            else:
                wait_text = self.fonts['medium'].render("等待其他玩家...", True, COLORS['text_white'])
                self.screen.blit(wait_text, (SCREEN_WIDTH // 2 - wait_text.get_width() // 2, SCREEN_HEIGHT - 80))
                
        elif phase == 'fapai':
            deal_text = self.fonts['large'].render("发牌中...", True, COLORS['text_yellow'])
            self.screen.blit(deal_text, (SCREEN_WIDTH // 2 - deal_text.get_width() // 2, SCREEN_HEIGHT // 2 + 80))
            
        elif phase == 'liangpai':
            show_text = self.fonts['large'].render("亮牌!", True, COLORS['text_red'])
            self.screen.blit(show_text, (SCREEN_WIDTH // 2 - show_text.get_width() // 2, SCREEN_HEIGHT // 2 + 80))
            
        elif phase == 'end':
            if self.game_over:
                over_text = self.fonts['large'].render("游戏结束 - 有玩家破产!", True, COLORS['text_red'])
                self.screen.blit(over_text, (SCREEN_WIDTH // 2 - over_text.get_width() // 2, SCREEN_HEIGHT // 2 + 60))
                restart_text = self.fonts['medium'].render("点击继续重新开始", True, COLORS['text_white'])
                self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 100))
            else:
                self.ui_renderer.buttons['jixu'].draw(self.screen)
            
    def run(self):
        """游戏主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()


def main():
    """程序入口"""
    game = DouNiuNiuGame()
    game.run()


if __name__ == "__main__":
    main()
