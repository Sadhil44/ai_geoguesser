# 🌍 AI GeoGuesser - Project Overview

## NOVA Hackathon Submission

A revolutionary take on GeoGuesser that uses AI-generated panoramic images instead of real Google Street View photos. Players must identify locations based on AI-created street views, testing both their geography knowledge and ability to interpret AI-generated content.

---

## 📁 Project Structure

```
ai_geoguesser/
├── app.py                 # Main Streamlit application (PRODUCTION)
├── demo_mode.py          # Demo version without API costs (TESTING)
├── config.py             # Configuration and customization settings
├── utils.py              # Utility functions and helpers
├── requirements.txt      # Python dependencies
├── .env.example          # Example environment variables
├── .gitignore           # Git ignore file
├── README.md            # Complete documentation
├── QUICKSTART.md        # Quick start guide (5 min setup)
└── PROJECT_OVERVIEW.md  # This file
```

---

## 🚀 Quick Start (For Hackathon Demo)

### Option 1: Demo Mode (No API Costs)
```bash
pip install -r requirements.txt
streamlit run demo_mode.py
```
**Perfect for testing the game mechanics without spending money!**

### Option 2: Full Version (With AI Generation)
```bash
pip install -r requirements.txt
# Set your OpenAI API key
export OPENAI_API_KEY=your-key-here  # Mac/Linux
# OR
$env:OPENAI_API_KEY="your-key-here"  # Windows PowerShell

streamlit run app.py
```

---

## 🎮 Game Flow

1. **Start Round** → System picks random global location
2. **Generate Image** → AI creates photorealistic street view (30-60 sec)
3. **Player Studies** → Examines architecture, vegetation, style, signs
4. **Make Guess** → Clicks on interactive world map
5. **Score & Reveal** → Shows actual location, distance, and score
6. **Repeat** → Play multiple rounds, accumulate points

---

## 🏗️ Technical Architecture

### Frontend (Streamlit)
- **Main UI**: Clean, responsive interface with custom CSS
- **Interactive Maps**: Folium integration for clicking and results
- **Session State**: Manages game flow and score tracking
- **Real-time Updates**: Automatic rerun on state changes

### Backend (Python)
- **Location Generator**: Weighted random selection across 9 global regions
- **Description Engine**: Generates location characteristics from coordinates
- **AI Image Generator**: OpenAI DALL-E 3 API integration
- **Scoring System**: GeoGuesser-inspired distance-based algorithm
- **Map Renderer**: Folium maps with markers and polylines

### APIs & Services
- **OpenAI DALL-E 3**: HD image generation (1792x1024)
- **geopy**: Geodesic distance calculations
- **OpenStreetMap**: Base map tiles

---

## 💡 Key Features

### ✅ Implemented
- [x] Intelligent location picking (9 weighted regions)
- [x] AI panorama generation with DALL-E 3
- [x] Interactive click-to-guess maps
- [x] GeoGuesser-style scoring (0-5000 points)
- [x] Multi-round gameplay with total score
- [x] Visual result maps showing both locations
- [x] Demo mode for testing without API costs
- [x] Comprehensive configuration system
- [x] Responsive, modern UI

### 🎯 Potential Extensions (For Future)
- [ ] Time-based challenges with countdown
- [ ] Hint system (with point penalties)
- [ ] Multiplayer mode
- [ ] Persistent leaderboards
- [ ] Different image styles (vintage, futuristic)
- [ ] Difficulty modes (easy/hard regions)
- [ ] Image caching to reduce API costs
- [ ] Statistics dashboard
- [ ] Mobile-responsive design improvements

---

## 📊 File Descriptions

### `app.py` (Main Application)
**Purpose**: Production-ready game with AI image generation

**Key Functions**:
- `get_random_location()`: Weighted random location picker
- `get_location_description()`: Creates location characteristics
- `generate_ai_panorama()`: Calls DALL-E 3 API
- `calculate_score()`: Distance-based scoring algorithm
- `create_map()` / `create_result_map()`: Interactive Folium maps

