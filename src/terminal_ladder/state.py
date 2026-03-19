import sqlite3
import json
from pathlib import Path
from typing import Optional, Dict, List
from pydantic import BaseModel

class UserProfile(BaseModel):
    name: str
    skill_level: str
    preferred_shell: str
    completed_missions: List[str] = []

class StateStore:
    def __init__(self):
        self.db_path = Path.home() / ".terminal-ladder" / "data.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS profile (
                    id INTEGER PRIMARY KEY,
                    data TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS progress (
                    mission_id TEXT PRIMARY KEY,
                    score INTEGER,
                    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def get_profile(self) -> Optional[UserProfile]:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("SELECT data FROM profile WHERE id = 1").fetchone()
            if row:
                return UserProfile.model_validate_json(row[0])
        return None

    def save_profile(self, profile: UserProfile):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO profile (id, data) VALUES (1, ?)",
                (profile.model_dump_json(),)
            )

    def complete_mission(self, mission_id: str, score: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO progress (mission_id, score) VALUES (?, ?)",
                (mission_id, score)
            )
        
        profile = self.get_profile()
        if profile and mission_id not in profile.completed_missions:
            profile.completed_missions.append(mission_id)
            self.save_profile(profile)

    def get_completed_count(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("SELECT COUNT(*) FROM progress").fetchone()
            return row[0] if row else 0
