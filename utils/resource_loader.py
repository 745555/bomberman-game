"""
Resource Loader
Handles loading and caching of game resources
"""

import os
import pygame
from typing import Dict, Optional, Any, Tuple
from utils.logger import Logger


class ResourceLoader:
    """Manages loading and caching of game resources"""
    
    def __init__(self):
        self.logger = Logger(__name__)
        self.images: Dict[str, pygame.Surface] = {}
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.fonts: Dict[str, pygame.font.Font] = {}
        self.data: Dict[str, Any] = {}
        
        # Resource paths
        self.base_path = os.path.dirname(os.path.dirname(__file__))
        self.assets_path = os.path.join(self.base_path, 'assets')
        self.images_path = os.path.join(self.assets_path, 'images')
        self.sounds_path = os.path.join(self.assets_path, 'sounds')
        self.fonts_path = os.path.join(self.assets_path, 'fonts')
        self.data_path = os.path.join(self.assets_path, 'data')
    
    def load_image(self, filename: str, convert_alpha: bool = True) -> pygame.Surface:
        """Load and cache an image"""
        if filename in self.images:
            return self.images[filename]
        
        file_path = os.path.join(self.images_path, filename)
        
        try:
            image = pygame.image.load(file_path)
            if convert_alpha:
                image = image.convert_alpha()
            else:
                image = image.convert()
            
            self.images[filename] = image
            self.logger.info(f"Loaded image: {filename}")
            return image
            
        except pygame.error as e:
            self.logger.error(f"Failed to load image {filename}: {e}")
            # Return a placeholder surface
            placeholder = pygame.Surface((32, 32))
            placeholder.fill((255, 0, 255))  # Magenta for missing texture
            return placeholder
    
    def load_sound(self, filename: str) -> pygame.mixer.Sound:
        """Load and cache a sound"""
        if filename in self.sounds:
            return self.sounds[filename]
        
        file_path = os.path.join(self.sounds_path, filename)
        
        try:
            sound = pygame.mixer.Sound(file_path)
            self.sounds[filename] = sound
            self.logger.info(f"Loaded sound: {filename}")
            return sound
            
        except pygame.error as e:
            self.logger.error(f"Failed to load sound {filename}: {e}")
            # Return a silent sound
            return pygame.mixer.Sound()
    
    def load_font(self, filename: str, size: int) -> pygame.font.Font:
        """Load and cache a font"""
        key = f"{filename}:{size}"
        if key in self.fonts:
            return self.fonts[key]
        
        file_path = os.path.join(self.fonts_path, filename)
        
        try:
            font = pygame.font.Font(file_path, size)
            self.fonts[key] = font
            self.logger.info(f"Loaded font: {filename} size {size}")
            return font
            
        except pygame.error:
            # Fallback to system font
            try:
                font = pygame.font.SysFont(filename, size)
                self.fonts[key] = font
                self.logger.warning(f"Using system font for: {filename}")
                return font
            except pygame.error as e:
                self.logger.error(f"Failed to load font {filename}: {e}")
                # Return default font
                return pygame.font.Font(None, size)
    
    def get_system_font(self, name: str, size: int, bold: bool = False) -> pygame.font.Font:
        """Get system font"""
        key = f"system:{name}:{size}:{bold}"
        if key in self.fonts:
            return self.fonts[key]
        
        try:
            font = pygame.font.SysFont(name, size, bold)
            self.fonts[key] = font
            return font
        except pygame.error as e:
            self.logger.error(f"Failed to get system font {name}: {e}")
            return pygame.font.Font(None, size)
    
    def load_json(self, filename: str) -> Optional[Dict]:
        """Load and cache JSON data"""
        if filename in self.data:
            return self.data[filename]
        
        file_path = os.path.join(self.data_path, filename)
        
        try:
            import json
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.data[filename] = data
            self.logger.info(f"Loaded JSON data: {filename}")
            return data
            
        except (FileNotFoundError, json.JSONDecodeError, OSError) as e:
            self.logger.error(f"Failed to load JSON {filename}: {e}")
            return None
    
    def load_text(self, filename: str) -> Optional[str]:
        """Load text file"""
        file_path = os.path.join(self.data_path, filename)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except (FileNotFoundError, OSError) as e:
            self.logger.error(f"Failed to load text file {filename}: {e}")
            return None
    
    def create_surface(self, size: Tuple[int, int], color: Tuple[int, int, int] = (0, 0, 0), 
                      alpha: bool = False) -> pygame.Surface:
        """Create a new surface"""
        if alpha:
            surface = pygame.Surface(size, pygame.SRCALPHA)
            if len(color) == 3:
                color = (*color, 255)
        else:
            surface = pygame.Surface(size)
        
        surface.fill(color)
        return surface
    
    def create_gradient_surface(self, size: Tuple[int, int], 
                               start_color: Tuple[int, int, int],
                               end_color: Tuple[int, int, int],
                               direction: str = 'horizontal') -> pygame.Surface:
        """Create gradient surface"""
        surface = pygame.Surface(size, pygame.SRCALPHA)
        width, height = size
        
        if direction == 'horizontal':
            for x in range(width):
                t = x / width
                color = tuple(int(start_color[i] + (end_color[i] - start_color[i]) * t) 
                           for i in range(3))
                pygame.draw.line(surface, color, (x, 0), (x, height))
        elif direction == 'vertical':
            for y in range(height):
                t = y / height
                color = tuple(int(start_color[i] + (end_color[i] - start_color[i]) * t) 
                           for i in range(3))
                pygame.draw.line(surface, color, (0, y), (width, y))
        elif direction == 'diagonal':
            for x in range(width):
                for y in range(height):
                    t = (x + y) / (width + height)
                    color = tuple(int(start_color[i] + (end_color[i] - start_color[i]) * t) 
                               for i in range(3))
                    surface.set_at((x, y), color)
        
        return surface
    
    def create_circle_surface(self, radius: int, color: Tuple[int, int, int], 
                             alpha: int = 255) -> pygame.Surface:
        """Create a circle surface"""
        size = radius * 2 + 2
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        if len(color) == 3:
            color = (*color, alpha)
        
        pygame.draw.circle(surface, color, (radius + 1, radius + 1), radius)
        return surface
    
    def create_rounded_rect_surface(self, size: Tuple[int, int], 
                                   color: Tuple[int, int, int],
                                   radius: int, alpha: int = 255) -> pygame.Surface:
        """Create rounded rectangle surface"""
        surface = pygame.Surface(size, pygame.SRCALPHA)
        
        if len(color) == 3:
            color = (*color, alpha)
        
        pygame.draw.rect(surface, color, (0, radius, size[0], size[1] - 2 * radius))
        pygame.draw.rect(surface, color, (radius, 0, size[0] - 2 * radius, size[1]))
        pygame.draw.circle(surface, color, (radius, radius), radius)
        pygame.draw.circle(surface, color, (size[0] - radius, radius), radius)
        pygame.draw.circle(surface, color, (radius, size[1] - radius), radius)
        pygame.draw.circle(surface, color, (size[0] - radius, size[1] - radius), radius)
        
        return surface
    
    def preload_resources(self, resource_list: Dict[str, list]):
        """Preload multiple resources"""
        self.logger.info("Starting resource preloading...")
        
        for resource_type, files in resource_list.items():
            if resource_type == 'images':
                for filename in files:
                    self.load_image(filename)
            elif resource_type == 'sounds':
                for filename in files:
                    self.load_sound(filename)
            elif resource_type == 'fonts':
                for font_info in files:
                    if isinstance(font_info, tuple):
                        filename, size = font_info
                        self.load_font(filename, size)
                    else:
                        self.load_font(font_info, 16)  # Default size
            elif resource_type == 'data':
                for filename in files:
                    self.load_json(filename)
        
        self.logger.info("Resource preloading completed")
    
    def unload_resource(self, resource_type: str, key: str):
        """Unload a specific resource"""
        if resource_type == 'images' and key in self.images:
            del self.images[key]
        elif resource_type == 'sounds' and key in self.sounds:
            del self.sounds[key]
        elif resource_type == 'fonts' and key in self.fonts:
            del self.fonts[key]
        elif resource_type == 'data' and key in self.data:
            del self.data[key]
    
    def clear_cache(self, resource_type: Optional[str] = None):
        """Clear resource cache"""
        if resource_type is None:
            self.images.clear()
            self.sounds.clear()
            self.fonts.clear()
            self.data.clear()
            self.logger.info("Cleared all resource caches")
        elif resource_type == 'images':
            self.images.clear()
            self.logger.info("Cleared image cache")
        elif resource_type == 'sounds':
            self.sounds.clear()
            self.logger.info("Cleared sound cache")
        elif resource_type == 'fonts':
            self.fonts.clear()
            self.logger.info("Cleared font cache")
        elif resource_type == 'data':
            self.data.clear()
            self.logger.info("Cleared data cache")
    
    def get_cache_info(self) -> Dict[str, int]:
        """Get information about cached resources"""
        return {
            'images': len(self.images),
            'sounds': len(self.sounds),
            'fonts': len(self.fonts),
            'data': len(self.data)
        }
    
    def optimize_surfaces(self):
        """Optimize loaded surfaces for better performance"""
        for key, surface in self.images.items():
            if surface.get_flags() & pygame.SRCALPHA:
                # Already optimized
                continue
            self.images[key] = surface.convert()
        
        self.logger.info("Optimized surfaces for better performance")
    
    def save_cache_info(self, filename: str = 'resource_cache_info.json'):
        """Save cache information to file"""
        import json
        cache_info = self.get_cache_info()
        
        try:
            with open(filename, 'w') as f:
                json.dump(cache_info, f, indent=2)
            self.logger.info(f"Saved cache info to {filename}")
        except OSError as e:
            self.logger.error(f"Failed to save cache info: {e}")


# Global resource loader instance
resource_loader = ResourceLoader()
