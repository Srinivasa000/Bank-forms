import sqlite3
from pathlib import Path

from app.core.config import Settings, get_settings


SCHEMA = """
create table if not exists form_documents (
  id text primary key,
  user_id text not null,
  file_name text not null,
  file_path text not null,
  file_type text not null,
  document_type text not null default 'bank_form',
  status text not null default 'uploaded',
  language text not null default 'en',
  ocr_text text,
  fields text not null default '[]',
  answers text not null default '{}',
  validation text not null default '{}',
  insights text not null default '{}',
  export_path text,
  created_at text not null default current_timestamp,
  updated_at text not null default current_timestamp
);

create table if not exists assistant_messages (
  id integer primary key autoincrement,
  form_id text not null,
  user_id text not null,
  role text not null check (role in ('user', 'assistant')),
  content text not null,
  created_at text not null default current_timestamp
);
"""


def get_connection(settings: Settings | None = None) -> sqlite3.Connection:
    settings = settings or get_settings()
    db_path = settings.sqlite_path
    if not db_path.is_absolute():
        db_path = Path.cwd() / db_path
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("pragma journal_mode=wal")
    connection.execute("pragma foreign_keys=on")
    connection.executescript(SCHEMA)
    return connection

