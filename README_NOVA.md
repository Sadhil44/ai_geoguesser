# 🧭 NOVA GeoGuesser

**AI-powered 360° panorama guessing game with agentic orchestration**

Built for the NOVA GenAI Hackathon • Showcases multi-agent systems, panoramic image generation, and real-time gameplay

---

## ✨ Features

### 🤖 Agentic AI System
- **Scene Planner Agent**: Analyzes location coordinates and generates panorama specifications using OSM data, biome estimation, and weather heuristics
- **Synthesis Orchestrator Agent**: Manages image generation pipeline with caching, QA checks, and retry logic
- **Fairness/Game Designer Agent**: Ensures balanced difficulty and appropriate hints
- **Judge/Scoring Agent**: Calculates scores with haversine distance, streak bonuses, and cheat detection

### 🌐 True 360° Panoramas
- **Equirectangular projection** (2:1 aspect ratio) for seamless sphere mapping
- **three.js viewer** with drag-to-rotate, scroll-to-zoom, and compass overlay
- **Quality assurance** checks for wrap continuity, aspect ratio, and file integrity
- **Smart caching** to reduce costs and latency

### 💾 Persistent Game State
- **SQLite database** tracks games, rounds, guesses, leaderboard, and analytics
- **Event logging** for all major actions (game started, round generated, guess submitted, etc.)
- **Leaderboard** with daily and all-time rankings

### 🎯 Complete Game Loop
- 5 rounds per game
- Distance-based scoring with streak bonuses
- Interactive world map for guessing
- Detailed result screens showing guess accuracy
- Final summary with statistics

