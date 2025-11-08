"""
Database schema and models for NOVA GeoGuesser
SQLite backend for games, rounds, guesses, leaderboard, and cache
"""

import sqlite3
import os
import json
from datetime import datetime
from typing import Optional, Dict, List, Tuple
from contextlib import contextmanager

# Get database path from environment or use default
DB_PATH = os.getenv("DATABASE_URL", "sqlite:///./nova_geoguesser.db").replace("sqlite:///", "")

class Database:
    """SQLite database manager for NOVA GeoGuesser"""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.init_db()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def init_db(self):
        """Initialize database schema"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Games table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS games (
                    id TEXT PRIMARY KEY,
                    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    difficulty TEXT DEFAULT 'medium',
                    score_total INTEGER DEFAULT 0,
                    rounds_completed INTEGER DEFAULT 0,
                    player_alias TEXT,
                    metadata TEXT
                )
            """)

            # Rounds table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS rounds (
                    id TEXT PRIMARY KEY,
                    game_id TEXT REFERENCES games(id),
                    round_number INTEGER,
                    true_lat REAL,
                    true_lng REAL,
                    region_bin TEXT,
                    biome_bin TEXT,
                    road_class TEXT,
                    settlement_density TEXT,
                    prompt TEXT,
                    image_path TEXT,
                    seed TEXT,
                    projection TEXT DEFAULT 'equirectangular',
                    quality_tag TEXT,
                    seam_score REAL,
                    ocr_score REAL,
                    nsfw_score REAL,
                    generation_method TEXT,
                    generation_time_ms INTEGER,
                    generation_cost REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    agent_logs TEXT
                )
            """)

            # Guesses table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS guesses (
                    id TEXT PRIMARY KEY,
                    round_id TEXT REFERENCES rounds(id),
                    guess_lat REAL,
                    guess_lng REAL,
                    distance_km REAL,
                    points INTEGER,
                    streak_bonus REAL DEFAULT 0,
                    time_taken_seconds INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Leaderboard table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS leaderboard (
                    id TEXT PRIMARY KEY,
                    alias TEXT NOT NULL,
                    score_total INTEGER,
                    rounds_played INTEGER,
                    avg_distance_km REAL,
                    perfect_guesses INTEGER DEFAULT 0,
                    game_id TEXT REFERENCES games(id),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Cache table (for image generation caching)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cache (
                    key_hash TEXT PRIMARY KEY,
                    prompt TEXT,
                    model_name TEXT,
                    image_path TEXT,
                    width INTEGER,
                    height INTEGER,
                    hits INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Analytics/events table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT,
                    game_id TEXT,
                    round_id TEXT,
                    data TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create indexes for performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_rounds_game_id
                ON rounds(game_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_guesses_round_id
                ON guesses(round_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_leaderboard_score
                ON leaderboard(score_total DESC)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_cache_hash
                ON cache(key_hash)
            """)

            conn.commit()

    # ============================================
    # Game Operations
    # ============================================

    def create_game(self, game_id: str, difficulty: str = "medium",
                   player_alias: Optional[str] = None) -> Dict:
        """Create a new game"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO games (id, difficulty, player_alias)
                VALUES (?, ?, ?)
            """, (game_id, difficulty, player_alias))

            return {
                "id": game_id,
                "difficulty": difficulty,
                "player_alias": player_alias,
                "started_at": datetime.now().isoformat()
            }

    def update_game_score(self, game_id: str, score_total: int,
                         rounds_completed: int):
        """Update game score and completion status"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE games
                SET score_total = ?, rounds_completed = ?
                WHERE id = ?
            """, (score_total, rounds_completed, game_id))

    def complete_game(self, game_id: str):
        """Mark game as completed"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE games
                SET completed_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (game_id,))

    def get_game(self, game_id: str) -> Optional[Dict]:
        """Get game by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM games WHERE id = ?
            """, (game_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    # ============================================
    # Round Operations
    # ============================================

    def create_round(self, round_data: Dict) -> str:
        """Create a new round"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO rounds (
                    id, game_id, round_number, true_lat, true_lng,
                    region_bin, biome_bin, road_class, settlement_density,
                    prompt, image_path, seed, projection, quality_tag,
                    generation_method, generation_time_ms, generation_cost,
                    agent_logs
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                round_data['id'],
                round_data['game_id'],
                round_data.get('round_number', 1),
                round_data['true_lat'],
                round_data['true_lng'],
                round_data.get('region_bin'),
                round_data.get('biome_bin'),
                round_data.get('road_class'),
                round_data.get('settlement_density'),
                round_data.get('prompt'),
                round_data.get('image_path'),
                round_data.get('seed'),
                round_data.get('projection', 'equirectangular'),
                round_data.get('quality_tag', 'direct'),
                round_data.get('generation_method', 'direct'),
                round_data.get('generation_time_ms', 0),
                round_data.get('generation_cost', 0.0),
                json.dumps(round_data.get('agent_logs', {}))
            ))
            return round_data['id']

    def get_round(self, round_id: str) -> Optional[Dict]:
        """Get round by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM rounds WHERE id = ?
            """, (round_id,))
            row = cursor.fetchone()
            if row:
                data = dict(row)
                if data.get('agent_logs'):
                    data['agent_logs'] = json.loads(data['agent_logs'])
                return data
            return None

    def get_game_rounds(self, game_id: str) -> List[Dict]:
        """Get all rounds for a game"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM rounds
                WHERE game_id = ?
                ORDER BY round_number ASC
            """, (game_id,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    # ============================================
    # Guess Operations
    # ============================================

    def create_guess(self, guess_data: Dict) -> str:
        """Create a guess record"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO guesses (
                    id, round_id, guess_lat, guess_lng,
                    distance_km, points, streak_bonus, time_taken_seconds
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                guess_data['id'],
                guess_data['round_id'],
                guess_data['guess_lat'],
                guess_data['guess_lng'],
                guess_data['distance_km'],
                guess_data['points'],
                guess_data.get('streak_bonus', 0),
                guess_data.get('time_taken_seconds', 0)
            ))
            return guess_data['id']

    def get_round_guess(self, round_id: str) -> Optional[Dict]:
        """Get guess for a round"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM guesses WHERE round_id = ?
            """, (round_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    # ============================================
    # Leaderboard Operations
    # ============================================

    def add_leaderboard_entry(self, entry_data: Dict) -> str:
        """Add entry to leaderboard"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO leaderboard (
                    id, alias, score_total, rounds_played,
                    avg_distance_km, perfect_guesses, game_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                entry_data['id'],
                entry_data['alias'],
                entry_data['score_total'],
                entry_data['rounds_played'],
                entry_data.get('avg_distance_km', 0),
                entry_data.get('perfect_guesses', 0),
                entry_data.get('game_id')
            ))
            return entry_data['id']

    def get_leaderboard(self, limit: int = 100, scope: str = "all") -> List[Dict]:
        """Get leaderboard entries"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            if scope == "daily":
                cursor.execute("""
                    SELECT * FROM leaderboard
                    WHERE DATE(created_at) = DATE('now')
                    ORDER BY score_total DESC
                    LIMIT ?
                """, (limit,))
            else:  # all-time
                cursor.execute("""
                    SELECT * FROM leaderboard
                    ORDER BY score_total DESC
                    LIMIT ?
                """, (limit,))

            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    # ============================================
    # Cache Operations
    # ============================================

    def get_cached_image(self, key_hash: str) -> Optional[Dict]:
        """Get cached image by hash"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM cache WHERE key_hash = ?
            """, (key_hash,))
            row = cursor.fetchone()

            if row:
                # Update hit count and last accessed
                cursor.execute("""
                    UPDATE cache
                    SET hits = hits + 1,
                        last_accessed = CURRENT_TIMESTAMP
                    WHERE key_hash = ?
                """, (key_hash,))
                return dict(row)
            return None

    def add_to_cache(self, cache_data: Dict):
        """Add image to cache"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO cache (
                    key_hash, prompt, model_name, image_path,
                    width, height
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (
                cache_data['key_hash'],
                cache_data['prompt'],
                cache_data['model_name'],
                cache_data['image_path'],
                cache_data.get('width', 1024),
                cache_data.get('height', 512)
            ))

    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT
                    COUNT(*) as total_entries,
                    SUM(hits) as total_hits,
                    AVG(hits) as avg_hits_per_entry
                FROM cache
            """)
            row = cursor.fetchone()
            return dict(row) if row else {}

    # ============================================
    # Analytics Operations
    # ============================================

    def log_event(self, event_type: str, game_id: Optional[str] = None,
                  round_id: Optional[str] = None, data: Optional[Dict] = None):
        """Log analytics event"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO analytics (event_type, game_id, round_id, data)
                VALUES (?, ?, ?, ?)
            """, (event_type, game_id, round_id, json.dumps(data) if data else None))

    def get_analytics(self, event_type: Optional[str] = None,
                     limit: int = 1000) -> List[Dict]:
        """Get analytics events"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if event_type:
                cursor.execute("""
                    SELECT * FROM analytics
                    WHERE event_type = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                """, (event_type, limit))
            else:
                cursor.execute("""
                    SELECT * FROM analytics
                    ORDER BY timestamp DESC
                    LIMIT ?
                """, (limit,))

            rows = cursor.fetchall()
            result = []
            for row in rows:
                data = dict(row)
                if data.get('data'):
                    data['data'] = json.loads(data['data'])
                result.append(data)
            return result


# Singleton instance
_db_instance = None

def get_db() -> Database:
    """Get database singleton instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance


if __name__ == "__main__":
    # Test database creation
    db = get_db()
    print("✅ Database initialized successfully!")
    print(f"📁 Database location: {db.db_path}")

    # Test creating a game
    import uuid
    test_game_id = str(uuid.uuid4())
    game = db.create_game(test_game_id, difficulty="medium", player_alias="TestPlayer")
    print(f"✅ Test game created: {game}")

    # Get cache stats
    stats = db.get_cache_stats()
    print(f"📊 Cache stats: {stats}")
