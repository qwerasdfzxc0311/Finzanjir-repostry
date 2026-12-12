"""Small SQLite persistence layer for the development/pilot foundation."""
import os, sqlite3
from pathlib import Path
DB_PATH = os.getenv("FINZANJIR_DB_PATH", "./finzanjir.db")
def connect():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    return conn
def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS cases (
          id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, transaction_ref TEXT NOT NULL,
          risk_score INTEGER NOT NULL, risk_band TEXT NOT NULL, confidence TEXT NOT NULL,
          status TEXT NOT NULL, reasons_json TEXT NOT NULL, missing_json TEXT NOT NULL,
          source_id TEXT, source_timestamp TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_cases_tenant_created ON cases(tenant_id, created_at DESC);
        CREATE TABLE IF NOT EXISTS reviews (
          id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases(id), tenant_id TEXT NOT NULL,
          reviewer_id TEXT NOT NULL, disposition TEXT NOT NULL, note TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS audit_events (
          id INTEGER PRIMARY KEY AUTOINCREMENT, tenant_id TEXT NOT NULL, actor_id TEXT NOT NULL,
          action TEXT NOT NULL, object_type TEXT NOT NULL, object_id TEXT NOT NULL,
          details_json TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_audit_tenant_created ON audit_events(tenant_id, created_at DESC);
        CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_events
        BEGIN SELECT RAISE(ABORT, 'audit events are append-only'); END;
        CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_events
        BEGIN SELECT RAISE(ABORT, 'audit events are append-only'); END;
        """)
def add_audit(c, tenant_id, actor_id, action, object_type, object_id, details_json, created_at):
    c.execute("INSERT INTO audit_events(tenant_id,actor_id,action,object_type,object_id,details_json,created_at) VALUES(?,?,?,?,?,?,?)", (tenant_id, actor_id, action, object_type, object_id, details_json, created_at))
