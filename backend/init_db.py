#!/usr/bin/env python3
"""
Database initialization script for Medical Diagnosis Application.

This script creates the database tables using SQLAlchemy models.
It can be run independently or imported as a module.

Usage:
    python init_db.py

Requirements:
    - MySQL 8.0+ server running
    - Database credentials configured in .env file
    - PyMySQL driver installed
"""

import sys
from pathlib import Path

# Add backend directory to path for imports
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError, ProgrammingError
from backend.core.config import settings
from backend.database import Base, engine
from backend.models import Patient, Visit


def create_database():
    """
    Create the database if it doesn't exist.
    
    This function connects to MySQL without specifying a database,
    then creates the diagnosis_db database if needed.
    """
    # Extract database name from DATABASE_URL
    # Format: mysql+pymysql://user:password@host:port/database?charset=utf8mb4
    db_url_parts = settings.DATABASE_URL.split('/')
    db_name = db_url_parts[-1].split('?')[0]  # Extract 'diagnosis_db'
    
    # Create connection URL without database name
    base_url = '/'.join(db_url_parts[:-1])
    
    try:
        # Connect to MySQL server without specifying database
        temp_engine = create_engine(base_url, echo=False)
        
        with temp_engine.connect() as conn:
            # Check if database exists
            result = conn.execute(
                text(f"SHOW DATABASES LIKE '{db_name}'")
            )
            exists = result.fetchone() is not None
            
            if not exists:
                print(f"Creating database '{db_name}'...")
                conn.execute(
                    text(f"CREATE DATABASE {db_name} "
                         f"CHARACTER SET utf8mb4 "
                         f"COLLATE utf8mb4_unicode_ci")
                )
                conn.commit()
                print(f"✓ Database '{db_name}' created successfully")
            else:
                print(f"✓ Database '{db_name}' already exists")
        
        temp_engine.dispose()
        
    except OperationalError as e:
        print(f"✗ Error connecting to MySQL server: {e}")
        print("\nPlease ensure:")
        print("  1. MySQL server is running")
        print("  2. Database credentials in .env are correct")
        print("  3. User has permission to create databases")
        sys.exit(1)


def create_tables():
    """
    Create all tables defined in SQLAlchemy models.
    
    This uses Base.metadata.create_all() which creates tables
    only if they don't already exist.
    """
    try:
        print("\nCreating tables...")
        Base.metadata.create_all(bind=engine)
        print("✓ Tables created successfully:")
        print("  - patients")
        print("  - visits")
        
    except OperationalError as e:
        print(f"✗ Error creating tables: {e}")
        sys.exit(1)


def verify_tables():
    """
    Verify that tables were created correctly.
    
    Checks that both patients and visits tables exist.
    """
    try:
        with engine.connect() as conn:
            # Check patients table
            result = conn.execute(text("SHOW TABLES LIKE 'patients'"))
            if not result.fetchone():
                print("✗ Warning: patients table not found")
                return False
            
            # Check visits table
            result = conn.execute(text("SHOW TABLES LIKE 'visits'"))
            if not result.fetchone():
                print("✗ Warning: visits table not found")
                return False
            
            print("\n✓ Database verification successful")
            return True
            
    except Exception as e:
        print(f"✗ Error verifying tables: {e}")
        return False


def main():
    """Main initialization function."""
    print("=" * 60)
    print("Medical Diagnosis Application - Database Initialization")
    print("=" * 60)
    print(f"\nDatabase URL: {settings.DATABASE_URL.split('@')[1]}")  # Hide credentials
    
    # Step 1: Create database
    create_database()
    
    # Step 2: Create tables
    create_tables()
    
    # Step 3: Verify tables
    if verify_tables():
        print("\n" + "=" * 60)
        print("Database initialization complete!")
        print("=" * 60)
        print("\nYou can now start the FastAPI server:")
        print("  cd backend")
        print("  uvicorn main:app --reload")
    else:
        print("\n✗ Database initialization completed with warnings")
        sys.exit(1)


if __name__ == "__main__":
    main()
