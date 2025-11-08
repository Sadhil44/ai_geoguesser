# 🚀 NOVA GeoGuesser - Setup Checklist

Follow this checklist to get your NOVA GeoGuesser app running!

---

## ✅ Pre-Setup (5 minutes)

### 1. Get Your OpenRouter API Key

- [ ] Go to https://openrouter.ai/keys
- [ ] Sign up or log in
- [ ] Click "Create Key"
- [ ] Copy your key (starts with `sk-or-v1-...`)
- [ ] **Store it safely** - you'll need it in step 3

**Cost**: OpenRouter requires credits. Add $5-10 to start (each image costs $0.08-0.12).

---

## 📦 Installation (5 minutes)

### 2. Install Python Dependencies

Open your terminal/command prompt in the project directory and run:

```bash
pip install -r requirements.txt
```

**Expected packages**:
- streamlit
- requests
- Pillow
- folium
- streamlit-folium
- geopy
- python-dotenv
- fastapi
- uvicorn
- python-multipart

**Troubleshooting**:
- If `pip` not found, try `python -m pip install -r requirements.txt`
- If you get permission errors, try `pip install --user -r requirements.txt`

---

## ⚙️ Configuration (2 minutes)

### 3. Set Up Environment Variables

**Option A: Manual Setup**

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` in a text editor

3. Find this line:
   ```
   OPENROUTER_API_KEY=your-openrouter-key-here
   ```

4. Replace `your-openrouter-key-here` with your actual API key from step 1:
   ```
   OPENROUTER_API_KEY=sk-or-v1-abc123...
   ```

5. Save and close the file

**Option B: Windows Quick Start**

Just run:
```bash
start_nova.bat
```

It will guide you through the setup!

---

## 🧪 Verification (3 minutes)

### 4. Run Setup Script

```bash
python setup.py
```

This will:
- ✅ Check Python version (3.8+ required)
- ✅ Verify all dependencies are installed
- ✅ Confirm .env file is configured
- ✅ Create necessary directories (`./generated`)
- ✅ Initialize SQLite database
- ✅ Test all 4 agent systems
- ✅ (Optional) Test image generation if API key is valid

**Expected output**:
```
✅ Python Version: PASSED
✅ Dependencies: PASSED
✅ Environment Config: PASSED
✅ Directories: PASSED
✅ Database: PASSED
✅ Agent System: PASSED
✅ Image Generation: PASSED

✨ All checks passed! You're ready to run NOVA GeoGuesser!
```

**If any checks fail**:
- Read the error message carefully
- Common fixes are listed at the end of the script output
- See "Troubleshooting" section below

---

## 🎮 Running the App (1 minute)

### 5. Start the Application

```bash
streamlit run nova_enhanced_app.py
```

**Or use the quick start script (Windows)**:
```bash
start_nova.bat
```

**Expected behavior**:
1. Terminal shows: `You can now view your Streamlit app in your browser`
2. Browser opens automatically to `http://localhost:8501`
3. You see the NOVA GeoGuesser main menu

---

## 🎯 First Playthrough (5 minutes)

### 6. Play Your First Game

1. **Main Menu**: Click "Start New Game"

2. **Wait for Generation** (~10-20 seconds):
   - Agents are planning the scene
   - Generating 360° panorama via OpenRouter
   - First generation takes longer (no cache)

3. **Explore Panorama**:
   - Drag to look around
   - Scroll to zoom
   - Use compass to orient

4. **Make a Guess**:
   - Click on the world map
   - Submit your guess

5. **View Results**:
   - See your distance and score
   - Proceed to next round

6. **Complete 5 Rounds** and submit to leaderboard!

---

## 🔍 Explore Judge Mode (Optional)

### 7. Inspect Agent Logs

1. Go to **Judge Mode** from the menu

2. **Agents View**:
   - See Scene Planner tool calls (OSM lookup, biome estimation)
   - See Synthesis Orchestrator (cache check, image generation)
   - See Judge/Scoring calculations

3. **Analytics View**:
   - Cache statistics
   - Event log
   - Cost tracking