**States**: start → generating → guessing → result

### `demo_mode.py` (Demo Version)
**Purpose**: Test game without API costs using placeholders

**Features**:
- 8 pre-defined demo locations
- Placeholder image generation
- Full game mechanics without API calls
- Perfect for hackathon demos and testing

### `config.py` (Configuration)
**Purpose**: Centralized settings and customization

**Configurable**:
- API settings (model, size, quality)
- Game settings (scoring, difficulty)
- Region definitions and weights
- Prompt templates for different styles
- UI colors and messages
- Feature flags (hints, time limits, etc.)

### `utils.py` (Utilities)
**Purpose**: Helper functions for extensions

**Includes**:
- `save_game_results()`: Save to JSON
- `load_game_statistics()`: Analyze performance
- `get_difficulty_regions()`: Different difficulty levels
- `generate_enhanced_prompt()`: Style variations
- `estimate_api_cost()`: Cost calculator
- `get_region_hint()`: Location hints

### `requirements.txt`
**Dependencies**:
```
streamlit==1.31.0       # Web framework
openai==1.12.0          # AI image generation
geopy==2.4.1            # Distance calculations
folium==0.15.1          # Interactive maps
streamlit-folium==0.16.0 # Streamlit-Folium bridge
Pillow==10.2.0          # Image processing
requests==2.31.0        # HTTP requests
```

---

## 💰 Cost Analysis

### DALL-E 3 Pricing
- **HD Quality (1792x1024)**: ~$0.08 per image
- **Standard Quality**: ~$0.04 per image

### Estimated Costs
- **10 rounds**: ~$0.80
- **50 rounds**: ~$4.00
- **Hackathon demo (20 rounds)**: ~$1.60

### Cost Optimization Tips
1. Use `demo_mode.py` for testing
2. Pre-generate images for demos
3. Switch to "standard" quality in config
4. Implement image caching (see utils.py)
5. Use DALL-E 2 for cheaper generation

---

## 🎨 Customization Examples

### Change Difficulty
```python
# In config.py
DIFFICULTY_MODE = "easy"  # or "hard", "extreme"
```

### Use Different Image Style
```python
# In config.py
DEFAULT_PROMPT_STYLE = "vintage"  # or "artistic", "futuristic"
```

### Adjust Scoring
```python
# In config.py
MAX_SCORE = 10000  # Double the points!
```

### Focus on Specific Regions
```python
# In config.py - modify REGIONS["medium"]
REGIONS["medium"] = [
    {"name": "Europe Only", "lat_range": (36, 71), "lon_range": (-10, 40), "weight": 100},
]
```

---

## 🐛 Troubleshooting

### "Module not found"
```bash
pip install -r requirements.txt --upgrade
```

### "OpenAI API key not found"
```bash
# Check environment variable is set
echo $OPENAI_API_KEY  # Mac/Linux
echo $env:OPENAI_API_KEY  # Windows PowerShell
```

### Map not displaying
- Check internet connection
- Clear browser cache
- Verify streamlit-folium installation

### Slow image generation
- Normal! DALL-E 3 takes 30-60 seconds
- Use demo_mode.py for instant results
- Consider DALL-E 2 for faster generation

---

## 🏆 Hackathon Presentation Strategy

### 1. Start with Demo Mode
- Quick, no waiting
- Show game mechanics
- Explain scoring system

### 2. Show Pre-Generated Images
- Have 2-3 AI images ready
- Display quality and realism
- Highlight variety

### 3. Live Generation (if time permits)
- Generate one image live
- Explain the process
- Show prompt engineering

### 4. Highlight Innovation
- AI-generated vs. real photos
- Unpredictability factor
- Educational potential

