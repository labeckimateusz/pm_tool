import os
from datetime import datetime
import pandas as pd

try:
    import duckdb
    DUCKDB_AVAILABLE = True
except ImportError:
    DUCKDB_AVAILABLE = False

DB_FILE = "pm_tool.duckdb"

class DBHandler:
    def __init__(self, enabled=True):
        self.enabled = enabled and DUCKDB_AVAILABLE
        if self.enabled:
            self.init_db()

    def is_available(self):
        return DUCKDB_AVAILABLE

    def get_connection(self):
        if not self.enabled:
            return None
        return duckdb.connect(DB_FILE)

    def init_db(self):
        """Initialize the database schema"""
        if not self.enabled: return
        
        try:
            con = self.get_connection()
            con.execute("""
                CREATE TABLE IF NOT EXISTS transcriptions (
                    id INTEGER PRIMARY KEY,
                    filename VARCHAR,
                    content TEXT,
                    created_at TIMESTAMP,
                    source_type VARCHAR, -- 'audio', 'youtube', 'document'
                    tags VARCHAR
                );
                CREATE SEQUENCE IF NOT EXISTS seq_trans_id START 1;
            """)
            con.close()
        except Exception as e:
            print(f"DB Init Error: {e}")

    def save_transcription(self, filename, content, source_type, tags=""):
        """Save a new transcription"""
        if not self.enabled: return False
        
        con = self.get_connection()
        try:
            timestamp = datetime.now()
            con.execute("""
                INSERT INTO transcriptions (id, filename, content, created_at, source_type, tags)
                VALUES (nextval('seq_trans_id'), ?, ?, ?, ?, ?)
            """, (filename, content, timestamp, source_type, tags))
            return True
        except Exception as e:
            print(f"Error saving to DB: {e}")
            return False
        finally:
            if con: con.close()

    def get_all_transcriptions(self):
        """Get list of all transcriptions (metadata only)"""
        if not self.enabled: return pd.DataFrame()
        
        con = self.get_connection()
        try:
            df = con.execute("SELECT id, filename, created_at, source_type FROM transcriptions ORDER BY created_at DESC").df()
            return df
        except Exception:
            return pd.DataFrame()
        finally:
            if con: con.close()

    def get_transcription_content(self, trans_id):
        """Get full content of a specific transcription"""
        if not self.enabled: return None, None
        
        con = self.get_connection()
        try:
            result = con.execute("SELECT content, filename FROM transcriptions WHERE id = ?", (trans_id,)).fetchone()
            if result:
                return result[0], result[1] # content, filename
            return None, None
        except Exception:
            return None, None
        finally:
            if con: con.close()

    def delete_transcription(self, trans_id):
        """Delete a transcription by ID"""
        if not self.enabled: return False
        
        con = self.get_connection()
        try:
            con.execute("DELETE FROM transcriptions WHERE id = ?", (trans_id,))
            return True
        except Exception:
            return False
        finally:
            if con: con.close()