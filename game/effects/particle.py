"""
Particle System
Manages visual particle effects
"""

import pygame
from typing import Tuple


class Particle:
    """Visual particle for effects"""
    
    def __init__(self, x: float, y: float, vx: float, vy: float, 
                 life: float, color: Tuple[int, int, int], size: int):
        self.x = x
        self.y = y
        self.vx = vx  # Velocity x
        self.vy = vy  # Velocity y
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size
    
    def update(self, dt: float) -> bool:
        """Update particle, return True if particle should be removed"""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        return self.life <= 0
    
    def draw(self, surface: pygame.Surface, offset_y: int = 0):
        """Draw the particle"""
        if self.life > 0:
            # Fade based on life
            alpha = self.life / self.max_life
            color = (*self.color[:3], int(255 * alpha))
            
            pos = (int(self.x), int(self.y + offset_y))
            pygame.draw.circle(surface, color[:3], pos, self.size)


class ParticleSystem:
    """Manages multiple particle effects"""
    
    def __init__(self):
        self.particles = []
    
    def add_explosion(self, x: int, y: int, count: int = 10):
        """Add explosion particles"""
        import random
        for _ in range(count):
            self.particles.append(Particle(
                x=x, y=y,
                vx=random.uniform(-200, 200),
                vy=random.uniform(-200, 200),
                life=0.5,
                color=(255, 100, 30),
                size=random.randint(2, 4)
            ))
    
    def add_score(self, x: int, y: int):
        """Add score collection particles"""
        import random
        for _ in range(3):
            self.particles.append(Particle(
                x=x, y=y,
                vx=random.uniform(-50, 50),
                vy=random.uniform(-100, -20),
                life=0.3,
                color=(255, 215, 0),
                size=2
            ))
    
    def add_death(self, x: int, y: int):
        """Add death particles"""
        import random
        for _ in range(8):
            self.particles.append(Particle(
                x=x, y=y,
                vx=random.uniform(-150, 150),
                vy=random.uniform(-150, 150),
                life=1.0,
                color=(255, 50, 50),
                size=3
            ))
    
    def update(self, dt: float):
        """Update all particles"""
        self.particles = [p for p in self.particles if not p.update(dt)]
    
    def draw(self, surface: pygame.Surface, offset_y: int = 0):
        """Draw all particles"""
        for particle in self.particles:
            particle.draw(surface, offset_y)
    
    def clear(self):
        """Clear all particles"""
        self.particles.clear()
