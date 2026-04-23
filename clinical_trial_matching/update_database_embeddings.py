#!/usr/bin/env python3
"""
Database Update Script for Embeddings
Adds the embedding_vector column to the trial table
"""

import sqlite3
import os

def update_database():
    """Add embedding_vector column to trial table"""
    db_path = 'instance/database.db'
    
    if not os.path.exists(db_path):
        print(f"Database file {db_path} not found!")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if embedding_vector column already exists
        cursor.execute("PRAGMA table_info(trial)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'embedding_vector' not in columns:
            # Add embedding_vector column
            cursor.execute("ALTER TABLE trial ADD COLUMN embedding_vector TEXT")
            print("Successfully added 'embedding_vector' column to trial table")
        else:
            print("'embedding_vector' column already exists in trial table")
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error updating database: {e}")

if __name__ == "__main__":
    update_database()
