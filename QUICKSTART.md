# 🚀 Quick Start Guide

Get AI GeoGuesser running in 5 minutes!

## Step 1: Install Python Packages

```bash
pip install streamlit openai geopy folium streamlit-folium Pillow requests
```

## Step 2: Set Your OpenAI API Key

### Windows (PowerShell):
```powershell
$env:OPENAI_API_KEY="sk-your-key-here"
```

### Windows (Command Prompt):
```cmd
set OPENAI_API_KEY=sk-your-key-here
```

### Mac/Linux:
```bash
export OPENAI_API_KEY=sk-your-key-here
```

## Step 3: Run the App

```bash
streamlit run app.py
```

## Step 4: Play!

1. Click "Start New Round"
2. Wait 30-60 seconds for AI image generation
3. Study the panorama
4. Click on the map where you think it is
5. Submit your guess!

## 💡 Tips

- **First time?** The AI generation takes time - be patient!
- **Costs**: Each image costs ~$0.08 (DALL-E 3 HD)
- **Best results**: Look for architectural clues, vegetation, street styles
- **Score well**: Study the image carefully before guessing

## ⚠️ Common Issues

**"No module named X"**: Run `pip install -r requirements.txt`

**"API key not found"**: Make sure environment variable is set

**Map not showing**: Check internet connection

---

**Ready to play? Run `streamlit run app.py` and enjoy!** 🌍
