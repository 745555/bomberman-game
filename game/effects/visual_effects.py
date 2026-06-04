"""
Visual Effects
Manages screen effects and visual enhancements
"""

import pygame
import random
import math
from typing import List, Tuple
from config.game_config import GameConfig
from config.colors import Colors


class VisualEffects:
    """Manages visual effects like screen shake and flash"""
    
    def __init__(self):
        self.screen_shake = 0.0
        self.flash_effect = 0.0
        self.particles = []
    
    def add_screen_shake(self, intensity: float, duration: float = 0.2):
        """Add screen shake effect"""
        self.screen_shake = max(self.screen_shake, intensity)
    
    def add_flash(self, intensity: float = 0.3):
        """Add flash effect"""
        self.flash_effect = max(self.flash_effect, intensity)
    
    def update(self, dt: float):
        """Update all visual effects"""
        # Update screen shake
        if self.screen_shake > 0:
            self.screen_shake -= dt
            if self.screen_shake < 0:
                self.screen_shake = 0
        
        # Update flash effect
        if self.flash_effect > 0:
            self.flash_effect -= dt
            if self.flash_effect < 0:
                self.flash_effect = 0
        
        # Update particles
        self.particles = [p for p in self.particles if not p.update(dt)]
    
    def get_screen_offset(self) -> Tuple[int, int]:
        """Get screen shake offset"""
        if self.screen_shake > 0:
            shake_x = random.randint(-int(self.screen_shake * 5), int(self.screen_shake * 5))
            shake_y = random.randint(-int(self.screen_shake * 5), int(self.screen_shake * 5))
            return shake_x, shake_y
        return 0, 0
    
    def draw_flash(self, surface: pygame.Surface):
        """Draw flash effect overlay"""
        if self.flash_effect > 0:
            flash_surface = pygame.Surface((GameConfig.SCREEN_W, GameConfig.SCREEN_H))
            flash_surface.set_alpha(int(100 * self.flash_effect))
            flash_surface.fill(Colors.FLASH_WHITE)
            surface.blit(flash_surface, (0, 0))
    
    def add_explosion_particles(self, x: int, y: int, count: int = 10):
        """Add explosion particles"""
        for _ in range(count):
            self.particles.append(Particle(
                x=x, y=y,
                vx=random.uniform(-200, 200),
                vy=random.uniform(-200, 200),
                life=0.5,
                color=Colors.PARTICLE_EXPLOSION,
                size=random.randint(2, 4)
            ))
    
    def add_score_particles(self, x: int, y: int):
        """Add score collection particles"""
        for _ in range(3):
            self.particles.append(Particle(
                x=x, y=y,
                vx=random.uniform(-50, 50),
                vy=random.uniform(-100, -20),
                life=0.3,
                color=Colors.PARTICLE_SCORE,
                size=2
            ))
    
    def add_death_particles(self, x: int, y: int):
        """Add death particles"""
        for _ in range(8):
            self.particles.append(Particle(
                x=x, y=y,
                vx=random.uniform(-150, 150),
                vy=random.uniform(-150, 150),
                life=1.0,
                color=Colors.PARTICLE_DEATH,
                size=3
            ))
    
    def add_card_particles(self, x: int, y: int):
        """Add card collection particles"""
        for _ in range(10):
            self.particles.append(Particle(
                x=x, y=y,
                vx=random.uniform(-100, 100),
                vy=random.uniform(-100, 100),
                life=0.5,
                color=Colors.PARTICLE_CARD,
                size=3
            ))
    
    def draw_particles(self, surface: pygame.Surface, offset_y: int = 0):
        """Draw all particles"""
        for particle in self.particles:
            particle.draw(surface, offset_y)
    
    def clear(self):
        """Clear all effects"""
        self.screen_shake = 0.0
        self.flash_effect = 0.0
        self.particles.clear()


class Particle:
    """Individual particle for visual effects"""
    
    def __init__(self, x: float, y: float, vx: float, vy: float, 
                 life: float, color: Tuple[int, int, int], size: int):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size
    
    def update(self, dt: float) -> bool:
        """Update particle, return True if should be removed"""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        return self.life <= 0
    
    def draw(self, surface: pygame.Surface, offset_y: int = 0):
        """Draw the particle"""
        if self.life > 0:
            # Fade based on remaining life
            alpha = self.life / self.max_life
            pos = (int(self.x), int(self.y + offset_y))
            pygame.draw.circle(surface, self.color, pos, self.size)


class TrailEffect:
    """Trail effect for moving objects"""
    
    def __init__(self, max_length: int = 10):
        self.max_length = max_length
        self.positions = []
        self.colors = []
    
    def add_position(self, x: int, y: int, color: Tuple[int, int, int]):
        """Add a new position to the trail"""
        self.positions.append((x, y))
        self.colors.append(color)
        
        # Limit trail length
        if len(self.positions) > self.max_length:
            self.positions.pop(0)
            self.colors.pop(0)
    
    def draw(self, surface: pygame.Surface, offset_y: int = 0):
        """Draw the trail"""
        for i, (pos, color) in enumerate(zip(self.positions, self.colors)):
            alpha = (i + 1) / len(self.positions) if self.positions else 1
            size = int(3 * alpha)
            if size > 0:
                y_pos = pos[1] + offset_y
                pygame.draw.circle(surface, color, (pos[0], y_pos), size)
    
    def clear(self):
        """Clear the trail"""
        self.positions.clear()
        self.colors.clear()


class GlowEffect:
    """Glow effect around objects"""
    
    def __init__(self, radius: int, color: Tuple[int, int, int]):
        self.radius = radius
        self.color = color
        self.pulse_phase = 0.0
    
    def update(self, dt: float):
        """Update glow animation"""
        self.pulse_phase += dt * 3
    
    def draw(self, surface: pygame.Surface, x: int, y: int, offset_y: int = 0):
        """Draw the glow effect"""
        y_pos = y + offset_y
        pulse = math.sin(self.pulse_phase) * 0.3 + 0.7
        
        # Draw multiple circles for glow effect
        for i in range(3, 0, -1):
            alpha = (255 // (4 - i)) * pulse
            radius = self.radius + i
            pygame.draw.circle(surface, (*self.color[:3], alpha), 
                             (x, y_pos), radius, 1)
