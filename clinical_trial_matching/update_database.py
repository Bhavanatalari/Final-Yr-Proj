#!/usr/bin/env python3
"""
Database Update Script
Adds the condition column to the trial table
"""

import sqlite3
import os

def update_database():
    """Add condition column to trial table"""
    db_path = 'database.db'
    
    if not os.path.exists(db_path):
        print(f"Database file {db_path} not found!")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if condition column already exists
        cursor.execute("PRAGMA table_info(trial)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'condition' not in columns:
            # Add condition column
            cursor.execute("ALTER TABLE trial ADD COLUMN condition VARCHAR(200)")
            print("Successfully added 'condition' column to trial table")
        else:
            print("'condition' column already exists in trial table")
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error updating database: {e}")

if __name__ == "__main__":
    update_database()
