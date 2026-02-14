"""
Database Manager for House Price Prediction System
Handles SQLite database operations for predictions, saved properties, and comparisons
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
import os

DATABASE_NAME = 'house_predictions.db'

class DatabaseManager:
    """Manages all database operations"""
    
    def __init__(self, db_name=DATABASE_NAME):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Predictions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                predicted_price REAL NOT NULL,
                confidence_lower REAL,
                confidence_upper REAL,
                features TEXT NOT NULL,
                property_name TEXT
            )
        ''')
        
        # Saved properties table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS saved_properties (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                features TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Comparisons table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comparisons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                property_ids TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Price history table (NEW)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                property_id INTEGER,
                price REAL NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (property_id) REFERENCES saved_properties(id)
            )
        ''')
        
        # Alerts table (NEW)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                property_id INTEGER,
                target_price REAL NOT NULL,
                condition TEXT NOT NULL,
                active BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (property_id) REFERENCES saved_properties(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # ===== PREDICTIONS =====
    
    def save_prediction(self, predicted_price: float, features: dict, 
                       confidence_lower: float = None, confidence_upper: float = None,
                       property_name: str = None) -> int:
        """Save a prediction to database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO predictions (predicted_price, confidence_lower, confidence_upper, features, property_name)
            VALUES (?, ?, ?, ?, ?)
        ''', (predicted_price, confidence_lower, confidence_upper, json.dumps(features), property_name))
        
        prediction_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return prediction_id
    
    def get_prediction_history(self, limit: int = 50) -> List[Dict]:
        """Get prediction history"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, timestamp, predicted_price, confidence_lower, confidence_upper, features, property_name
            FROM predictions
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'id': row[0],
                'timestamp': row[1],
                'predicted_price': row[2],
                'confidence_lower': row[3],
                'confidence_upper': row[4],
                'features': json.loads(row[5]),
                'property_name': row[6]
            })
        
        return history
    
    def get_prediction_by_id(self, prediction_id: int) -> Optional[Dict]:
        """Get a specific prediction"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, timestamp, predicted_price, confidence_lower, confidence_upper, features, property_name
            FROM predictions
            WHERE id = ?
        ''', (prediction_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'timestamp': row[1],
                'predicted_price': row[2],
                'confidence_lower': row[3],
                'confidence_upper': row[4],
                'features': json.loads(row[5]),
                'property_name': row[6]
            }
        return None
    
    def delete_prediction(self, prediction_id: int) -> bool:
        """Delete a prediction"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM predictions WHERE id = ?', (prediction_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted
    
    def get_statistics(self) -> Dict:
        """Get prediction statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total,
                AVG(predicted_price) as avg_price,
                MIN(predicted_price) as min_price,
                MAX(predicted_price) as max_price
            FROM predictions
        ''')
        
        row = cursor.fetchone()
        conn.close()
        
        return {
            'total_predictions': row[0],
            'average_price': row[1],
            'min_price': row[2],
            'max_price': row[3]
        }
    
    # ===== SAVED PROPERTIES =====
    
    def save_property(self, name: str, features: dict) -> int:
        """Save a property configuration"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO saved_properties (name, features)
            VALUES (?, ?)
        ''', (name, json.dumps(features)))
        
        property_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return property_id
    
    def get_saved_properties(self) -> List[Dict]:
        """Get all saved properties"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, features, created_at, updated_at
            FROM saved_properties
            ORDER BY updated_at DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        properties = []
        for row in rows:
            properties.append({
                'id': row[0],
                'name': row[1],
                'features': json.loads(row[2]),
                'created_at': row[3],
                'updated_at': row[4]
            })
        
        return properties
    
    def get_saved_property(self, property_id: int) -> Optional[Dict]:
        """Get a specific saved property"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, features, created_at, updated_at
            FROM saved_properties
            WHERE id = ?
        ''', (property_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'name': row[1],
                'features': json.loads(row[2]),
                'created_at': row[3],
                'updated_at': row[4]
            }
        return None
    
    def update_saved_property(self, property_id: int, name: str = None, features: dict = None) -> bool:
        """Update a saved property"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if name and features:
            cursor.execute('''
                UPDATE saved_properties
                SET name = ?, features = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (name, json.dumps(features), property_id))
        elif name:
            cursor.execute('''
                UPDATE saved_properties
                SET name = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (name, property_id))
        elif features:
            cursor.execute('''
                UPDATE saved_properties
                SET features = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (json.dumps(features), property_id))
        
        updated = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return updated
    
    def delete_saved_property(self, property_id: int) -> bool:
        """Delete a saved property"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM saved_properties WHERE id = ?', (property_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted
    
    # ===== COMPARISONS =====
    
    def save_comparison(self, property_ids: List[int], name: str = None) -> int:
        """Save a comparison session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO comparisons (name, property_ids)
            VALUES (?, ?)
        ''', (name, json.dumps(property_ids)))
        
        comparison_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return comparison_id
    
    def get_comparisons(self) -> List[Dict]:
        """Get all comparisons"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, property_ids, created_at
            FROM comparisons
            ORDER BY created_at DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        comparisons = []
        for row in rows:
            comparisons.append({
                'id': row[0],
                'name': row[1],
                'property_ids': json.loads(row[2]),
                'created_at': row[3]
            })
        
        return comparisons
    
    
    def clear_all_data(self):
        """Clear all data from database (for testing)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM predictions')
        cursor.execute('DELETE FROM saved_properties')
        cursor.execute('DELETE FROM comparisons')
        cursor.execute('DELETE FROM price_history')
        cursor.execute('DELETE FROM alerts')
        
        conn.commit()
        conn.close()
    
    # ===== PRICE HISTORY =====
    
    def add_price_history(self, property_id: int, price: float) -> int:
        """Add a price history entry"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO price_history (property_id, price)
            VALUES (?, ?)
        ''', (property_id, price))
        
        history_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return history_id
    
    def get_price_history(self, property_id: int) -> List[Dict]:
        """Get price history for a property"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, price, timestamp
            FROM price_history
            WHERE property_id = ?
            ORDER BY timestamp ASC
        ''', (property_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'id': row[0],
                'price': row[1],
                'timestamp': row[2]
            })
        
        return history
    
    # ===== ALERTS =====
    
    def create_alert(self, property_id: int, target_price: float, condition: str) -> int:
        """Create a price alert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts (property_id, target_price, condition)
            VALUES (?, ?, ?)
        ''', (property_id, target_price, condition))
        
        alert_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return alert_id
    
    def get_alerts(self, active_only: bool = True) -> List[Dict]:
        """Get all alerts"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if active_only:
            cursor.execute('''
                SELECT id, property_id, target_price, condition, active, created_at
                FROM alerts
                WHERE active = 1
                ORDER BY created_at DESC
            ''')
        else:
            cursor.execute('''
                SELECT id, property_id, target_price, condition, active, created_at
                FROM alerts
                ORDER BY created_at DESC
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        alerts = []
        for row in rows:
            alerts.append({
                'id': row[0],
                'property_id': row[1],
                'target_price': row[2],
                'condition': row[3],
                'active': bool(row[4]),
                'created_at': row[5]
            })
        
        return alerts
    
    def delete_alert(self, alert_id: int) -> bool:
        """Delete an alert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM alerts WHERE id = ?', (alert_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted
    
    def deactivate_alert(self, alert_id: int) -> bool:
        """Deactivate an alert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE alerts
            SET active = 0
            WHERE id = ?
        ''', (alert_id,))
        
        updated = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return updated

# Singleton instance
db = DatabaseManager()

if __name__ == "__main__":
    # Test database operations
    print("Testing Database Manager...")
    
    # Test saving a prediction
    test_features = {
        'area': 2000,
        'bedrooms': 3,
        'bathrooms': 2,
        'property_type': 0
    }
    
    pred_id = db.save_prediction(500000, test_features, 450000, 550000, "Test Property")
    print(f"Saved prediction with ID: {pred_id}")
    
    # Test getting history
    history = db.get_prediction_history(10)
    print(f"Found {len(history)} predictions in history")
    
    # Test saving a property
    prop_id = db.save_property("My Dream House", test_features)
    print(f"Saved property with ID: {prop_id}")
    
    # Test getting saved properties
    properties = db.get_saved_properties()
    print(f"Found {len(properties)} saved properties")
    
    print("\nDatabase tests completed successfully!")
