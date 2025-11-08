# 🏗️ AI GeoGuesser - System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE (Streamlit)                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Welcome    │  │   Panorama   │  │   Results Display    │  │
│  │   Screen     │→ │   Viewer     │→ │   Score & Map        │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      GAME LOGIC LAYER (Python)                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Location   │  │  Description │  │   Scoring Engine     │  │
│  │   Generator  │→ │  Generator   │  │   (geodesic calc)    │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    EXTERNAL SERVICES LAYER                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   OpenAI     │  │    geopy     │  │   Folium/OSM Maps    │  │
│  │  DALL-E 3    │  │   (distance) │  │   (visualization)    │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Detailed Data Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          GAME ROUND LIFECYCLE                            │
└─────────────────────────────────────────────────────────────────────────┘

1. START ROUND
   ↓
2. LOCATION SELECTION
   ┌──────────────────────────────────────┐
   │ get_random_location()                 │
   │ • Weighted random selection           │
   │ • 9 global regions                    │
   │ • Bias toward populated areas         │
   │ Returns: (latitude, longitude)        │
   └──────────────────────────────────────┘
   ↓
3. DESCRIPTION GENERATION
   ┌──────────────────────────────────────┐
   │ get_location_description(lat, lon)    │
   │ • Analyze coordinates                 │
   │ • Determine climate zone              │
   │ • Identify region characteristics     │
   │ Returns: text description             │
   └──────────────────────────────────────┘
   ↓
4. AI IMAGE GENERATION
   ┌──────────────────────────────────────┐
   │ generate_ai_panorama(lat, lon, desc)  │
   │ • Craft detailed prompt               │
   │ • Call OpenAI API (DALL-E 3)          │
   │ • Download generated image            │
   │ • Processing: 30-60 seconds           │
   │ Returns: PIL Image object             │
   └──────────────────────────────────────┘
   ↓
5. DISPLAY PANORAMA
   ┌──────────────────────────────────────┐
   │ Streamlit Image Display               │
   │ • Show AI-generated panorama          │
   │ • Render interactive world map        │
   │ • Wait for user interaction           │
   └──────────────────────────────────────┘
   ↓
6. USER MAKES GUESS
   ┌──────────────────────────────────────┐
   │ Folium Map Interaction                │
   │ • User clicks on map                  │
   │ • Capture click coordinates           │
   │ • Display selected location           │
   │ Returns: (guess_lat, guess_lon)       │
   └──────────────────────────────────────┘
   ↓
7. SCORE CALCULATION
   ┌──────────────────────────────────────┐
   │ calculate_score(actual, guess)        │
   │ • Calculate geodesic distance         │
   │ • Apply scoring algorithm             │
   │ • Max 5000 points                     │
   │ Returns: (score, distance_km)         │
   └──────────────────────────────────────┘
   ↓
8. DISPLAY RESULTS
   ┌──────────────────────────────────────┐
   │ Result Visualization                  │
   │ • Show score and distance             │
   │ • Display result map                  │
   │   - Actual location (green marker)    │
   │   - Guessed location (red marker)     │
   │   - Connecting line (blue)            │
   │ • Update total score                  │
   └──────────────────────────────────────┘
   ↓
9. NEXT ROUND or END GAME
   ↓
