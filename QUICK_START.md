# 🚀 NOVA GeoGuesser - Quick Start Guide

**Get running in 5 minutes!**

---

## Step 1: Install Dependencies (2 min)

```bash
pip install -r requirements.txt
```

---

## Step 2: Configure API Key (1 min)

1. Copy the template:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your OpenRouter API key:
   ```
   OPENROUTER_API_KEY=sk-or-v1-your-actual-key-here
   ```

   Get your key at: https://openrouter.ai/keys

---

## Step 3: Run Setup (1 min)

```bash
python setup.py
```

**Expected output**: All checks should pass ✅

---

## Step 4: Start the App (1 min)

```bash
streamlit run nova_enhanced_app.py
```

**Or on Windows**, just double-click:
```
start_nova.bat
```

**Browser opens automatically** to http://localhost:8501

---

## That's It! 🎉

Now you can:
- ✅ Play complete 5-round games
- ✅ Explore 360° panoramas
- ✅ View Judge Mode with agent logs
- ✅ Submit scores to leaderboard

---

## Troubleshooting

**Problem**: "Image generation failed"
**Fix**: Check your API key in `.env` and verify you have credits at OpenRouter

**Problem**: "Module not found"
**Fix**: Run `pip install -r requirements.txt` again

**Problem**: Setup fails
**Fix**: Read the error message - it usually tells you exactly what's wrong

---

## Next Steps

1. **Play your first game** (5 minutes)
2. **Explore Judge Mode** to see agent logs
3. **Read README_NOVA.md** for full documentation
4. **Check SETUP_CHECKLIST.md** for detailed troubleshooting

---

## Quick Commands

| Command | Purpose |
|---------|---------|
| `python setup.py` | Verify installation |
| `streamlit run nova_enhanced_app.py` | Start the app |
| `python database.py` | Test database |
| `python agents.py` | Test agents |
| `python image_generator.py` | Test image gen |

---

**Questions?** See [README_NOVA.md](README_NOVA.md) or [SETUP_CHECKLIST.md](SETUP_CHECKLIST.md)

**Ready to demo!** 🧭🤖✨