### ⚙️ Judge Mode
- **Agents View**: Inspect execution logs, tool calls, and agent state for each round
- **Security View**: (Ready for Airia integration)
- **Analytics View**: Real-time metrics on cache hits, costs, event breakdown

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+ installed
- OpenRouter API key ([get one here](https://openrouter.ai/keys))
- ~100MB disk space for generated images

### Installation

1. **Clone or download** the project

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your OpenRouter API key:
# OPENROUTER_API_KEY=sk-or-v1-your-actual-key-here
```

**⚠️ IMPORTANT**:
- Never commit your `.env` file to git (it's already in `.gitignore`)
- If you accidentally expose your API key, **rotate it immediately** at https://openrouter.ai/keys

4. **Initialize the database:**
```bash
python database.py
```

5. **Run the app:**
```bash
streamlit run nova_enhanced_app.py
```

6. **Open your browser** to the URL shown (usually `http://localhost:8501`)

---

## 🎮 How to Play

1. **Start Game**: Click "Start New Game" from the main menu

2. **Explore Panorama**:
   - Drag to look around the 360° view
   - Scroll to zoom in/out
   - Use the compass to orient yourself

3. **Make Your Guess**:
   - Click anywhere on the world map
   - Submit your guess

4. **View Results**:
   - See your distance error and points earned
   - View the actual location on the map
   - Proceed to the next round

5. **Complete 5 Rounds** and submit your score to the leaderboard!

---

## 🏗️ Architecture

### Project Structure

```
ai_geoguesser/
├── nova_enhanced_app.py      # Main Streamlit application
├── database.py                # SQLite schema and database operations
├── agents.py                  # Agent base classes and implementations
├── image_generator.py         # OpenRouter API integration
├── panorama_viewer.py         # three.js 360° viewer component
├── utils.py                   # Helper functions (location sampling, etc.)
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variable template
├── .gitignore                 # Git ignore rules
└── generated/                 # Generated/cached panoramas (created automatically)
```

### Data Flow

```
User Request
    ↓
Scene Planner Agent
    ↓ (lat/lng → prompt spec)
Synthesis Orchestrator Agent
    ↓ (prompt spec → image)
Image Generator (OpenRouter API)
    ↓ (raw image)
QA Pipeline (continuity, aspect ratio)
    ↓ (validated image)
Fairness/Game Designer Agent
    ↓ (difficulty tuning)
Display to User (three.js viewer)
    ↓ (user guess)
Judge/Scoring Agent
    ↓ (distance calculation, points)
Database (persistence)
```

### Agent Workflow

1. **Scene Planner**:
   - Input: `{lat, lng}`
   - Tools: `osm_lookup`, `elevation_biome`, `weather_stub`, `signage_style_heuristic`
   - Output: `prompt_spec` with biome, road type, architecture, etc.

2. **Synthesis Orchestrator**:
   - Input: `prompt_spec`
   - Tools: `cache_lookup`, `openrouter_image_gen`, `safety_screener`
   - Output: `image_path`, cost, QA scores
   - Includes retry logic and fallback handling

3. **Fairness/Game Designer**:
   - Input: `image_path`, `prompt_spec`, `difficulty`
   - Tools: `difficulty_tuner`, `hint_governor`
   - Output: difficulty tags, hint configuration

4. **Judge/Scoring**:
   - Input: actual coords, guess coords, previous distance
   - Tools: `haversine`, `streak_manager`, `cheat_guard`
   - Output: points, distance, streak bonus, validation flags

---

## 🧪 Testing Components

### Test Database
```bash
python database.py
```

### Test Agents
```bash
python agents.py
```

### Test Image Generation
```bash
python image_generator.py
```

### Test Panorama Viewer
```bash
python panorama_viewer.py
# Opens test_panorama_viewer.html - view in browser
```

---

## ⚙️ Configuration

### Environment Variables

Edit `.env` to customize:

```bash
# API Keys
OPENROUTER_API_KEY=your-key-here
IMAGE_MODEL=openai/dall-e-3

# Image Settings
PANO_WIDTH=1024
PANO_HEIGHT=512
IMAGE_GEN_TIMEOUT=120

# Game Settings
ROUNDS_PER_GAME=5
MAX_POINTS_PER_ROUND=5000
DISTANCE_DECAY=700
STREAK_BONUS_CAP=1.5

# Storage
CACHE_DIR=./generated
DATABASE_URL=sqlite:///./nova_geoguesser.db

# Features
ENABLE_CACHE=true
ENABLE_JUDGE_MODE=true
ENABLE_ANALYTICS=true
DEBUG_MODE=false
```

### Supported Image Models

Via OpenRouter:
- `openai/dall-e-3` (recommended, $0.08-0.12 per image)
- `openai/dall-e-2` (cheaper, lower quality)
- Other providers: check [OpenRouter models](https://openrouter.ai/models)

---

## 💰 Cost Estimation

### Per-Round Costs

| Model | Size | Quality | Cost |
|-------|------|---------|------|
| DALL-E 3 | 1024x512 | HD | $0.08 |
| DALL-E 3 | 1024x1024 | HD | $0.08 |
| DALL-E 3 | 1792x1024 | HD | $0.12 |

### Caching Benefits

- **First game (5 rounds)**: ~$0.40 (assuming no cache hits)
- **Subsequent games**: ~$0.00-0.20 (many cache hits on similar locations)

Cache effectiveness improves as more diverse locations are generated.

---

## 🏆 NOVA Hackathon Alignment

### Sponsor Prize Readiness

#### ✅ Agentuity (Multi-Agent Orchestration)
- **4 distinct agents** with clear separation of concerns
- **Tool-based architecture** (MCP-compatible design)
- **Retry logic** and state management
- **Execution logs** visible in Judge Mode
- **Agent hand-off** between planner → orchestrator → designer → judge

#### 🔜 Airia (Security & Policy)
- **Architecture ready** for integration
- Security View placeholder in Judge Mode
- Can add prompt/response filtering
- Policy violation detection

#### ✅ Looks Good, Works Good
- **Polished UI** with custom styling
- **Smooth 360° panorama viewer** using three.js
- **Responsive design** works on desktop and tablet
- **Real-time updates** and loading states
- **Professional aesthetics** with gradient accents

---

## 🎓 Demo Script

### 5-Minute Demo Flow

1. **Introduction** (30 sec)
   - "NOVA GeoGuesser: AI-powered geography game with agentic orchestration"
   - Show main menu, explain concept

2. **Start Game** (1 min)
   - Click "Start New Game"
   - **Highlight**: Watch agents work (loading spinner shows agent activity)
   - Panorama loads with 360° viewer

3. **Explore Panorama** (1 min)
   - Drag around to show 360° capability
   - Point out compass, controls
   - Zoom in/out to inspect details

4. **Make Guess** (30 sec)
   - Click on map
   - Submit guess
   - Show result screen with distance and points

5. **Judge Mode** (1.5 min)
   - Navigate to Judge Mode
   - **Agents View**: Show execution logs
     - Scene Planner tool calls (OSM lookup, biome estimation)
     - Synthesis Orchestrator (cache check, image generation)
     - Judge/Scoring agent (haversine calculation, streak logic)
   - **Analytics View**: Show cache stats, event log

6. **Leaderboard** (30 sec)
   - Show persistent scoring
   - Explain competitive element

7. **Wrap Up** (30 sec)
   - Summarize: "Agentic AI + 360° panoramas + real gameplay"
   - Mention sponsor alignment (Agentuity, Airia ready, polished UX)

---

## 📊 Judge Mode Features

### Agents View

Inspect detailed logs for every agent:

```json
{
  "agent_name": "ScenePlanner",
  "status": "completed",
  "retries": 0,
  "tool_calls": [
    {
      "tool_name": "osm_lookup",
      "parameters": {"lat": 40.7128, "lng": -74.0060},
      "result": {"road_class": "urban", "density": "dense"},
      "duration_ms": 5.2
    },
    ...
  ],
  "messages": [...]
}
```

### Analytics View

- **Event breakdown**: game_started, round_generated, guess_submitted, etc.
- **Cache statistics**: hit rate, total entries, average hits per entry
- **Cost tracking**: Total spend per session
- **Performance metrics**: Generation time, QA scores

---

## 🔧 Troubleshooting

### Common Issues

**"Image generation failed"**
- Check that your OpenRouter API key is correct in `.env`
- Verify you have sufficient credits at https://openrouter.ai
- Try a different model (e.g., `openai/dall-e-2` instead of `dall-e-3`)

**"Database locked"**
- Only one instance of the app can run at a time
- Close any other running instances
- Delete `nova_geoguesser.db` to reset (you'll lose data!)

**Panorama doesn't load**
- Check that `./generated/` directory exists and has images
- Verify image file isn't corrupted (open manually)
- Check browser console for JavaScript errors

**Slow performance**
- Enable caching: `ENABLE_CACHE=true` in `.env`
- Reduce image size: `PANO_WIDTH=512`, `PANO_HEIGHT=256`
- Use faster model: `IMAGE_MODEL=openai/dall-e-2`

---

## 🛣️ Future Enhancements

### Planned Features
- [ ] **Walk mode**: Navigate between multiple linked panoramas
- [ ] **Multiplayer**: Real-time competitive or cooperative modes
- [ ] **Custom regions**: Practice specific continents or countries
- [ ] **Difficulty tiers**: Easy (famous cities) to Extreme (random anywhere)
- [ ] **Hints system**: Spend points for clues (hemisphere, continent, biome)
- [ ] **Time pressure**: Countdown timer with time bonuses
- [ ] **Achievements**: Badges for perfect guesses, streaks, region mastery
- [ ] **Mobile app**: React Native or PWA version

### Advanced Technical
- [ ] **Cubemap generation**: Fallback for models that don't support equirectangular
- [ ] **Tile stitching**: Multi-image composite panoramas
- [ ] **OCR detection**: Auto-blur readable text in generated images
- [ ] **NSFW filter**: Content safety screening
- [ ] **Face detection**: Remove identifiable people
- [ ] **Agentuity integration**: Full orchestration platform
- [ ] **Airia integration**: Prompt injection defense, policy enforcement

---

## 📜 License

MIT License - See LICENSE file for details

---

## 🙏 Acknowledgments

- **NOVA Hackathon** organizers and sponsors
- **OpenRouter** for unified API access
- **three.js** community for 360° rendering
- **Streamlit** for rapid app development
- **OpenStreetMap** for geographic data

---

## 📧 Contact

For questions, issues, or demo requests:
- Open an issue on GitHub
- Email: [your-email@example.com]

---

**Built with ❤️ for the NOVA GenAI Hackathon**
