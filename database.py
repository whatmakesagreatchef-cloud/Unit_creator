"""
Database module for North Metro TAFE Unit Generator
Handles SQLite operations for tracking generated units and caching UOC data
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path

class Database:
    def __init__(self, db_path='data/unit_tracker.db'):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Create database connection"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Units generated table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS units_generated (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                unit_code TEXT NOT NULL,
                unit_title TEXT,
                date_generated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                generated_by TEXT,
                version TEXT DEFAULT '1.0',
                context TEXT,
                delivery_mode TEXT,
                student_cohort TEXT,
                delivery_hours INTEGER,
                file_path TEXT,
                status TEXT DEFAULT 'draft',
                last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                recipes_included TEXT,
                metadata TEXT
            )
        ''')
        
        # UOC cache table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS uoc_cache (
                unit_code TEXT PRIMARY KEY,
                unit_title TEXT,
                release INTEGER,
                cached_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                raw_data TEXT,
                elements TEXT,
                performance_criteria TEXT,
                knowledge_evidence TEXT,
                assessment_requirements TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # ============ UNITS GENERATED OPERATIONS ============
    
    def add_generated_unit(self, unit_data):
        """Add a newly generated unit to tracking"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO units_generated (
                unit_code, unit_title, generated_by, context, 
                delivery_mode, student_cohort, delivery_hours,
                file_path, recipes_included, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            unit_data['unit_code'],
            unit_data['unit_title'],
            unit_data['generated_by'],
            unit_data['context'],
            unit_data['delivery_mode'],
            unit_data['student_cohort'],
            unit_data['delivery_hours'],
            unit_data['file_path'],
            json.dumps(unit_data.get('recipes_included', [])),
            json.dumps(unit_data.get('metadata', {}))
        ))
        
        unit_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return unit_id
    
    def get_all_units(self, status=None, sort_by='date_generated', order='DESC'):
        """Get all generated units with optional filtering"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = 'SELECT * FROM units_generated'
        params = []
        
        if status:
            query += ' WHERE status = ?'
            params.append(status)
        
        query += f' ORDER BY {sort_by} {order}'
        
        cursor.execute(query, params)
        columns = [description[0] for description in cursor.description]
        results = []
        
        for row in cursor.fetchall():
            unit = dict(zip(columns, row))
            # Parse JSON fields
            unit['recipes_included'] = json.loads(unit['recipes_included']) if unit['recipes_included'] else []
            unit['metadata'] = json.loads(unit['metadata']) if unit['metadata'] else {}
            results.append(unit)
        
        conn.close()
        return results
    
    def get_unit_by_id(self, unit_id):
        """Get specific unit by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM units_generated WHERE id = ?', (unit_id,))
        columns = [description[0] for description in cursor.description]
        row = cursor.fetchone()
        
        if row:
            unit = dict(zip(columns, row))
            unit['recipes_included'] = json.loads(unit['recipes_included']) if unit['recipes_included'] else []
            unit['metadata'] = json.loads(unit['metadata']) if unit['metadata'] else {}
            conn.close()
            return unit
        
        conn.close()
        return None
    
    def update_unit_status(self, unit_id, status):
        """Update the status of a unit"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE units_generated 
            SET status = ?, last_modified = CURRENT_TIMESTAMP 
            WHERE id = ?
        ''', (status, unit_id))
        
        conn.commit()
        conn.close()
    
    def delete_unit(self, unit_id):
        """Delete a unit from tracking"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM units_generated WHERE id = ?', (unit_id,))
        
        conn.commit()
        conn.close()
    
    def get_stats(self):
        """Get dashboard statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total units
        cursor.execute('SELECT COUNT(*) FROM units_generated')
        total_units = cursor.fetchone()[0]
        
        # Pending review
        cursor.execute('SELECT COUNT(*) FROM units_generated WHERE status = "draft"')
        pending_review = cursor.fetchone()[0]
        
        # Last generated
        cursor.execute('''
            SELECT unit_code, date_generated 
            FROM units_generated 
            ORDER BY date_generated DESC 
            LIMIT 1
        ''')
        last_generated = cursor.fetchone()
        
        # Cache status
        cursor.execute('SELECT COUNT(*) FROM uoc_cache')
        cached_uocs = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_units': total_units,
            'pending_review': pending_review,
            'last_generated': {
                'unit_code': last_generated[0] if last_generated else None,
                'date': last_generated[1] if last_generated else None
            },
            'cached_uocs': cached_uocs
        }
    
    # ============ UOC CACHE OPERATIONS ============
    
    def cache_uoc(self, uoc_data):
        """Cache UOC data from training.gov"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO uoc_cache (
                unit_code, unit_title, release, raw_data,
                elements, performance_criteria, knowledge_evidence,
                assessment_requirements, cached_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (
            uoc_data['unit_code'],
            uoc_data['unit_title'],
            uoc_data.get('release', 1),
            json.dumps(uoc_data.get('raw_data', {})),
            json.dumps(uoc_data.get('elements', [])),
            json.dumps(uoc_data.get('performance_criteria', [])),
            json.dumps(uoc_data.get('knowledge_evidence', [])),
            json.dumps(uoc_data.get('assessment_requirements', []))
        ))
        
        conn.commit()
        conn.close()
    
    def get_cached_uoc(self, unit_code):
        """Get cached UOC data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM uoc_cache WHERE unit_code = ?', (unit_code,))
        columns = [description[0] for description in cursor.description]
        row = cursor.fetchone()
        
        if row:
            uoc = dict(zip(columns, row))
            # Parse JSON fields
            uoc['raw_data'] = json.loads(uoc['raw_data']) if uoc['raw_data'] else {}
            uoc['elements'] = json.loads(uoc['elements']) if uoc['elements'] else []
            uoc['performance_criteria'] = json.loads(uoc['performance_criteria']) if uoc['performance_criteria'] else []
            uoc['knowledge_evidence'] = json.loads(uoc['knowledge_evidence']) if uoc['knowledge_evidence'] else []
            uoc['assessment_requirements'] = json.loads(uoc['assessment_requirements']) if uoc['assessment_requirements'] else []
            conn.close()
            return uoc
        
        conn.close()
        return None
    
    def is_cache_fresh(self, unit_code, max_age_days=30):
        """Check if cached UOC is still fresh"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT cached_date FROM uoc_cache 
            WHERE unit_code = ? 
            AND date(cached_date) > date('now', '-' || ? || ' days')
        ''', (unit_code, max_age_days))
        
        result = cursor.fetchone()
        conn.close()
        
        return result is not None
    
    def clear_cache(self):
        """Clear all cached UOC data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM uoc_cache')
        
        conn.commit()
        conn.close()
    
    def get_cache_stats(self):
        """Get cache statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM uoc_cache')
        total_cached = cursor.fetchone()[0]
        
        cursor.execute('''
            SELECT cached_date FROM uoc_cache 
            ORDER BY cached_date DESC 
            LIMIT 1
        ''')
        last_update = cursor.fetchone()
        
        conn.close()
        
        return {
            'total_cached': total_cached,
            'last_update': last_update[0] if last_update else None
        }
