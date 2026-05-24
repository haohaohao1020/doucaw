# -*- coding: utf-8 -*-
"""
UI渲染模块
包含卡牌绘制、玩家区域、按钮组件、UI元素等
"""

import pygame
import math
from config import (
    COLORS, CARD_WIDTH, CARD_HEIGHT, CARD_RADIUS, CARD_SPACING,
    SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER_POSITIONS, MIN_BET, MAX_BET
)


class CardRenderer:
    """卡牌渲染器"""
    
    def __init__(self, fonts):
        self.fonts = fonts
        
    def draw_card(self, screen, card, x, y, face_up=True, selected=False, scale=1.0):
        """
        绘制单张卡牌
        :param screen: Pygame屏幕对象
        :param card: Card对象
        :param x: 卡牌中心X坐标
        :param y: 卡牌中心Y坐标
        :param face_up: 是否正面朝上
        :param selected: 是否被选中
        :param scale: 缩放比例
        """
        width = int(CARD_WIDTH * scale)
        height = int(CARD_HEIGHT * scale)
        rect_x = x - width // 2
        rect_y = y - height // 2
        
        if selected:
            rect_y -= 15
            
        self._draw_card_shadow(screen, rect_x, rect_y, width, height)
        
        if face_up:
            self._draw_card_front(screen, card, rect_x, rect_y, width, height)
        else:
            self._draw_card_back(screen, rect_x, rect_y, width, height)
            
        if selected:
            self._draw_selection_border(screen, rect_x, rect_y, width, height)
            
    def _draw_card_shadow(self, screen, x, y, width, height):
        """绘制卡牌阴影"""
        shadow_surface = pygame.Surface((width + 10, height + 10), pygame.SRCALPHA)
        shadow_color = (0, 0, 0, 50)
        pygame.draw.rect(shadow_surface, shadow_color, shadow_surface.get_rect(), border_radius=CARD_RADIUS)
        screen.blit(shadow_surface, (x + 3, y + 3))
        
    def _draw_card_front(self, screen, card, x, y, width, height):
        """绘制卡牌正面"""
        card_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(card_surface, COLORS['card_white'], card_surface.get_rect(), border_radius=CARD_RADIUS)
        pygame.draw.rect(card_surface, (100, 100, 100), card_surface.get_rect(), 2, border_radius=CARD_RADIUS)
        
        suit_color = COLORS['heart'] if card.is_red else COLORS['spade']
        
        rank_font = self.fonts['card_small'] if width < 60 else self.fonts['card']
        rank_text = rank_font.render(card.rank, True, suit_color)
        suit_font = self.fonts['card']
        suit_text = suit_font.render(card.symbol, True, suit_color)
        
        card_surface.blit(rank_text, (6, 4))
        card_surface.blit(suit_text, (6, 20))
        
        large_suit_font = pygame.font.SysFont('arial', int(36 * width / CARD_WIDTH), bold=True)
        large_suit = large_suit_font.render(card.symbol, True, suit_color)
        large_suit_x = (width - large_suit.get_width()) // 2
        large_suit_y = (height - large_suit.get_height()) // 2
        card_surface.blit(large_suit, (large_suit_x, large_suit_y))
        
        rank_text_2 = pygame.transform.flip(rank_text, True, True)
        suit_text_2 = pygame.transform.flip(suit_text, True, True)
        card_surface.blit(rank_text_2, (width - 6 - rank_text.get_width(), height - 4 - rank_text.get_height()))
        card_surface.blit(suit_text_2, (width - 6 - suit_text.get_width(), height - 20 - suit_text.get_height()))
        
        screen.blit(card_surface, (x, y))
        
    def _draw_card_back(self, screen, x, y, width, height):
        """绘制卡牌背面"""
        card_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(card_surface, COLORS['card_back'], card_surface.get_rect(), border_radius=CARD_RADIUS)
        pygame.draw.rect(card_surface, COLORS['card_back_pattern'], card_surface.get_rect(), 3, border_radius=CARD_RADIUS)
        
        pattern_rect = card_surface.get_rect().inflate(-10, -10)
        pygame.draw.rect(card_surface, COLORS['card_back_pattern'], pattern_rect, 2, border_radius=CARD_RADIUS - 2)
        
        inner_rect = pattern_rect.inflate(-10, -10)
        for i in range(0, inner_rect.width, 15):
            pygame.draw.line(card_surface, COLORS['card_back_pattern'], 
                           (inner_rect.x + i, inner_rect.y), 
                           (inner_rect.x + i, inner_rect.y + inner_rect.height), 1)
        for i in range(0, inner_rect.height, 15):
            pygame.draw.line(card_surface, COLORS['card_back_pattern'], 
                           (inner_rect.x, inner_rect.y + i), 
                           (inner_rect.x + inner_rect.width, inner_rect.y + i), 1)
        
        screen.blit(card_surface, (x, y))
        
    def _draw_selection_border(self, screen, x, y, width, height):
        """绘制选中边框"""
        border_rect = pygame.Rect(x - 3, y - 3, width + 6, height + 6)
        pygame.draw.rect(screen, COLORS['highlight'], border_rect, 4, border_radius=CARD_RADIUS + 2)
        
    def draw_cards_in_row(self, screen, cards, center_x, center_y, face_up=True, selected_cards=None, scale=1.0):
        """
        横向绘制一排卡牌
        :param cards: 卡牌列表
        :param center_x: 中心X坐标
        :param center_y: 中心Y坐标
        :param face_up: 是否正面朝上
        :param selected_cards: 被选中的卡牌列表
        :param scale: 缩放比例
        """
        if selected_cards is None:
            selected_cards = []
            
        total_width = len(cards) * (CARD_WIDTH * scale + CARD_SPACING) - CARD_SPACING
        start_x = center_x - total_width // 2 + (CARD_WIDTH * scale) // 2
        
        for i, card in enumerate(cards):
            card_x = start_x + i * (CARD_WIDTH * scale + CARD_SPACING)
            is_selected = card in selected_cards
            self.draw_card(screen, card, card_x, center_y, face_up, is_selected, scale)
            
    def get_card_rect(self, card_index, total_cards, center_x, center_y, scale=1.0):
        """获取卡牌的碰撞检测矩形"""
        total_width = total_cards * (CARD_WIDTH * scale + CARD_SPACING) - CARD_SPACING
        start_x = center_x - total_width // 2
        x = start_x + card_index * (CARD_WIDTH * scale + CARD_SPACING)
        y = center_y - (CARD_HEIGHT * scale) // 2
        return pygame.Rect(x, y, CARD_WIDTH * scale, CARD_HEIGHT * scale)


