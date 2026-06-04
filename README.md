# Bomberman Legendary - Advanced Audio Edition

A modern, feature-rich Bomberman game with an advanced audio system, power-ups, and professional code architecture.

## Features

### Core Gameplay
- Classic Bomberman mechanics with modern enhancements
- Multiple stages with increasing difficulty
- Smart enemy AI with different behavior patterns
- Bomb chain reactions and strategic gameplay
- Score system with multipliers

### Advanced Audio System
- **Professional Audio Manager**: Complete audio system with pooling and optimization
- **Dynamic Music**: Stage-based background music with smooth transitions
- **Sound Effects**: Comprehensive sound library with fallback synthesis
- **3D Audio**: Positional audio for immersive gameplay
- **Audio Controls**: In-game audio settings and controls
- **Fallback System**: Synthesized audio when sound files are missing

### Power-Up System
- **Shield**: Protects from one explosion
- **Bomb Power**: Increases explosion radius
- **Extra Bomb**: Allows placing more bombs
- **Speed Boost**: Increases movement speed
- **Heart**: Extra life
- **Double Score**: 2x score multiplier
- **Slow Enemies**: Temporarily slows all enemies

### Visual Effects
- Particle systems for explosions and effects
- Screen shake for impact feedback
- Smooth animations and transitions
- Professional UI with menus and HUD
- Visual feedback for all actions

### Technical Features
- **Modular Architecture**: Professional, maintainable code structure
- **Performance Monitoring**: Built-in FPS and memory tracking
- **Logging System**: Comprehensive debugging and monitoring
- **Resource Management**: Efficient loading and caching
- **Configuration System**: JSON-based settings management

## Installation

### Prerequisites
- Python 3.8 or higher
- pygame-ce 2.5.0 or higher
- NumPy 1.21.0 or higher

### Setup Instructions