[Loop back to step 1 or finish]
```

---

## Component Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                           app.py (Main)                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Session State Management                                       │
│  ┌────────────────────────────────────────────────────┐        │
│  │ • game_state: start/generating/guessing/result     │        │
│  │ • total_score: accumulated points                  │        │
│  │ • round_number: current round                      │        │
│  │ • actual_location: (lat, lon)                      │        │
│  │ • guessed_location: (lat, lon)                     │        │
│  │ • panorama_image: PIL Image                        │        │
│  └────────────────────────────────────────────────────┘        │
│                                                                  │
│  Core Functions                                                 │
│  ┌────────────────────────────────────────────────────┐        │
│  │ get_random_location()                              │        │
│  │ get_location_description(lat, lon)                 │        │
│  │ generate_ai_panorama(lat, lon, desc)               │        │
│  │ calculate_score(actual, guess)                     │        │
│  │ create_map(center_lat, center_lon, zoom, marker)   │        │
│  │ create_result_map(actual, guess, distance)         │        │
│  └────────────────────────────────────────────────────┘        │
│                                                                  │
│  UI Rendering                                                   │
│  ┌────────────────────────────────────────────────────┐        │
│  │ • Markdown formatting                              │        │
│  │ • Custom CSS styling                               │        │
│  │ • Image display                                     │        │
│  │ • Interactive maps (st_folium)                     │        │
│  │ • Buttons and controls                             │        │
│  └────────────────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                        config.py (Settings)                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  • API Configuration (OpenAI settings)                          │
│  • Game Settings (scoring, difficulty)                          │
│  • Region Definitions (9 weighted regions)                      │
│  • Prompt Templates (realistic/vintage/artistic)                │
│  • UI Customization (colors, messages)                          │
│  • Feature Flags (hints, time limits, etc.)                     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                       utils.py (Helpers)                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  • save_game_results() - JSON persistence                       │
│  • load_game_statistics() - Analytics                           │
│  • get_difficulty_regions() - Region configs                    │
│  • generate_enhanced_prompt() - Style variations                │
│  • estimate_api_cost() - Cost calculator                        │
│  • get_region_hint() - Location hints                           │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    demo_mode.py (Demo Version)                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  • 8 pre-defined locations                                      │
│  • Placeholder image generation                                 │
│  • Full game mechanics without API calls                        │
│  • Perfect for testing and demos                                │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## State Machine Diagram

```
┌─────────┐
│  START  │
└────┬────┘
     │
     │ User clicks "Start New Round"
     ↓
┌────────────┐
│ GENERATING │ ← Picking location, generating AI image (30-60s)
└────┬───────┘
     │
     │ Image generated successfully
     ↓
┌──────────┐
│ GUESSING │ ← User studies panorama and clicks on map
└────┬─────┘
     │
     │ User clicks "Submit Guess"
     ↓
┌─────────┐
│ RESULT  │ ← Show score, distance, result map
└────┬────┘
     │
     ├─→ "Play Next Round" → back to GENERATING
     │
     └─→ "End Game" → back to START
```

---

## API Integration Flow

```
┌──────────────────────────────────────────────────────────────┐
│                      OpenAI DALL-E 3 API                      │
└──────────────────────────────────────────────────────────────┘

Request:
┌────────────────────────────────────────────────────────────┐
│ client.images.generate(                                    │
│   model="dall-e-3",                                        │
│   prompt="Create a highly realistic 360-degree...",       │
│   size="1792x1024",                                        │
│   quality="hd",                                            │
│   n=1                                                      │
│ )                                                          │
└────────────────────────────────────────────────────────────┘
         ↓
Response:
┌────────────────────────────────────────────────────────────┐
│ {                                                          │
│   "data": [{                                               │
│     "url": "https://oaidalleapi.../image.png",           │
│     "revised_prompt": "..."                               │
│   }]                                                       │
│ }                                                          │
└────────────────────────────────────────────────────────────┘
         ↓
Download & Display:
┌────────────────────────────────────────────────────────────┐
│ img_response = requests.get(image_url)                     │
│ img = Image.open(BytesIO(img_response.content))           │
│ st.image(img)                                              │
└────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                       geopy (Distance)                        │
└──────────────────────────────────────────────────────────────┘

Usage:
┌────────────────────────────────────────────────────────────┐
│ from geopy.distance import geodesic                        │
│                                                            │
│ actual = (lat1, lon1)                                      │
│ guess = (lat2, lon2)                                       │
│ distance_km = geodesic(actual, guess).kilometers           │
└────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                  Folium (Interactive Maps)                    │
└──────────────────────────────────────────────────────────────┘

Map Creation:
┌────────────────────────────────────────────────────────────┐
│ m = folium.Map(location=[lat, lon], zoom_start=4)          │
│                                                            │
│ # Add markers                                              │
│ folium.Marker([lat, lon],                                  │
│   icon=folium.Icon(color="green")).add_to(m)              │
│                                                            │
│ # Add connecting line                                      │
│ folium.PolyLine([loc1, loc2], color="blue").add_to(m)     │
│                                                            │
│ # Display in Streamlit                                     │
│ st_folium(m, width=900, height=500)                        │
└────────────────────────────────────────────────────────────┘
```

---

## Scoring Algorithm

```python
def calculate_score(actual_location, guessed_location):
    """
    Tiered scoring based on distance
    """
    distance_km = geodesic(actual, guessed).kilometers

    if distance_km < 1:
        return 5000  # Perfect!

    elif distance_km < 10:
        # Linear decrease: 4990 at 1km → 4900 at 10km
        return int(4990 - (distance_km * 10))

    elif distance_km < 50:
        # Steeper decrease: 4900 at 10km → 3900 at 50km
        return int(4900 - (distance_km * 15))

    elif distance_km < 200:
        # Continue decrease: 3900 at 50km → 2000 at 200km
        return int(4000 - (distance_km * 10))

    elif distance_km < 500:
        # Moderate decrease: 2000 at 200km → 1000 at 500km
        return int(3000 - (distance_km * 4))

    elif distance_km < 1000:
        # Slower decrease: 1000 at 500km → 500 at 1000km
        return int(2000 - (distance_km * 1))

    elif distance_km < 2000:
        # Very slow decrease: 500 at 1000km → ~100 at 2000km
        return int(1000 - (distance_km * 0.3))

    else:
        # Minimal points for very far guesses
        return max(0, int(500 - (distance_km * 0.1)))