class Button:
    """按钮组件"""
    
    def __init__(self, x, y, width, height, text, font, action=None):
        self.rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        self.text = text
        self.font = font
        self.action = action
        self.enabled = True
        self.hovered = False
        
    def handle_event(self, event):
        """处理事件"""
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos) and self.enabled
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.enabled and self.action:
                self.action()
                return True
        return False
        
    def draw(self, screen):
        """绘制按钮"""
        if not self.enabled:
            color = COLORS['button_disabled']
        elif self.hovered:
            color = COLORS['button_hover']
        else:
            color = COLORS['button_normal']
            
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, (50, 50, 50), self.rect, 2, border_radius=8)
        
        text_surface = self.font.render(self.text, True, COLORS['text_white'])
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class PlayerArea:
    """玩家区域渲染器"""
    
    def __init__(self, position, fonts):
        self.position = position
        self.fonts = fonts
        self.card_renderer = CardRenderer(fonts)
        self.pos_config = PLAYER_POSITIONS[position]
        
    def draw(self, screen, player, show_cards=True, face_up=False):
        """绘制玩家区域"""
        x, y = self.pos_config['x'], self.pos_config['y']
        
        self._draw_player_info(screen, player, x, y)
        
        if show_cards and len(player.cards) > 0:
            cards_y = self._get_cards_y(y)
            selected = player.selected_cards if face_up else []
            if self.position in ['left', 'right']:
                self._draw_cards_vertical(
                    screen, player.cards, x, cards_y, 
                    face_up=face_up, selected_cards=selected,
                    scale=self._get_scale()
                )
            else:
                self.card_renderer.draw_cards_in_row(
                    screen, player.cards, x, cards_y, 
                    face_up=face_up, selected_cards=selected,
                    scale=self._get_scale()
                )
            
        if player.bet > 0:
            self._draw_bet(screen, player, x, y)
            
        if player.hand_type and face_up:
            self._draw_hand_type(screen, player, x, y)
            
    def _get_cards_y(self, base_y):
        """获取卡牌Y坐标"""
        if self.position == 'bottom':
            return base_y - 80
        elif self.position == 'top':
            return base_y + 60
        elif self.position == 'left':
            return base_y
        elif self.position == 'right':
            return base_y
        return base_y
        
    def _get_scale(self):
        """获取卡牌缩放比例"""
        if self.position in ['left', 'right']:
            return 0.7
        return 1.0
        
    def _draw_player_info(self, screen, player, x, y):
        """绘制玩家信息"""
        panel_width = 150
        panel_height = 60
        panel_x = x - panel_width // 2
        
        if self.position == 'bottom':
            panel_y = y + 30
        elif self.position == 'top':
            panel_y = y - 70
        elif self.position == 'left':
            panel_x = x - 90
            panel_y = y - 30
        elif self.position == 'right':
            panel_x = x + 30
            panel_y = y - 30
        else:
            panel_y = y
            
        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surface, COLORS['panel_bg'], panel_surface.get_rect(), border_radius=10)
        screen.blit(panel_surface, (panel_x, panel_y))
        
        name_color = COLORS['text_yellow'] if player.is_banker else COLORS['text_white']
        name_text = self.fonts['normal'].render(player.name, True, name_color)
        screen.blit(name_text, (panel_x + 10, panel_y + 8))
        
        coin_text = self.fonts['small'].render(f"金币: {player.coins}", True, COLORS['gold'])
        screen.blit(coin_text, (panel_x + 10, panel_y + 32))
        
        if player.is_banker:
            banker_text = self.fonts['small'].render("庄", True, COLORS['text_red'])
            screen.blit(banker_text, (panel_x + panel_width - 30, panel_y + 8))
            
    def _draw_bet(self, screen, player, x, y):
        """绘制下注金额"""
        bet_text = self.fonts['medium'].render(f"下注: {player.bet}", True, COLORS['gold'])
        bet_x = x - bet_text.get_width() // 2
        
        if self.position == 'bottom':
            bet_y = y - 150
        elif self.position == 'top':
            bet_y = y + 130
        elif self.position == 'left':
            bet_x = x - 110
            bet_y = y + 80
        elif self.position == 'right':
            bet_x = x + 50
            bet_y = y + 80
        else:
            bet_y = y
            
        screen.blit(bet_text, (bet_x, bet_y))
        
    def _draw_cards_vertical(self, screen, cards, center_x, center_y, face_up=True, selected_cards=None, scale=1.0):
        """纵向绘制卡牌（用于左右玩家）"""
        if selected_cards is None:
            selected_cards = []
            
        card_height = int(CARD_HEIGHT * scale)
        card_width = int(CARD_WIDTH * scale)
        spacing = 8
        
        total_height = len(cards) * (card_height + spacing) - spacing
        start_y = center_y - total_height // 2 + card_height // 2
        
        for i, card in enumerate(cards):
            card_y = start_y + i * (card_height + spacing)
            is_selected = card in selected_cards
            
            offset_x = 15 if is_selected else 0
            draw_x = center_x + offset_x if self.position == 'left' else center_x - offset_x
            
            self.card_renderer.draw_card(screen, card, draw_x, card_y, face_up, is_selected, scale)
            
    def _draw_hand_type(self, screen, player, x, y):
        """绘制牌型"""
        if player.hand_info:
            type_text = self.fonts['large'].render(player.hand_info['name'], True, COLORS['text_yellow'])
            type_x = x - type_text.get_width() // 2
            
            if self.position == 'bottom':
                type_y = y - 190
            elif self.position == 'top':
                type_y = y + 165
            elif self.position == 'left':
                type_x = x - 130
                type_y = y + 110
            elif self.position == 'right':
                type_x = x + 30
                type_y = y + 110
            else:
                type_y = y
                
            screen.blit(type_text, (type_x, type_y))
            
    def get_card_at_pos(self, pos, player, face_up=True):
        """获取点击位置的卡牌"""
        if len(player.cards) == 0 or not face_up:
            return None
            
        x, y = self.pos_config['x'], self.pos_config['y']
        cards_y = self._get_cards_y(y)
        scale = self._get_scale()
        
        if self.position in ['left', 'right']:
            card_height = int(CARD_HEIGHT * scale)
            card_width = int(CARD_WIDTH * scale)
            spacing = 8
            
            total_height = len(player.cards) * (card_height + spacing) - spacing
            start_y = cards_y - total_height // 2
            
            for i, card in enumerate(player.cards):
                card_rect = pygame.Rect(
                    x - card_width // 2,
                    start_y + i * (card_height + spacing),
                    card_width,
                    card_height
                )
                if card_rect.collidepoint(pos):
                    return card
        else:
            for i, card in enumerate(player.cards):
                card_rect = self.card_renderer.get_card_rect(i, len(player.cards), x, cards_y, scale)
                if card_rect.collidepoint(pos):
                    return card
        return None