### 5. Discuss Technical Stack
- Streamlit for rapid development
- OpenAI for cutting-edge AI
- Folium for interactive maps
- Clean architecture

### 6. Show Code Quality
- Well-documented
- Modular design
- Easy to extend
- Configuration-driven

---

## 🎯 Scoring System Details

```
Distance        Score Range    Grade
---------       -----------    -----
< 1 km          5000          Perfect!
< 10 km         4900-4990     Excellent!
< 50 km         3900-4900     Great!
< 200 km        2000-4000     Good!
< 500 km        1000-3000     Not bad!
< 1000 km       500-2000      Keep trying!
> 1000 km       0-500         Better luck!
```

---

## 📈 Future Roadmap

### Phase 1 (Post-Hackathon)
- [ ] Implement image caching
- [ ] Add persistent leaderboard
- [ ] Create statistics dashboard
- [ ] Mobile optimization

### Phase 2 (Advanced Features)
- [ ] Multiplayer mode with rooms
- [ ] Time-based challenges
- [ ] Hint system
- [ ] Achievement system
- [ ] Social sharing

### Phase 3 (Scaling)
- [ ] Database integration
- [ ] User accounts
- [ ] API rate limiting
- [ ] CDN for cached images
- [ ] Analytics dashboard

---

## 🤝 Contributing

Ideas for extending this project:

1. **Better Prompts**: Improve AI image quality with prompt engineering
2. **More Regions**: Add more specific location categories
3. **Alternative APIs**: Test other image generation APIs
4. **UI Improvements**: Better mobile responsive, dark mode
5. **Game Modes**: Daily challenges, tournaments, themed rounds
6. **Educational Mode**: Learn about cultures and geography
7. **Accessibility**: Screen reader support, keyboard navigation

---

## 📞 Support & Resources

### Documentation
- [Streamlit Docs](https://docs.streamlit.io/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [Folium Documentation](https://python-visualization.github.io/folium/)
- [geopy Documentation](https://geopy.readthedocs.io/)

### API Status
- [OpenAI Status](https://status.openai.com/)

### Project Files
- **README.md**: Complete setup and usage guide
- **QUICKSTART.md**: 5-minute setup instructions
- **This file**: Project overview and architecture

---

## 📝 License & Credits

**Created for**: NOVA Hackathon 2024

**Technologies**:
- Streamlit (Web Framework)
- OpenAI DALL-E 3 (AI Image Generation)
- Folium (Interactive Maps)
- geopy (Geospatial Calculations)
- OpenStreetMap (Map Tiles)

**Inspired by**:
- GeoGuesser (gameplay mechanics)
- AI image generation advancements
- Educational geography games

---

## ✅ Pre-Demo Checklist

### Before Presenting:
- [ ] Test demo_mode.py works
- [ ] Have 3-5 pre-generated AI images ready
- [ ] Test on presentation laptop/screen
- [ ] Prepare talking points about innovation
- [ ] Have backup plan if internet fails
- [ ] Know your API costs
- [ ] Practice full playthrough (2-3 rounds)
- [ ] Prepare to explain code architecture
- [ ] Have NOVA Hackathon context ready

### During Demo:
- [ ] Start with demo_mode for reliability
- [ ] Show pre-generated images first
- [ ] Explain AI vs. real street view difference
- [ ] Let judges try guessing
- [ ] Show scoring system
- [ ] Highlight technical achievements
- [ ] Discuss future potential

---

## 🎊 Success Metrics

Your project successfully demonstrates:

✅ **Innovation**: Novel use of AI for geography gaming
✅ **Technical Skill**: Multiple API integrations, clean architecture
✅ **User Experience**: Intuitive, engaging gameplay
✅ **Scalability**: Configuration-driven, extensible design
✅ **Documentation**: Comprehensive guides and comments
✅ **Practicality**: Working demo with cost considerations

---

**Built with ❤️ for NOVA Hackathon**

**Good luck! 🚀🌍**
