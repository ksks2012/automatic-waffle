# Hero Tower - Roguelike Game

A Heroes of Might and Magic inspired roguelike tower climbing game built with Python and Pygame.

## Features (Phase 1 - MVP)

### ✅ Completed
- **Basic Framework & UI**: Game skeleton with main interface and turn flow
- **Turn-based System**: Player/AI turn alternation with turn counter
- **Main UI**: Hero panel, turn display panel
- **Menu System**: Start menu and game over screen with interactive buttons
- **State Management**: Clean state transitions between menu, gameplay, and game over

### 🎮 Controls
- **Mouse**: Click buttons to interact
- **SPACE**: End player turn (in game)
- **ESC**: (Reserved for pause menu)

## Project Structure

```
game/
├── __init__.py
├── main.py              # Main entry point
├── constants.py         # Game constants and configuration
├── core/               # Core game systems
│   ├── __init__.py
│   ├── state_manager.py  # State management system
│   └── turn_system.py    # Turn-based game logic
├── states/             # Game states
│   ├── __init__.py
│   ├── menu_state.py     # Main menu
│   ├── game_state.py     # Gameplay state
│   └── game_over_state.py # Game over screen
└── ui/                 # UI components
    ├── __init__.py
    └── components.py     # Buttons, panels, etc.
```

## Installation

### Requirements
- Python 3.12+
- Pygame 2.5.0+

### Setup

1. Activate virtual environment:
```bash
source ../rt-sandbox/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

Or install the package:
```bash
pip install -e .
```

## Running the Game

### Method 1: Direct execution
```bash
python -m game.main
```

### Method 2: Using entry point (after pip install)
```bash
hero-op-rl
```

## Development Roadmap

### Phase 1: Basic Framework & UI ✅ (Current)
- [x] Game loop and state management
- [x] Turn-based system (player/AI alternation)
- [x] Main UI (hero panel, turn display)
- [x] Start/Game Over menus
- [x] Basic button interaction

### Phase 2: Combat System (Next)
- [ ] Hexagonal battle grid
- [ ] Basic unit movement
- [ ] Attack mechanics
- [ ] Simple AI for enemies
- [ ] Combat UI

### Phase 3: Hero & Growth System
- [ ] Hero leveling system
- [ ] Basic attribute upgrades
- [ ] Simple skill system
- [ ] Experience and progression

### Phase 4: Tower & Map Generation
- [ ] Simple floor progression
- [ ] Random event/battle selection
- [ ] Basic room types (combat, treasure, event)
- [ ] Map visualization

### Phase 5: Town & Resources
- [ ] Basic town system
- [ ] Troop recruitment
- [ ] Resource management
- [ ] Periodic reinforcements

## Testing

Current test points:
- ✅ Game launches successfully
- ✅ Main menu displays with working buttons
- ✅ State transitions (Menu → Game → Game Over)
- ✅ Turn system alternates between player and AI
- ✅ UI displays turn information correctly
- ✅ Player can end turn with button or SPACE key
- ✅ AI turn auto-advances after delay

## Next Steps

1. Implement hexagonal grid system for combat
2. Add basic unit movement mechanics
3. Create simple combat calculations
4. Design initial set of units and enemies

## License

MIT License
