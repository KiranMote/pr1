import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

class AttendanceDatabase:
    def __init__(self, db_path: str):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_database()

    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Cameras table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cameras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                rtsp_url TEXT NOT NULL,
                username TEXT,
                password TEXT,
                port INTEGER,
                fps INTEGER DEFAULT 30,
                is_active BOOLEAN DEFAULT 1,
                auto_attendance BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                camera_id INTEGER NOT NULL,
                person_name TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                confidence_score REAL,
                face_encoding BLOB,
                FOREIGN KEY(camera_id) REFERENCES cameras(id)
            )
        ''')

        # Camera status table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS camera_status (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                camera_id INTEGER NOT NULL UNIQUE,
                status TEXT DEFAULT 'offline',
                last_frame_time TIMESTAMP,
                frame_count INTEGER DEFAULT 0,
                error_message TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(camera_id) REFERENCES cameras(id)
            )
        ''')

        # Known faces table (for face recognition)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS known_faces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_name TEXT NOT NULL UNIQUE,
                face_encoding BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        conn.commit()
        conn.close()

    def add_camera(self, name: str, rtsp_url: str, username: str = "", 
                   password: str = "", port: int = 1945, fps: int = 30) -> int:
        """Add a new camera"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO cameras (name, rtsp_url, username, password, port, fps)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, rtsp_url, username, password, port, fps))
            conn.commit()
            camera_id = cursor.lastrowid
            
            # Initialize camera status
            cursor.execute('''
                INSERT INTO camera_status (camera_id, status)
                VALUES (?, 'offline')
            ''', (camera_id,))
            conn.commit()
            return camera_id
        except sqlite3.IntegrityError:
            raise ValueError(f"Camera with name '{name}' already exists")
        finally:
            conn.close()

    def get_camera(self, camera_id: int) -> Optional[Dict]:
        """Get camera details"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM cameras WHERE id = ?', (camera_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_all_cameras(self) -> List[Dict]:
        """Get all cameras"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM cameras ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def delete_camera(self, camera_id: int) -> bool:
        """Delete a camera"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM cameras WHERE id = ?', (camera_id,))
        cursor.execute('DELETE FROM camera_status WHERE camera_id = ?', (camera_id,))
        cursor.execute('DELETE FROM attendance WHERE camera_id = ?', (camera_id,))
        conn.commit()
        conn.close()
        return True

    def update_camera(self, camera_id: int, **kwargs) -> bool:
        """Update camera settings"""
        allowed_fields = ['name', 'rtsp_url', 'username', 'password', 'port', 'fps', 'is_active', 'auto_attendance']
        conn = self.get_connection()
        cursor = conn.cursor()
        
        set_clause = ", ".join([f"{k} = ?" for k in kwargs.keys() if k in allowed_fields])
        values = [v for k, v in kwargs.items() if k in allowed_fields]
        values.append(camera_id)
        
        cursor.execute(f'UPDATE cameras SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?', values)
        conn.commit()
        conn.close()
        return True

    def mark_attendance(self, camera_id: int, person_name: str, 
                       confidence_score: float, face_encoding: bytes = None) -> int:
        """Mark attendance"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO attendance (camera_id, person_name, confidence_score, face_encoding)
            VALUES (?, ?, ?, ?)
        ''', (camera_id, person_name, confidence_score, face_encoding))
        conn.commit()
        attendance_id = cursor.lastrowid
        conn.close()
        return attendance_id

    def get_attendance_records(self, camera_id: int = None, person_name: str = None,
                             start_date: str = None, end_date: str = None) -> List[Dict]:
        """Get attendance records with filters"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT a.*, c.name as camera_name FROM attendance a JOIN cameras c ON a.camera_id = c.id WHERE 1=1"
        params = []
        
        if camera_id:
            query += " AND a.camera_id = ?"
            params.append(camera_id)
        if person_name:
            query += " AND a.person_name = ?"
            params.append(person_name)
        if start_date:
            query += " AND a.timestamp >= ?"
            params.append(start_date)
        if end_date:
            query += " AND a.timestamp <= ?"
            params.append(end_date)
        
        query += " ORDER BY a.timestamp DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def update_camera_status(self, camera_id: int, status: str, error_message: str = None):
        """Update camera online/offline status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO camera_status (camera_id, status, error_message, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (camera_id, status, error_message))
        conn.commit()
        conn.close()

    def get_camera_status(self, camera_id: int) -> Optional[Dict]:
        """Get camera status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM camera_status WHERE camera_id = ?', (camera_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_all_camera_statuses(self) -> List[Dict]:
        """Get all camera statuses"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM camera_status')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def add_known_face(self, person_name: str, face_encoding: bytes) -> int:
        """Store a known face encoding"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO known_faces (person_name, face_encoding)
                VALUES (?, ?)
            ''', (person_name, face_encoding))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def get_known_faces(self) -> List[Dict]:
        """Get all known faces"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM known_faces')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def clear_all_known_faces(self) -> bool:
        """Delete all known faces from database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM known_faces')
        conn.commit()
        conn.close()
        return True
