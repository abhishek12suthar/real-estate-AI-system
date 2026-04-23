"""
Session management with Redis persistence.
Falls back to in-memory storage if Redis is unavailable.
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
import uuid
import re
import json
import os


# ── Redis setup (optional — graceful fallback to in-memory) ───────────────────
_redis_client = None

def _get_redis():
    global _redis_client
    if _redis_client is not None:
        return _redis_client
    try:
        import redis
        url = os.getenv("REDIS_URL", "")
        if not url:
            return None
        _redis_client = redis.from_url(url, decode_responses=True, socket_connect_timeout=3)
        _redis_client.ping()          # fail fast if unreachable
        return _redis_client
    except Exception:
        _redis_client = None
        return None


SESSION_TTL = int(os.getenv("REDIS_SESSION_TTL", "86400"))   # default 24 h
_REDIS_PREFIX = "laik:session:"


# ── Serialisation helpers ─────────────────────────────────────────────────────
def _session_to_dict(session: "Session") -> dict:
    return {
        "user_id":       session.user_id,
        "id":            session.id,
        "messages":      session.messages,
        "created_at":    session.created_at.isoformat(),
        "last_activity": session.last_activity.isoformat(),
        "lead_data":     session.lead_data,
    }


def _dict_to_session(data: dict) -> "Session":
    s = Session.__new__(Session)
    s.user_id       = data["user_id"]
    s.id            = data["id"]
    s.messages      = data.get("messages", [])
    s.created_at    = datetime.fromisoformat(data["created_at"])
    s.last_activity = datetime.fromisoformat(data["last_activity"])
    s.lead_data     = data.get("lead_data", Session._default_lead_data())
    return s


# ── Session ───────────────────────────────────────────────────────────────────
class Session:
    """Single conversation session."""

    @staticmethod
    def _default_lead_data() -> dict:
        return {
            "bedroom":                      None,
            "purpose":                      None,
            "budget":                       None,
            "property_type":                None,
            "condition":                    None,
            "neighborhood":                 None,
            "footage":                      None,
            "questions_asked":              0,
            "is_qualified":                 False,
            "awaiting_switch_confirmation": False,
            "pending_switch_to":            None,
            "active_agent":                 None,
        }

    def __init__(self, user_id: str, session_id: Optional[str] = None):
        self.user_id       = user_id
        self.id            = session_id or f"{user_id}_{uuid.uuid4().hex[:8]}"
        self.messages: List[Dict] = []
        self.created_at    = datetime.now()
        self.last_activity = datetime.now()
        self.lead_data: Dict[str, Any] = Session._default_lead_data()

    # ── Mutation helpers ──────────────────────────────────────────────────────
    def add_message(self, role: str, content: str):
        self.messages.append({
            "role":      role,
            "content":   content,
            "timestamp": datetime.now().isoformat(),
        })
        self.last_activity = datetime.now()

    def get_recent_messages(self, count: int = 5) -> List[Dict]:
        return self.messages[-count:] if self.messages else []

    # ── Lead qualification helpers ────────────────────────────────────────────
    def check_lead_qualified(self) -> bool:
        return (
            self.lead_data["bedroom"]  is not None and
            self.lead_data["purpose"]  is not None and
            self.lead_data["budget"]   is not None
        )

    def get_missing_attributes(self) -> List[str]:
        missing = []
        for field in ("bedroom", "purpose", "budget"):
            if self.lead_data[field] is None:
                missing.append(field)
        return missing

    def get_missing_questions(self) -> List[str]:
        missing = []
        for field in ("bedroom", "purpose", "budget", "property_type", "condition", "neighborhood"):
            if self.lead_data[field] is None:
                missing.append(field)
        return missing

    def all_6_questions_answered(self) -> bool:
        return all(
            self.lead_data[f] is not None
            for f in ("bedroom", "purpose", "budget", "property_type", "condition", "neighborhood")
        )

    def extract_attributes_from_message(self, message: str):
        """Keyword-based attribute extraction (fallback when LLM is unavailable)."""
        message_lower = message.lower()

        # bedroom
        if self.lead_data["bedroom"] is None:
            bedroom_patterns = [
                (r'(\d+)\s*bedroom', 1),
                (r'(\d+)\s*bed\s*room', 1),
                (r'(\d+)\s*bed', 1),
                (r'one\s*bedroom',   '1'),
                (r'two\s*bedroom',   '2'),
                (r'three\s*bedroom', '3'),
                (r'four\s*bedroom',  '4'),
                (r'five\s*bedroom',  '5'),
            ]
            for pattern, default in bedroom_patterns:
                m = re.search(pattern, message_lower)
                if m:
                    self.lead_data["bedroom"] = m.group(1) if isinstance(default, int) else default
                    break

        # purpose
        if self.lead_data["purpose"] is None:
            if any(w in message_lower for w in ['home', 'live', 'living', 'residence', 'residential', 'primary residence', 'own']):
                self.lead_data["purpose"] = 'Residential'
            elif any(w in message_lower for w in ['investment', 'invest', 'rental', 'rent', 'income', 'lease']):
                self.lead_data["purpose"] = 'Investment'

        # budget
        if self.lead_data["budget"] is None:
            budget_patterns = [
                (r'(\d+)\s*\.\s*(\d{3})',    'thousand_dot'),
                (r'(\d+)\s*\-\s*(\d+)',      'range'),
                (r'up\s*to\s*(\d+)',         'max'),
                (r'(\d+)\s*(thousand|k)',    'thousand'),
                (r'(\d+)\s*(million|m)',     'million'),
                (r'(\d+)\s*\.\s*(\d+)',      'range_dot'),
                (r'(\d+)\s*between\s*(\d+)', 'range_dash'),
            ]
            for pattern, ptype in budget_patterns:
                m = re.search(pattern, message_lower)
                if m:
                    if ptype in ('range', 'range_dot', 'range_dash'):
                        lo, hi = int(m.group(1)), int(m.group(2))
                        mul = 1_000_000 if 'milh' in message_lower else (1_000 if 'mil' in message_lower or 'k' in message_lower else 1)
                        self.lead_data["budget"] = f"{lo*mul}-{hi*mul}"
                    elif ptype == 'max':
                        num = int(m.group(1))
                        mul = 1_000_000 if 'milh' in message_lower else (1_000 if 'mil' in message_lower or 'k' in message_lower else 1)
                        self.lead_data["budget"] = f"0-{num*mul}"
                    elif ptype == 'thousand':
                        self.lead_data["budget"] = str(int(m.group(1)) * 1_000)
                    elif ptype == 'thousand_dot':
                        self.lead_data["budget"] = str(int(m.group(1) + m.group(2)))
                    elif ptype == 'million':
                        self.lead_data["budget"] = str(int(m.group(1)) * 1_000_000)
                    break

        # property_type
        if self.lead_data["property_type"] is None:
            for key, val in {
                'apartment':   'Apartment',
                'house':       'House',
                'residential': 'Residential',
                'commercial':  'Commercial',
                'condo house': 'Condo house',
                'condominium': 'Condo house',
                'penthouse':   'Penthouse',
                'studio':      'Studio',
            }.items():
                if key in message_lower:
                    self.lead_data["property_type"] = val
                    break

        # condition
        if self.lead_data["condition"] is None:
            for key, val in {
                'under construction': 'Under Construction',
                'construction':       'Under Construction',
                'used':               'Used',
                'new':                'New',
                'launching':          'Launching',
                'under renovation':   'Under Renovation',
                'renovation':         'Under Renovation',
                'ready to move':      'Ready to Move',
                'ready':              'Ready to Move',
                'furnished':          'Furnished',
                'semi-furnished':     'Semi-Furnished',
                'semi furnished':     'Semi-Furnished',
            }.items():
                if key in message_lower:
                    self.lead_data["condition"] = val
                    break

        self.lead_data["is_qualified"] = self.check_lead_qualified()

    def clear(self):
        self.messages = []


# ── SessionManager ────────────────────────────────────────────────────────────
class SessionManager:
    """
    Manages user sessions.
    Persists to Redis when available; falls back to in-memory dict silently.
    """

    def __init__(self):
        self._memory: Dict[str, Session] = {}   # in-memory fallback
        r = _get_redis()
        if r:
            print("Session storage: Redis (persistent)")
        else:
            print("Session storage: in-memory (Redis not configured or unreachable)")

    # ── Internal Redis helpers ────────────────────────────────────────────────
    def _redis_key(self, session_id: str) -> str:
        return f"{_REDIS_PREFIX}{session_id}"

    def _load_from_redis(self, session_id: str) -> Optional[Session]:
        try:
            r = _get_redis()
            if not r:
                return None
            raw = r.get(self._redis_key(session_id))
            if raw:
                return _dict_to_session(json.loads(raw))
        except Exception:
            pass
        return None

    def _save_to_redis(self, session: Session):
        try:
            r = _get_redis()
            if not r:
                return
            r.set(
                self._redis_key(session.id),
                json.dumps(_session_to_dict(session)),
                ex=SESSION_TTL,
            )
        except Exception:
            pass

    def _delete_from_redis(self, session_id: str):
        try:
            r = _get_redis()
            if r:
                r.delete(self._redis_key(session_id))
        except Exception:
            pass

    # ── Public API ────────────────────────────────────────────────────────────
    def get_session(self, user_id: str, session_id: Optional[str] = None) -> Session:
        """Get existing session or create a new one."""
        # 1. Try Redis first
        if session_id:
            session = self._load_from_redis(session_id)
            if session and session.user_id == user_id:
                self._memory[session.id] = session   # sync to memory
                return session

        # 2. Try in-memory fallback
        if session_id and session_id in self._memory:
            existing = self._memory[session_id]
            if existing.user_id == user_id:
                return existing

        # 3. Create new session
        session = Session(user_id, session_id)
        self._memory[session.id] = session
        self._save_to_redis(session)
        return session

    def save_session(self, session: Session):
        """Persist a session (call after mutating session state)."""
        self._memory[session.id] = session
        self._save_to_redis(session)

    def get_history(self, session_id: str) -> List[Dict]:
        session = self._load_from_redis(session_id) or self._memory.get(session_id)
        return session.messages if session else []

    def clear_session(self, session_id: str):
        session = self._load_from_redis(session_id) or self._memory.get(session_id)
        if session:
            session.clear()
            self._save_to_redis(session)
            if session_id in self._memory:
                self._memory[session_id].clear()

    def cleanup_old_sessions(self, hours_old: int = 24):
        """Remove stale in-memory sessions (Redis TTL handles its own expiry)."""
        now = datetime.now()
        stale = [
            sid for sid, s in self._memory.items()
            if (now - s.last_activity).total_seconds() > hours_old * 3600
        ]
        for sid in stale:
            del self._memory[sid]
        if stale:
            print(f"Cleaned up {len(stale)} stale in-memory sessions")