This demonstrates the agentic architecture for hackathon judges!

---

## 🐛 Troubleshooting

### Common Issues & Fixes

#### "ModuleNotFoundError: No module named 'streamlit'"
**Fix**: Install dependencies
```bash
pip install -r requirements.txt
```

#### "Image generation failed: API error 401"
**Fix**: API key is invalid or missing
1. Check `.env` file has correct key
2. Verify key at https://openrouter.ai/keys
3. Make sure you have credits ($5 minimum recommended)

#### "Image generation failed: timeout"
**Fix**: Network or API slowness
1. Increase timeout in `.env`: `IMAGE_GEN_TIMEOUT=180`
2. Try again (might be temporary API issue)
3. Reduce image size: `PANO_WIDTH=512`, `PANO_HEIGHT=256`

#### "Database is locked"
**Fix**: Multiple instances running
1. Close all terminal windows running the app
2. Restart with `streamlit run nova_enhanced_app.py`

#### Panorama viewer shows broken image
**Fix**: Check generated images
1. Look in `./generated/` folder
2. Verify images exist and aren't corrupted
3. Try regenerating by starting a new game

#### "Address already in use" error
**Fix**: Port 8501 is occupied
```bash
streamlit run nova_enhanced_app.py --server.port 8502
```

#### Slow performance / high costs
**Fix**: Enable caching
1. In `.env`, set: `ENABLE_CACHE=true`
2. Cache hits cost $0.00
3. First 10-20 rounds build the cache

---

## 📊 Expected Costs

### Development Phase
- **Testing setup**: $0.08 (1 test image)
- **First complete game** (5 rounds): $0.40-$0.60 (no cache hits)
- **Subsequent games**: $0.00-$0.20 (many cache hits)

### Demo/Presentation
- **10 games with caching**: ~$2-3
- **Without caching**: ~$5-6

**Budget recommendation**: $10-15 for hackathon demo and testing

---

## ✨ Post-Setup

### Recommended Next Steps

1. **Play 2-3 games** to build up cache
2. **Explore Judge Mode** to see agent logs
3. **Check leaderboard** functionality
4. **Prepare demo script** (see README_NOVA.md)
5. **Test on different browsers** (Chrome, Firefox, Edge)

### Files You Can Safely Delete

- `nova_geoguesser.db` - Resets all games and scores
- `./generated/` folder - Clears cached images (increases costs)
- Individual `./generated/cache_*.jpg` files - Selective cache clearing

### Files You Should NEVER Commit to Git

- `.env` - Contains your API key!
- `nova_geoguesser.db` - Contains local data
- `./generated/*.jpg` - Generated images (can be large)

Already protected by `.gitignore`, but double-check before pushing!

---

## 🎓 Hackathon Preparation

### Demo Readiness Checklist

- [ ] App runs without errors
- [ ] At least 10 cached images exist (play a few games)
- [ ] Leaderboard has some test entries
- [ ] Judge Mode shows agent logs correctly
- [ ] Can complete full 5-round game in under 3 minutes
- [ ] Comfortable explaining agentic architecture
- [ ] Know where to show three.js panorama viewer
- [ ] Can navigate to all main screens smoothly

### Judge Talking Points

1. **Agentic Architecture**: 4 specialized agents with tool-based workflows
2. **True 360° Panoramas**: Equirectangular projection with three.js viewer
3. **Production-Ready**: Database persistence, caching, analytics
4. **Sponsor Alignment**: Agentuity (multi-agent), Airia (security ready), Looks Good Works Good (polished UX)

---

## 📞 Getting Help

If you encounter issues not covered here:

1. **Check the error message** - Often tells you exactly what's wrong
2. **Review README_NOVA.md** - Comprehensive documentation
3. **Run `python setup.py`** - Diagnoses most issues
4. **Check your `.env` file** - 90% of issues are misconfiguration
5. **Verify API credits** - Make sure you have funds at OpenRouter

---

**Good luck with your NOVA hackathon presentation! 🚀**