```

**Scoring Curve:**
```
Points
5000 │●
     │ ●
4000 │  ●●
     │    ●●
3000 │      ●●
     │        ●●●
2000 │           ●●●
     │              ●●●●
1000 │                  ●●●●●●
     │                        ●●●●●●●●●●●●●●●●●
   0 └────────────────────────────────────────────→ Distance (km)
     0   100   200   500   1000   2000   5000
```

---

## File Dependencies

```
app.py
  ├─ imports: streamlit, openai, geopy, folium, PIL
  ├─ uses: OpenAI API
  └─ displays: st_folium maps

demo_mode.py
  ├─ imports: streamlit, geopy, folium, PIL
  ├─ uses: No external APIs
  └─ displays: st_folium maps, placeholder images

config.py
  ├─ imports: none (pure Python)
  └─ exports: configuration dictionaries

utils.py
  ├─ imports: json, os, datetime
  └─ exports: helper functions

requirements.txt
  └─ lists all Python dependencies
```

---

## Deployment Architecture (Future)

```
┌─────────────────────────────────────────────────────────┐
│                    Load Balancer (nginx)                 │
└───────────────────────┬─────────────────────────────────┘
                        │
          ┌─────────────┼─────────────┐
          ↓             ↓             ↓
    ┌─────────┐   ┌─────────┐   ┌─────────┐
    │ Server  │   │ Server  │   │ Server  │
    │    1    │   │    2    │   │    3    │
    └────┬────┘   └────┬────┘   └────┬────┘
         │             │             │
         └─────────────┼─────────────┘
                       │
         ┌─────────────┼─────────────┐
         ↓             ↓             ↓
    ┌─────────┐   ┌─────────┐   ┌─────────┐
    │ OpenAI  │   │Database │   │  CDN    │
    │   API   │   │(scores) │   │(images) │
    └─────────┘   └─────────┘   └─────────┘
```

---

## Security Considerations

```
┌─────────────────────────────────────────────────────────┐
│                  Security Measures                       │
├─────────────────────────────────────────────────────────┤
│                                                          │
│ 1. API Key Protection                                   │
│    • Store in environment variables                     │
│    • Never commit to git (.gitignore)                   │
│    • Use .env files for local development              │
│                                                          │
│ 2. Input Validation                                     │
│    • Validate latitude/longitude ranges                 │
│    • Sanitize user inputs                               │
│    • Rate limiting on API calls                         │
│                                                          │
│ 3. Cost Protection                                      │
│    • Rate limiting per user/session                     │
│    • Daily API call limits                              │
│    • Cost monitoring and alerts                         │
│                                                          │
│ 4. Data Privacy                                         │
│    • No PII collection                                  │
│    • Anonymous game sessions                            │
│    • Optional analytics only                            │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## Performance Metrics

```
Operation                    Time        Cost
─────────────────────────────────────────────────
Location Generation          <1ms        $0.00
Description Generation       <1ms        $0.00
AI Image Generation          30-60s      $0.08
Map Rendering                <500ms      $0.00
Distance Calculation         <1ms        $0.00
Result Display               <100ms      $0.00
─────────────────────────────────────────────────
Total per Round              30-60s      $0.08
```

---

This architecture ensures:
- ✅ Scalability (modular design)
- ✅ Maintainability (clear separation of concerns)
- ✅ Testability (demo mode, pure functions)
- ✅ Extensibility (config-driven, hooks for features)
- ✅ Performance (efficient algorithms, caching potential)
- ✅ Cost-effectiveness (optimization strategies)