1. **Clone or Download the Game**
   ```bash
   # If using git
   git clone <repository-url>
   cd bomberman_game
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   Or install manually:
   ```bash
   pip install pygame-ce>=2.5.0 numpy>=1.21.0 psutil>=5.8.0
   ```

3. **Run the Game**
   ```bash
   python main.py
   ```

## Controls

### In-Game Controls
- **Arrow Keys**: Move player
- **Space**: Place bomb
- **E**: Activate time slow power-up
- **Q**: Activate slow enemies power-up
- **R**: Restart current stage
- **Escape**: Pause game

### Menu Navigation
- **Mouse**: Navigate menus
- **Arrow Keys**: Navigate menu options
- **Enter/Return**: Select menu option
- **Escape**: Go back/Cancel

## Game Mechanics

### Basic Gameplay
1. Navigate the grid-based arena
2. Place bombs to destroy boxes and defeat enemies
3. Collect power-ups from destroyed boxes
4. Avoid enemy contact and bomb explosions
5. Clear all enemies to advance to the next stage

### Scoring System
- **Destroy Box**: 10 points
- **Defeat Enemy**: 50 points
- **Stage Clear**: 30 × stage number
- **Double Score**: 2x multiplier when active

### Power-Up Collection
- Boxes have a 35% chance to drop power-ups
- Power-ups have different rarities and effects
- Some power-ups are temporary (timed effects)
- Others provide permanent upgrades

## Audio System

### Features
- **Master Volume Control**: Overall audio volume
- **Music Volume**: Background music volume
- **SFX Volume**: Sound effects volume
- **3D Audio**: Positional sound effects
- **Mute Toggle**: Quick mute functionality
- **Fallback Synthesis**: Generated audio when files are missing

### Audio Configuration
The game uses `config/audio_config.json` for audio settings:
- Volume levels and audio format
- Music playlists and track information
- Sound effect metadata and categories
- Fallback synthesis parameters

### Audio Controls
Access audio settings through:
- Main Menu > Audio Controls
- In-game pause menu > Settings > Audio Controls

## Project Structure

```
bomberman_game/
|-- config/
|   |-- audio_config.json    # Audio configuration
|   |-- game_config.py       # Game settings
|   |-- colors.py            # Color definitions
|
|-- audio/
|   |-- sound_manager.py     # Main audio system
|   |-- sounds/              # Audio files
|   |   |-- music/           # Background music
|   |   |-- sfx/             # Sound effects
|
|-- game/
|   |-- core/
|   |   |-- game_engine.py   # Main game loop
|   |   |-- game_state.py    # Game state management
|   |   |-- event_handler.py # Input handling
|   |-- entities/
|   |   |-- player.py        # Player character
|   |   |-- enemy.py         # Enemy AI
|   |   |-- bomb.py          # Bomb mechanics
|   |   |-- card.py          # Power-up cards
|   |-- world/
|   |   |-- game_map.py      # Level layout
|   |   |-- tile.py          # Grid tiles
|   |   |-- level_generator.py # Procedural levels
|   |-- effects/
|   |   |-- particle.py      # Particle effects
|   |   |-- animation.py     # Animation system
|   |   |-- visual_effects.py # Visual effects
|
|-- ui/
|   |-- hud.py               # Game HUD
|   |-- menu.py              # Menu system
|   |-- settings_menu.py     # Settings interface
|   |-- audio_controls.py    # Audio settings
|
|-- utils/
|   |-- helpers.py           # Utility functions
|   |-- math_utils.py        # Mathematical utilities
|   |-- resource_loader.py   # Resource management
|   |-- logger.py            # Logging system
|   |-- performance.py       # Performance monitoring
|
|-- tests/                   # Test files
|-- main.py                  # Game entry point
|-- requirements.txt         # Dependencies
|-- README.md               # This file
```

## Configuration

### Game Settings
Modify `config/game_config.py` to adjust:
- Screen resolution and tile size
- Game balance parameters
- Difficulty settings
- Visual effect intensities

### Audio Settings
Modify `config/audio_config.json` to adjust:
- Volume levels and audio quality
- Music playlists and transitions
- Sound effect properties
- Fallback synthesis parameters

## Performance

### System Requirements
- **Minimum**: Python 3.8, 2GB RAM, integrated graphics
- **Recommended**: Python 3.10+, 4GB RAM, dedicated graphics
- **Storage**: ~100MB (including audio files)

### Performance Features
- **Frame Rate Limiter**: Consistent 60 FPS target
- **Memory Pooling**: Efficient object allocation
- **Resource Caching**: Optimized asset loading
- **Performance Monitoring**: Built-in FPS and memory tracking

### Troubleshooting
If experiencing performance issues:
1. Reduce visual effects in settings
2. Lower audio quality settings
3. Close background applications
4. Update graphics drivers

## Development

### Code Architecture
The game follows a modular, object-oriented design:
- **Separation of Concerns**: Clear module boundaries
- **Dependency Injection**: Loose coupling between components
- **Configuration-Driven**: JSON-based settings
- **Extensible Design**: Easy to add new features

### Adding Features
1. Create appropriate module in relevant directory
2. Follow existing code patterns and style
3. Update configuration files as needed
4. Add tests for new functionality
5. Update documentation

### Testing
Run tests with:
```bash
python -m pytest tests/
```

## Contributing

### Guidelines
- Follow existing code style and patterns
- Add appropriate comments and documentation
- Test new features thoroughly
- Update README for significant changes

### Bug Reports
Please report issues with:
- System information (OS, Python version)
- Steps to reproduce
- Expected vs actual behavior
- Any error messages

## License

This project is provided as-is for educational and entertainment purposes.

## Credits

### Development
- Game engine and architecture
- Audio system implementation
- Visual effects and UI design

### Assets
- Sound effects and music
- Visual assets and graphics
- Font rendering and text

## Support

For issues and questions:
1. Check this README first
2. Review the configuration files
3. Check the logs directory for error information
4. Report issues with detailed information

## Version History

### Current Version
- Complete refactored architecture
- Advanced audio system with fallback synthesis
- Professional UI and menu system
- Performance monitoring and logging
- Modular, extensible codebase

### Future Plans
- Additional game modes
- More enemy types and behaviors
- Enhanced visual effects
- Network multiplayer support
- Level editor functionality

---

**Enjoy playing Bomberman Legendary!**