class BettingPanel:
    """下注面板"""
    
    def __init__(self, x, y, fonts):
        self.x = x
        self.y = y
        self.fonts = fonts
        self.bet_amount = MIN_BET
        self.selected_amount = MIN_BET
        self.buttons = []
        self._create_buttons()
        
    def _create_buttons(self):
        """创建下注按钮"""
        button_y = self.y - 20
        button_width = 60
        button_height = 40
        spacing = 70
        
        bet_amounts = [100, 500, 1000, 2000, 5000]
        for i, amount in enumerate(bet_amounts):
            btn_x = self.x - 140 + i * spacing
            btn = Button(btn_x, button_y, button_width, button_height, 
                        str(amount), self.fonts['small'],
                        action=lambda a=amount: self.set_bet(a))
            btn.amount = amount
            self.buttons.append(btn)
            
    def set_bet(self, amount):
        """设置下注金额"""
        self.bet_amount = min(MAX_BET, max(MIN_BET, amount))
        self.selected_amount = amount
        
    def handle_event(self, event):
        """处理事件"""
        for btn in self.buttons:
            if btn.handle_event(event):
                return True
        return False
        
    def draw(self, screen):
        """绘制下注面板"""
        title = self.fonts['medium'].render("选择下注金额:", True, COLORS['text_white'])
        screen.blit(title, (self.x - title.get_width() // 2, self.y - 70))
        
        for btn in self.buttons:
            if btn.amount == self.selected_amount:
                pygame.draw.rect(screen, COLORS['highlight'], btn.rect.inflate(6, 6), 3, border_radius=10)
            btn.draw(screen)
            
        current_text = self.fonts['normal'].render(f"当前: {self.bet_amount}", True, COLORS['gold'])
        screen.blit(current_text, (self.x - current_text.get_width() // 2, self.y + 30))


class SettlementPanel:
    """结算面板"""
    
    def __init__(self, fonts):
        self.fonts = fonts
        self.visible = False
        self.results = {}
        
    def show(self, results):
        """显示结算面板"""
        self.visible = True
        self.results = results
        
    def hide(self):
        """隐藏结算面板"""
        self.visible = False
        
    def draw(self, screen):
        """绘制结算面板"""
        if not self.visible:
            return
            
        panel_width = 400
        panel_height = 300
        panel_x = (SCREEN_WIDTH - panel_width) // 2
        panel_y = (SCREEN_HEIGHT - panel_height) // 2
        
        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surface, COLORS['panel_bg'], panel_surface.get_rect(), border_radius=15)
        screen.blit(panel_surface, (panel_x, panel_y))
        
        title = self.fonts['large'].render("本局结算", True, COLORS['text_yellow'])
        screen.blit(title, (panel_x + (panel_width - title.get_width()) // 2, panel_y + 20))
        
        y_offset = 70
        for pos, result in self.results.items():
            name = result['player']
            win_lose = result['win_lose']
            is_win = result['is_win']
            is_tie = result.get('is_tie', False)
            
            if is_tie:
                color = COLORS['text_yellow']
                text = f"{name}: 平局 ({result['player_hand']})"
            else:
                color = COLORS['text_green'] if win_lose > 0 else COLORS['text_red']
                sign = "+" if win_lose > 0 else ""
                text = f"{name}: {sign}{win_lose} ({result['player_hand']})"
            
            text_surface = self.fonts['normal'].render(text, True, color)
            screen.blit(text_surface, (panel_x + 30, panel_y + y_offset))
            y_offset += 35
            
        continue_text = self.fonts['small'].render("点击继续...", True, COLORS['text_white'])
        screen.blit(continue_text, (panel_x + (panel_width - continue_text.get_width()) // 2, panel_y + panel_height - 40))


class UIRenderer:
    """UI主渲染器"""
    
    def __init__(self, screen, fonts):
        self.screen = screen
        self.fonts = fonts
        self.card_renderer = CardRenderer(fonts)
        
        self.player_areas = {
            pos: PlayerArea(pos, fonts) for pos in PLAYER_POSITIONS
        }
        
        self.betting_panel = BettingPanel(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 130, fonts)
        self.settlement_panel = SettlementPanel(fonts)
        
        self.buttons = {}
        self._create_buttons()
        
    def _create_buttons(self):
        """创建游戏按钮"""
        self.buttons['qiang'] = Button(
            SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 80,
            120, 50, "抢 庄", self.fonts['medium']
        )
        self.buttons['buqiang'] = Button(
            SCREEN_WIDTH // 2 + 100, SCREEN_HEIGHT - 80,
            120, 50, "不抢", self.fonts['medium']
        )
        self.buttons['xiapai'] = Button(
            SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 80,
            120, 50, "下注", self.fonts['medium']
        )
        self.buttons['liangpai'] = Button(
            SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80,
            120, 50, "亮牌", self.fonts['medium']
        )
        self.buttons['qingkong'] = Button(
            SCREEN_WIDTH // 2 + 100, SCREEN_HEIGHT - 80,
            120, 50, "清空", self.fonts['medium']
        )
        self.buttons['jixu'] = Button(
            SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80,
            120, 50, "继续", self.fonts['medium']
        )
        
    def draw_background(self):
        """绘制背景"""
        self.screen.fill(COLORS['bg_green'])
        
        for i in range(0, SCREEN_WIDTH, 50):
            pygame.draw.line(self.screen, COLORS['bg_dark'], (i, 0), (i, SCREEN_HEIGHT), 1)
        for i in range(0, SCREEN_HEIGHT, 50):
            pygame.draw.line(self.screen, COLORS['bg_dark'], (0, i), (SCREEN_WIDTH, i), 1)
            
    def draw_phase_info(self, phase, round_num):
        """绘制游戏阶段信息"""
        phase_names = {
            'init': '准备中',
            'qiangzhuang': '抢庄阶段',
            'xiazhu': '下注阶段',
            'fapai': '发牌阶段',
            'couniu': '凑牛阶段',
            'liangpai': '亮牌阶段',
            'jiesuan': '结算阶段',
            'end': '等待下一局',
        }
        
        phase_text = self.fonts['large'].render(f"第{round_num}局 - {phase_names.get(phase, '')}", 
                                                True, COLORS['text_white'])
        self.screen.blit(phase_text, (20, 20))
        
    def draw_center_pot(self, total_bet):
        """绘制中心筹码池"""
        pot_text = self.fonts['xlarge'].render(f"奖池: {total_bet}", True, COLORS['gold'])
        self.screen.blit(pot_text, (SCREEN_WIDTH // 2 - pot_text.get_width() // 2, 
                                     SCREEN_HEIGHT // 2 - pot_text.get_height() // 2))
        
    def handle_card_click(self, pos, player):
        """处理卡牌点击"""
        if player.position in self.player_areas:
            return self.player_areas[player.position].get_card_at_pos(pos, player)
        return None
