import streamlit as st
import json
import os
import sqlite3
import hashlib
from datetime import datetime

st.set_page_config(
    page_title="Login",
    page_icon="🔒",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #f5f5f5;
    color: #333;
}
.stApp { background: #f5f5f5; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 5rem; }

.stTextInput > div > div > input {
    background: #fafafa !important;
    border: 1px solid #e0e0e0 !important;
    border-radius: 6px !important;
    color: #333 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.88rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #4f46e5 !important;
    box-shadow: 0 0 0 3px rgba(79,70,229,0.1) !important;
}
label {
    font-family: 'Inter', sans-serif !important;
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    color: #555 !important;
    letter-spacing: 0 !important;
}
.stButton > button {
    width: 100% !important;
    background: #4f46e5 !important;
    color: #fff !important;
    border: none !important;
    border-radius: 6px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    padding: 0.6rem !important;
    margin-top: 0.25rem !important;
    letter-spacing: 0 !important;
}
.stButton > button:hover { background: #4338ca !important; }
</style>
""", unsafe_allow_html=True)

# ── CONFIG ─────────────────────────────────────────────────────────────────
DB_PATH  = r"C:\live_logs\users.db"
LOG_FILE = r"C:\live_logs\anomaly_history.json"
HOST_ID  = "LOGIN_HOST"

# ── DATABASE SETUP ─────────────────────────────────────────────────────────
def hash_password(password: str) -> str:
    """SHA-256 hash of the password."""
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    """Create users table and seed a default admin account if empty."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role     TEXT DEFAULT 'user',
            created  TEXT DEFAULT (datetime('now'))
        )
    """)
    # Seed default admin — change password here before first run
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", hash_password("apt2024"), "admin")
        )
    conn.commit()
    conn.close()

def verify_user(username: str, password: str) -> bool:
    """Check credentials against the database."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT password FROM users WHERE username = ?",
        (username,)
    )
    row = c.fetchone()
    conn.close()
    if row is None:
        return False
    return row[0] == hash_password(password)

# ── LOGGING ────────────────────────────────────────────────────────────────
def log_failed_attempt():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            history = json.load(f)
    else:
        history = {}
    if HOST_ID not in history:
        history[HOST_ID] = []
    history[HOST_ID].append(datetime.now().isoformat())
    with open(LOG_FILE, "w") as f:
        json.dump(history, f, indent=2)

# ── INIT ───────────────────────────────────────────────────────────────────
init_db()

# ── SESSION STATE ──────────────────────────────────────────────────────────
if "failed_attempts" not in st.session_state:
    st.session_state.failed_attempts = 0
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "locked" not in st.session_state:
    st.session_state.locked = False

# ── UI ─────────────────────────────────────────────────────────────────────
col = st.columns([1, 2, 1])[1]

with col:
    st.markdown("""
    <div style="background:#fff;border-radius:8px;box-shadow:0 2px 12px rgba(0,0,0,0.08);
                padding:2.5rem 2rem 2rem 2rem;">
      <div style="text-align:center;margin-bottom:1.5rem">
        <div style="width:48px;height:48px;background:#4f46e5;border-radius:10px;
                    display:inline-flex;align-items:center;justify-content:center;
                    font-size:1.4rem;margin-bottom:0.75rem">🔒</div>
        <div style="font-size:1.3rem;font-weight:600;color:#111">Welcome back</div>
        <div style="font-size:0.82rem;color:#888;margin-top:4px">Sign in to your account</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.logged_in:
        st.success("You're signed in successfully.")

    elif st.session_state.locked:
        st.error(f"Account locked after {st.session_state.failed_attempts} failed attempts. Please contact your administrator.")

    else:
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", placeholder="Enter your password", type="password")

        if st.button("Sign in"):
            if verify_user(username, password):
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.session_state.failed_attempts += 1
                log_failed_attempt()
                if st.session_state.failed_attempts >= 5:
                    st.session_state.locked = True
                    st.rerun()
                st.error(f"Incorrect username or password. ({st.session_state.failed_attempts}/5 attempts)")