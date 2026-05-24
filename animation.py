# -*- coding: utf-8 -*-
"""
动画模块
包含发牌动画、翻牌动画、筹码移动动画等
"""

import pygame
import math


class Animation:
    """动画基类"""
    
    def __init__(self, duration=1.0):
        self.duration = duration
        self.elapsed = 0.0
        self.finished = False
        
    def update(self, dt):
        """更新动画状态"""
        self.elapsed += dt
        if self.elapsed >= self.duration:
            self.elapsed = self.duration
            self.finished = True
        return self.get_progress()
        
    def get_progress(self):
        """获取动画进度 (0.0 - 1.0)"""
        if self.duration <= 0:
            return 1.0
        return min(1.0, self.elapsed / self.duration)
        
    def reset(self):
        """重置动画"""
        self.elapsed = 0.0
        self.finished = False


class CardDealAnimation(Animation):
    """发牌动画"""
    
    def __init__(self, card, start_pos, end_pos, duration=0.3):
        super().__init__(duration)
        self.card = card
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.current_pos = list(start_pos)
        
    def update(self, dt):
        progress = super().update(dt)
        t = self.ease_out_quad(progress)
        
        self.current_pos[0] = self.start_pos[0] + (self.end_pos[0] - self.start_pos[0]) * t
        self.current_pos[1] = self.start_pos[1] + (self.end_pos[1] - self.start_pos[1]) * t
        
        return self.current_pos
        
    def ease_out_quad(self, t):
        """缓出二次函数"""
        return t * (2 - t)


class CardFlipAnimation(Animation):
    """翻牌动画"""
    
    def __init__(self, duration=0.3):
        super().__init__(duration)
        self.scale_x = 1.0
        self.face_up = False
        
    def update(self, dt):
        progress = super().update(dt)
        
        if progress < 0.5:
            self.scale_x = 1.0 - progress * 2
            self.face_up = False
        else:
            self.scale_x = (progress - 0.5) * 2
            self.face_up = True
            
        return self.scale_x, self.face_up


class ChipMoveAnimation(Animation):
    """筹码移动动画"""
    
    def __init__(self, start_pos, end_pos, amount, duration=0.5):
        super().__init__(duration)
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.current_pos = list(start_pos)
        self.amount = amount
        
    def update(self, dt):
        progress = super().update(dt)
        t = self.ease_in_out_quad(progress)
        
        self.current_pos[0] = self.start_pos[0] + (self.end_pos[0] - self.start_pos[0]) * t
        self.current_pos[1] = self.start_pos[1] + (self.end_pos[1] - self.start_pos[1]) * t
        
        return self.current_pos
        
    def ease_in_out_quad(self, t):
        """缓入缓出二次函数"""
        if t < 0.5:
            return 2 * t * t
        return -1 + (4 - 2 * t) * t


class CoinJumpAnimation(Animation):
    """金币跳动动画"""
    
    def __init__(self, start_pos, amount, duration=0.5):
        super().__init__(duration)
        self.start_pos = start_pos
        self.current_pos = list(start_pos)
        self.amount = amount
        self.alpha = 255
        
    def update(self, dt):
        progress = super().update(dt)
        
        self.current_pos[0] = self.start_pos[0]
        self.current_pos[1] = self.start_pos[1] - progress * 50
        self.alpha = 255 * (1 - progress)
        
        return self.current_pos, self.alpha


class AnimationManager:
    """动画管理器"""
    
    def __init__(self):
        self.animations = []
        
    def add_animation(self, animation):
        """添加动画"""
        self.animations.append(animation)
        
    def update(self, dt):
        """更新所有动画"""
        active_animations = []
        for anim in self.animations:
            anim.update(dt)
            if not anim.finished:
                active_animations.append(anim)
        self.animations = active_animations
        
    def has_animations(self):
        """是否还有正在进行的动画"""
        return len(self.animations) > 0
        
    def clear(self):
        """清除所有动画"""
        self.animations = []
