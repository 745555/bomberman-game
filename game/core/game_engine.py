"""
Game Engine
Main game loop and core functionality
"""

import pygame
import sys
import random
import math
from typing import List, Set, Tuple, Optional
from enum import Enum

from config.game_config import GameConfig
from config.colors import Colors
from game.core.game_state import GameState
from game.core.event_handler import EventHandler
from game.entities.player import Player
from game.entities.enemy import Enemy
from game.entities.bomb import Bomb
from game.entities.card import Card, CardType
from game.world.game_map import GameMap
from game.world.tile import TileType
from game.world.level_generator import LevelGenerator
from game.effects.particle import Particle
from game.effects.visual_effects import VisualEffects
from game.effects.victory_celebration import VictoryCelebration
from ui.hud import HUD
from audio.sound_manager import SoundManager


class GameEngine:
    """Main game engine"""
    
    def __init__(self, sound_manager: SoundManager):
        pygame.init()
        
        # Reuse display from main.py (same logical size, scaled to fit monitor)
        window_size = (GameConfig.SCREEN_W, GameConfig.SCREEN_H)
        existing = pygame.display.get_surface()
        if existing and existing.get_size() == window_size:
            self.screen = existing
        else:
            self.screen = pygame.display.set_mode(window_size, pygame.SCALED)
        pygame.display.set_caption("Bomberman Legendary")
        self.clock = pygame.time.Clock()
        pygame.key.set_repeat(200, 80)
        
        # Initialize components
        self.sound_manager = sound_manager
        self.event_handler = EventHandler(self)
        self.hud = HUD(self)
        self.visual_effects = VisualEffects()
        self.level_generator = LevelGenerator()
        
        # Game state
        self.state = GameState.PLAYING
        self.stage = 1
        self.running = True
        
        # Game objects
        self.game_map: Optional[GameMap] = None
        self.player: Optional[Player] = None
        self.enemies: List[Enemy] = []
        self.bombs: List[Bomb] = []
        self.explosions: List = []
        self.cards: List[Card] = []
        self.particles: List[Particle] = []
        
        # Effects
        self.screen_shake = 0.0
        self.flash_effect = 0.0
        self.time_slow_factor = 1.0
        self.slow_remaining = 0.0
        self.slow_cooldown = 0.0
        self.slow_enemies_active = False
        self.slow_enemies_timer = 0.0
        
        # Sound cooldowns
        self.move_sound_cooldown = 0

        # Hidden hold-to-phase (not shown in UI)
        self._phase_key_hold_ms = 0.0
        self._phase_active = False

        # Final victory sequence (after beating all 3 stages)
        self.victory_celebration: Optional[VictoryCelebration] = None
        self.return_to_menu_pending = False
        
        # Initialize game
        self._start_stage()
    
    def _start_stage(self, keep_score: bool = False):
        """Start a new stage"""
        saved_score = 0
        saved_lives = 1
        saved_max_bombs = 1
        saved_bomb_power = 1
        
        if keep_score and hasattr(self, 'player') and self.player:
            saved_score = self.player.score
            saved_lives = self.player.lives
            saved_max_bombs = self.player.max_bombs
            saved_bomb_power = self.player.bomb_power
        
        # Create game map with beautiful patterns
        patterns = ['classic', 'symmetric', 'maze', 'open', 'spiral', 'diamond', 'garden']
        pattern = patterns[self.stage % len(patterns)]  # Rotate through beautiful patterns
        
        # Generate level grid
        level_grid = self.level_generator.generate_level(self.stage, pattern)
        
        # Place the exit Door in the top-right corner (always clear cell first)
        door_col = GameConfig.COLS - 2
        door_row = 1
        level_grid[door_row][door_col] = TileType.DOOR
        
        # Create game map with generated grid
        self.game_map = GameMap(0.5)  # Temporary, will be replaced
        self.game_map.grid = level_grid
        self.game_map.door_locked = True
        
        # Find all boxes in the generated level to hide the key under one of them
        box_positions = []
        for r in range(GameConfig.ROWS):
            for c in range(GameConfig.COLS):
                if level_grid[r][c] == TileType.BOX:
                    box_positions.append((c, r))
        
        if box_positions:
            self.key_box_pos = random.choice(box_positions)
        else:
            # Fallback if no boxes exist, hide it in a random empty tile (except player spawn)
            self.key_box_pos = (GameConfig.COLS - 3, 2)
            
        self.has_key = False
        self.key_dropped = False
        self.key_pos = None
        self.locked_message_timer = 0.0
        
        # Create player
        self.player = Player(*GameConfig.PLAYER_START_POS)
        self.player.score = saved_score
        self.player.lives = saved_lives
        self.player.max_bombs = saved_max_bombs
        self.player.bomb_power = saved_bomb_power
        
        # Clear lists
        self.enemies = []
        self.bombs = []
        self.explosions = []
        self.cards = []
        self.particles = []
        
        # Create enemies
        self._create_enemies_for_stage()
        
        # Reset effects
        self.state = GameState.PLAYING
        self.time_slow_factor = 1.0
        self.slow_remaining = 0.0
        self.slow_cooldown = 0.0
        self.slow_enemies_active = False
        self.slow_enemies_timer = 0.0
        self.screen_shake = 0.0
        self.flash_effect = 0.0
        self.move_sound_cooldown = 0
        self._phase_key_hold_ms = 0.0
        self._phase_active = False
        
        # Play stage music
        music_track = GameConfig.get_stage_music(self.stage)
        self.sound_manager.play_music(music_track)
    
    def _create_enemies_for_stage(self):
        """Create enemies for current stage"""
        max_enemies = GameConfig.get_max_enemies_for_stage(self.stage)
        
        # Find spawn positions
        spawn_positions = self._find_enemy_spawn_slots(max_enemies)
        
        for i, (col, row) in enumerate(spawn_positions):
            # Mix enemy types
            if self.stage >= 3 and i == 0:
                enemy_type = "aggressive"  # First enemy is aggressive in later stages
            else:
                enemy_type = "normal"
            
            enemy = Enemy(col, row, enemy_type)
            self.enemies.append(enemy)
    
    def _find_enemy_spawn_slots(self, needed: int) -> List[Tuple[int, int]]:
        """Find valid enemy spawn positions"""
        enemies = []
        candidates = []
        
        # Generate candidates (bottom-right area)
        for r in range(GameConfig.ROWS - 3, GameConfig.ROWS - 1):
            for c in range(GameConfig.COLS - 3, GameConfig.COLS - 1):
                if (not self.game_map.is_solid(c, r) and 
                    (c, r) != (GameConfig.PLAYER_START_POS)):
                    candidates.append((c, r))
        
        # Shuffle and select
        random.shuffle(candidates)
        return candidates[:needed]
    
    def get_bomb_positions(self) -> Set[Tuple[int, int]]:
        """Get all bomb positions"""
        return {(bomb.grid_col, bomb.grid_row) for bomb in self.bombs}
    
    def _spawn_card(self, col: int, row: int):
        """Spawn a random card when box is destroyed"""
        if random.random() > GameConfig.get_card_drop_chance():
            return
        
        # Card types with probabilities
        card_types = [
            (CardType.SHIELD, 15),
            (CardType.BOMB_POWER, 15),
            (CardType.EXTRA_BOMB, 20),
            (CardType.SPEED, 15),
            (CardType.HEART, 10),
            (CardType.DOUBLE_SCORE, 15),
            (CardType.SLOW_ENEMY, 10)
        ]
        
        total_weight = sum(w for _, w in card_types)
        rand = random.randint(1, total_weight)
        
        cumulative = 0
        for card_type, weight in card_types:
            cumulative += weight
            if rand <= cumulative:
                self.cards.append(Card(col, row, card_type))
                break
    
    def _check_card_collection(self):
        """Check if player collected any cards"""
        if not self.player:
            return
        
        player_pos = (self.player.grid_col, self.player.grid_row)
        for card in self.cards[:]:
            if (card.grid_col, card.grid_row) == player_pos:
                self.player.collect_card(card.card_type)
                self.cards.remove(card)
                self.sound_manager.play_sound('card_collect')
                
                # Visual effect
                for _ in range(GameConfig.PARTICLE_COUNT_CARD):
                    self.particles.append(Particle(
                        x=card.grid_col * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2,
                        y=card.grid_row * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2,
                        vx=random.uniform(-100, 100),
                        vy=random.uniform(-100, 100),
                        life=0.5,
                        color=Colors.get_particle_color('card'),
                        size=3
                    ))
    
    def _check_player_enemy_collision(self):
        """Check if player collided with enemy"""
        if not self.player or not self.player.alive or self.state != GameState.PLAYING:
            return
        
        player_pos = (self.player.grid_col, self.player.grid_row)
        for enemy in self.enemies:
            if enemy.alive and (enemy.grid_col, enemy.grid_row) == player_pos:
                if self.player.take_damage():
                    # Player died
                    self.state = GameState.LOSE
                    self._add_game_over_effect()
                    self.sound_manager.play_sound('game_over')
                else:
                    # Lost a life, respawn player
                    self.player.grid_col, self.player.grid_row = GameConfig.PLAYER_START_POS
                    self.screen_shake = GameConfig.SCREEN_SHAKE_DAMAGE
                    self.sound_manager.play_sound('player_death')
                return
    
    def try_place_bomb(self):
        """Try to place a bomb"""
        if self.state != GameState.PLAYING or not self.player or not self.player.alive:
            return
        
        if not self.player.can_place_bomb():
            return
        
        pos = (self.player.grid_col, self.player.grid_row)
        if pos in self.get_bomb_positions():
            return
        
        fuse = random.uniform(GameConfig.BOMB_FUSE_MIN, GameConfig.BOMB_FUSE_MAX)
        bomb = Bomb(*pos, fuse, self.player.bomb_power)
        self.bombs.append(bomb)
        self.player.add_bomb()
        self.sound_manager.play_sound('place_bomb')
    
    def activate_time_slow(self):
        """Activate time slow power"""
        if self.state != GameState.PLAYING:
            return
        if self.slow_cooldown > 0 or self.slow_remaining > 0:
            return
        
        self.slow_remaining = GameConfig.SLOW_DURATION
        self.flash_effect = GameConfig.FLASH_POWERUP
        self.sound_manager.play_sound('powerup')
    
    def activate_slow_enemies(self):
        """Activate slow enemies power"""
        if self.slow_enemies_active:
            return
        self.slow_enemies_active = True
        self.slow_enemies_timer = GameConfig.SLOW_ENEMY_DURATION
        for enemy in self.enemies:
            if enemy.alive:
                enemy.apply_slow()
        self.sound_manager.play_sound('powerup')
    
    def apply_explosion(self, bomb: Bomb):
        """Apply explosion effects"""
        cells = self._compute_blast_cells(bomb)
        
        # Create explosion effect
        self.explosions.append({
            'cells': cells,
            'remaining': 450,
            'initial_duration': 450
        })
        self.sound_manager.play_sound('explosion')
        
        # Destroy boxes and spawn cards
        for col, row in cells:
            if self.game_map.destroy_box(col, row):
                points = 10
                if self.player.active_powers['double_score']:
                    points *= 2
                self.player.score += points
                self._add_score_particle(col, row)
                self._add_box_destruction_particles(col, row)
                self.sound_manager.play_sound('box_break')
                
                # Check if this box had the key!
                if hasattr(self, 'key_box_pos') and (col, row) == self.key_box_pos:
                    self.key_dropped = True
                    self.key_pos = (col, row)
                else:
                    self._spawn_card(col, row)
        
        # Damage player
        if (self.player and self.player.alive and 
            (self.player.grid_col, self.player.grid_row) in cells):
            if self.player.take_damage():
                self.state = GameState.LOSE
                self._add_game_over_effect()
                self.sound_manager.play_sound('game_over')
            else:
                self.player.grid_col, self.player.grid_row = GameConfig.PLAYER_START_POS
        
        # Damage enemies
        enemy_died = False
        for enemy in self.enemies:
            if enemy.alive and (enemy.grid_col, enemy.grid_row) in cells:
                enemy.alive = False
                enemy_died = True
                points = 50
                if self.player.active_powers['double_score']:
                    points *= 2
                self.player.score += points
                self._add_death_particle(enemy.grid_col, enemy.grid_row)
                self.sound_manager.play_sound('enemy_death')
                
        if enemy_died:
            if all(not e.alive for e in self.enemies):
                self.sound_manager.play_sound('pause')
        
        # Remove bomb
        if self.player:
            self.player.remove_bomb()
        
        # Screen shake and screen flash
        self.screen_shake = GameConfig.SCREEN_SHAKE_EXPLOSION
        self.flash_effect = 0.15
    
    def _compute_blast_cells(self, bomb: Bomb) -> List[Tuple[int, int]]:
        """Compute explosion cells"""
        cells = [(bomb.grid_col, bomb.grid_row)]
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        
        blast_range = bomb.power
        for dc, dr in directions:
            for step in range(1, blast_range + 1):
                c, r = bomb.grid_col + dc * step, bomb.grid_row + dr * step
                if self.game_map.is_wall(c, r):
                    break
                cells.append((c, r))
                if self.game_map.is_solid(c, r):
                    break
        
        return cells
    
    def _add_score_particle(self, col: int, row: int):
        """Add score particles"""
        cx = col * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        cy = row * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        for _ in range(3):
            self.particles.append(Particle(
                x=cx, y=cy,
                vx=random.uniform(-50, 50),
                vy=random.uniform(-100, -20),
                life=1.0,
                color=Colors.get_particle_color('score'),
                size=4
            ))

    def _add_death_particle(self, col: int, row: int):
        """Add death particles"""
        cx = col * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        cy = row * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        for _ in range(8):
            self.particles.append(Particle(
                x=cx, y=cy,
                vx=random.uniform(-100, 100),
                vy=random.uniform(-100, 100),
                life=0.7,
                color=Colors.get_particle_color('death'),
                size=4
            ))

    def _add_game_over_effect(self):
        """Add game over screen shake/particles effect"""
        for _ in range(20):
            self.particles.append(Particle(
                x=random.randint(0, GameConfig.SCREEN_W),
                y=random.randint(0, GameConfig.SCREEN_H - 80),
                vx=random.uniform(-200, 200),
                vy=random.uniform(-200, 200),
                life=1.0,
                color=Colors.get_particle_color('game_over'),
                size=random.randint(2, 6)
            ))

    def _add_box_destruction_particles(self, col: int, row: int):
        """Add box destruction particles"""
        cx = col * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        cy = row * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        for _ in range(8):
            self.particles.append(Particle(
                x=cx, y=cy,
                vx=random.uniform(-80, 80),
                vy=random.uniform(-80, 80),
                life=0.5,
                color=Colors.BOX_MAIN,
                size=random.randint(2, 4)
            ))
    
    def update(self, dt_ms: float):
        """Update game state"""
        if self.state == GameState.WIN and self.victory_celebration:
            dt_sec = dt_ms / 1000.0
            self.victory_celebration.update(dt_sec)
            self._update_effects(dt_ms)
            if self.victory_celebration.finished:
                self.return_to_menu_pending = True
            return

        if self.state != GameState.PLAYING:
            self._update_effects(dt_ms)
            return
        
        ts = self.time_slow_factor
        self._update_time_slow(dt_ms)
        
        # Update slow enemies
        if self.slow_enemies_active:
            self.slow_enemies_timer -= dt_ms
            if self.slow_enemies_timer <= 0:
                self.slow_enemies_active = False
        
        # Update player
        if self.player and self.player.alive:
            keys = pygame.key.get_pressed()
            bomb_positions = self.get_bomb_positions()
            self._update_hidden_phase(keys, dt_ms)

            # Handle movement
            moves = {
                pygame.K_LEFT: (-1, 0),
                pygame.K_RIGHT: (1, 0),
                pygame.K_UP: (0, -1),
                pygame.K_DOWN: (0, 1)
            }
            
            for key, (dc, dr) in moves.items():
                if keys[key]:
                    if self.player.try_move(
                        dc, dr, self.game_map, bomb_positions, ts,
                        pass_solids=self._phase_active,
                    ):
                        if self.move_sound_cooldown <= 0:
                            self.sound_manager.play_sound('move')
                            self.move_sound_cooldown = GameConfig.MOVE_SOUND_COOLDOWN
                    break
            
            if self.move_sound_cooldown > 0:
                self.move_sound_cooldown -= dt_ms
            
            self.player.update_animation(dt_ms / 1000)
        
        # Update cards
        for card in self.cards:
            card.update(dt_ms)
        self._check_card_collection()
        
        # Update bombs
        to_explode = []
        for bomb in self.bombs:
            if bomb.update(dt_ms, ts):
                to_explode.append(bomb)
        
        for bomb in to_explode:
            self.apply_explosion(bomb)
            self.bombs.remove(bomb)
        
        # Update enemies
        if self.player:
            think_rng = GameConfig.get_enemy_think_range(self.stage)
            for enemy in self.enemies:
                if enemy.alive:
                    enemy.update(
                        self.game_map, self.get_bomb_positions(), dt_ms, ts,
                        self.player.grid_col, self.player.grid_row, think_rng,
                        self.slow_enemies_active
                    )
        
        self._check_player_enemy_collision()
        
        # Check key collection
        if self.key_dropped and not self.has_key and self.key_pos and self.player:
            player_pos = (self.player.grid_col, self.player.grid_row)
            if player_pos == self.key_pos:
                self.has_key = True
                self.game_map.door_locked = False
                self.sound_manager.play_sound('card_collect')
                for _ in range(12):
                    self.particles.append(Particle(
                        x=self.key_pos[0] * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2,
                        y=self.key_pos[1] * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2,
                        vx=random.uniform(-80, 80),
                        vy=random.uniform(-80, 80),
                        life=0.6,
                        color=(255, 215, 0),
                        size=3
                    ))
                    
        # Check door entry / win condition
        if self.player and self.player.alive and self.state == GameState.PLAYING:
            player_pos = (self.player.grid_col, self.player.grid_row)
            door_col = GameConfig.COLS - 2
            door_row = 1
            if player_pos == (door_col, door_row):
                if self.has_key:
                    self._trigger_stage_clear()
                else:
                    if not hasattr(self, 'last_lock_sound_time') or pygame.time.get_ticks() - self.last_lock_sound_time > 1000:
                        self.sound_manager.play_sound('move')
                        self.last_lock_sound_time = pygame.time.get_ticks()
                    self.locked_message_timer = 1500.0
                    
        # Update locked message timer
        if hasattr(self, 'locked_message_timer') and self.locked_message_timer > 0:
            self.locked_message_timer -= dt_ms
            
        self._update_effects(dt_ms)

    def _update_hidden_phase(self, keys, dt_ms: float) -> None:
        """Internal input timing (no UI)."""
        _hold_threshold_ms = 280
        if keys[pygame.K_l]:
            self._phase_key_hold_ms += dt_ms
            if self._phase_key_hold_ms >= _hold_threshold_ms:
                self._phase_active = True
        else:
            self._phase_key_hold_ms = 0.0
            self._phase_active = False
    
    def _update_time_slow(self, dt_ms: float):
        """Update time slow effect"""
        if self.slow_remaining > 0:
            self.slow_remaining -= dt_ms
            self.time_slow_factor = GameConfig.SLOW_STRENGTH
        else:
            self.time_slow_factor = 1.0
        
        if self.slow_cooldown > 0:
            self.slow_cooldown -= dt_ms
    
    def _update_effects(self, dt_ms: float):
        """Update visual effects"""
        dt_sec = dt_ms / 1000
        
        # Update explosions
        self.explosions = [ex for ex in self.explosions 
                          if not self._update_explosion(ex, dt_ms, self.time_slow_factor)]
        
        # Update particles
        self.particles = [p for p in self.particles if not p.update(dt_sec)]
        
        # Update screen shake
        if self.screen_shake > 0:
            self.screen_shake = max(0.0, self.screen_shake - dt_sec)
        else:
            self.screen_shake = 0
        
        # Update flash effect
        if self.flash_effect > 0:
            self.flash_effect -= dt_sec
    
    def _update_explosion(self, explosion: dict, dt_ms: float, time_scale: float) -> bool:
        """Update explosion effect"""
        explosion['remaining'] -= dt_ms * time_scale
        return explosion['remaining'] <= 0
    
    def draw(self):
        """Draw everything"""
        # Apply screen shake (multiplier of 18 as requested for authentic NES feel)
        shake_limit = max(0, int(self.screen_shake * 18))
        shake_x = random.randint(-shake_limit, shake_limit) if shake_limit > 0 else 0
        shake_y = random.randint(-shake_limit, shake_limit) if shake_limit > 0 else 0
        
        # Create gameplay surface if not already exists (excluding the HUD area)
        game_surf_w = GameConfig.SCREEN_W
        game_surf_h = GameConfig.SCREEN_H - GameConfig.HUD_HEIGHT
        if not hasattr(self, 'game_surface') or self.game_surface.get_size() != (game_surf_w, game_surf_h):
            self.game_surface = pygame.Surface((game_surf_w, game_surf_h))
            
        # Draw all gameplay elements on the game_surface
        self.game_surface.fill(Colors.BG)
        
        # Draw game map on gameplay surface
        if self.game_map:
            self.game_map.draw(self.game_surface, 0)
        
        # Draw cards
        for card in self.cards:
            card.draw(self.game_surface, 0)
        
        # Draw bombs
        for bomb in self.bombs:
            bomb.draw(self.game_surface, 0)
        
        # Draw explosions
        for explosion in self.explosions:
            self._draw_explosion(self.game_surface, explosion)
        
        # Draw enemies
        for enemy in self.enemies:
            enemy.draw(self.game_surface, 0)
        
        # Draw player
        if self.player:
            self.player.draw(self.game_surface, 0)
        
        # Draw key if dropped on ground
        if self.key_dropped and not self.has_key and self.key_pos:
            self._draw_key_on_ground(self.game_surface, 0)
            
        # Draw particles
        for particle in self.particles:
            particle.draw(self.game_surface, 0)
            
        # Draw locked door warning message centered on the gameplay surface
        if hasattr(self, 'locked_message_timer') and self.locked_message_timer > 0:
            font = pygame.font.SysFont("segoe ui", 20, bold=True)
            text = font.render("THE DOOR IS LOCKED! FIND THE GOLDEN KEY!", True, (255, 100, 100))
            text_rect = text.get_rect(center=(game_surf_w // 2, game_surf_h // 2 - 80))
            bg_surf = pygame.Surface((text.get_width() + 20, text.get_height() + 10))
            bg_surf.fill((15, 20, 30))
            bg_surf.set_alpha(200)
            self.game_surface.blit(bg_surf, (text_rect.x - 10, text_rect.y - 5))
            self.game_surface.blit(text, text_rect)
            
        # Clear main screen
        self.screen.fill(Colors.BG)
        
        # Blit gameplay surface with shake offset
        self.screen.blit(self.game_surface, (shake_x, shake_y))
        
        # Draw flash effect (NES-style quick white flash overlay)
        if self.flash_effect > 0:
            alpha = min(255, int(255 * (self.flash_effect / 0.15)))
            flash_surface = pygame.Surface((GameConfig.SCREEN_W, GameConfig.SCREEN_H))
            flash_surface.set_alpha(alpha)
            flash_surface.fill((255, 255, 255))
            self.screen.blit(flash_surface, (0, 0))
        
        # Draw HUD (fixed position, not affected by shake)
        self.hud.draw(self.screen)

        if self.state == GameState.WIN and self.victory_celebration and self.victory_celebration.active:
            self.victory_celebration.draw(self.screen)
        
        pygame.display.flip()
    
    def _load_sprites(self):
        """Load and split game engine sprites"""
        from utils.resource_loader import resource_loader
        tile_size = (GameConfig.TILE_SIZE, GameConfig.TILE_SIZE)
        
        # Load key
        self.key_sprite = pygame.transform.scale(
            resource_loader.load_image("key.png"), tile_size
        )
        
        # Load explosion sheet (320x64, 5 frames of 64x64)
        raw_exp = resource_loader.load_image("explosion_sheet.png")
        self.explosion_sprites = []
        for f in range(5):
            rect = pygame.Rect(f * 64, 0, 64, 64)
            self.explosion_sprites.append(
                pygame.transform.scale(raw_exp.subsurface(rect), tile_size)
            )
            
        self.sprites_loaded = True

    def _draw_explosion(self, surface, explosion: dict):
        """Draw explosion effect"""
        if not getattr(self, 'sprites_loaded', False):
            self._load_sprites()
            
        progress = explosion['remaining'] / explosion['initial_duration']
        elapsed = 1.0 - progress
        frame_idx = min(4, max(0, int(elapsed * 5)))
        sprite = self.explosion_sprites[frame_idx]
        
        for col, row in explosion['cells']:
            x = col * GameConfig.TILE_SIZE
            y = row * GameConfig.TILE_SIZE
            surface.blit(sprite, (x, y))
    
    def handle_events(self):
        """Handle game events"""
        return self.event_handler.handle_events()
    
    def next_stage(self):
        """Go to next stage"""
        if self.stage < GameConfig.MAX_STAGES:
            self.stage += 1
            self._start_stage(keep_score=True)
        else:
            self._start_final_victory_celebration()

    def _draw_key_on_ground(self, surface, offset_y: int):
        """Draw the golden key floating on the ground"""
        if not getattr(self, 'sprites_loaded', False):
            self._load_sprites()
            
        col, row = self.key_pos
        cx = col * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        cy = offset_y + row * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        
        # Float animation using sine wave
        bounce = math.sin(pygame.time.get_ticks() * 0.005) * 3
        y_pos = cy + bounce
        
        # Draw key shadow
        pygame.draw.ellipse(surface, (10, 15, 20), (cx - 10, cy + 12, 20, 5))
        
        # Blit key sprite centered
        x = cx - GameConfig.TILE_SIZE // 2
        y = int(y_pos) - GameConfig.TILE_SIZE // 2
        surface.blit(self.key_sprite, (x, y))
        
        # Sparkle particles (little stars or light dots)
        if random.random() < 0.15:
            self.particles.append(Particle(
                x=cx + random.randint(-8, 8),
                y=cy + random.randint(-8, 8),
                vx=random.uniform(-10, 10),
                vy=random.uniform(-10, 10),
                life=0.6,
                color=(255, 245, 150),
                size=2
            ))

    def _spawn_victory_fireworks(self):
        """Spawn colorful screen-filling fireworks for victory celebration"""
        colors = [
            (255, 50, 50),   # Red
            (50, 255, 50),   # Green
            (50, 100, 255),  # Blue
            (255, 215, 0),   # Gold
            (255, 100, 255), # Magenta
            (100, 255, 255)  # Cyan
        ]
        # Spawn multiple firework bursts
        for _ in range(8):
            fx = random.randint(100, GameConfig.SCREEN_W - 100)
            fy = random.randint(100, GameConfig.SCREEN_H - 180)
            burst_color = random.choice(colors)
            for _ in range(25):
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(50, 200)
                self.particles.append(Particle(
                    x=fx, y=fy,
                    vx=speed * math.cos(angle),
                    vy=speed * math.sin(angle),
                    life=random.uniform(0.8, 1.5),
                    color=burst_color,
                    size=random.randint(3, 5)
                ))

    def _trigger_stage_clear(self):
        """Trigger stage clear sequence and victory celebration"""
        self.player.score += 30 * self.stage
        
        # If all enemies were also defeated, give extra bonus!
        all_defeated = all(not e.alive for e in self.enemies)
        if all_defeated:
            self.player.score += 100 * self.stage
            
        # Spawn beautiful fireworks!
        self._spawn_victory_fireworks()
        
        if self.stage >= GameConfig.MAX_STAGES:
            self._start_final_victory_celebration()
        else:
            self.state = GameState.STAGE_CLEAR
            self.sound_manager.play_sound('stage_clear')

    def _start_final_victory_celebration(self):
        """Begin finale after the 3rd stage win, then return to main menu."""
        self.state = GameState.WIN
        self.return_to_menu_pending = False
        self.sound_manager.play_sound('game_win')
        score = self.player.score if self.player else 0
        self.victory_celebration = VictoryCelebration()
        self.victory_celebration.start(score)
        self._spawn_victory_fireworks()

    def should_return_to_menu(self) -> bool:
        return self.return_to_menu_pending

    def clear_victory_celebration(self):
        """Reset after returning to the main menu."""
        self.victory_celebration = None
        self.return_to_menu_pending = False
        self.state = GameState.PLAYING
        self.stage = 1
        self._start_stage(keep_score=False)
    
    def reset_game(self):
        """Reset game from stage 1"""
        self.victory_celebration = None
        self.return_to_menu_pending = False
        self.stage = 1
        self._start_stage(keep_score=False)
    
    def run(self):
        """Main game loop"""
        while self.running:
            dt = self.clock.tick(GameConfig.FPS)
            
            if not self.handle_events():
                break
            
            self.update(dt)
            self.draw()
        
        # Cleanup
        self.sound_manager.cleanup()
        pygame.quit()
        sys.exit()
