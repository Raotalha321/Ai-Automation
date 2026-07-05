"""
Database initialization script
Run this to create all database tables
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from database import init_db, engine
from sqlalchemy import text


def check_connection():
    """Check if database connection is working"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✓ Database connection successful!")
            return True
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        print("\nMake sure PostgreSQL is running and credentials are correct.")
        print("Check your DATABASE_URL in .env file or environment variables.")
        return False


def main():
    print("\n" + "="*60)
    print("AI Test Automation Platform - Database Setup")
    print("="*60 + "\n")

    # Check connection first
    if not check_connection():
        return

    # Initialize database
    print("\nInitializing database...")
    init_db()

    print("\n" + "="*60)
    print("✓ Database setup complete!")
    print("="*60 + "\n")

    print("Tables created:")
    print("  - projects")
    print("  - test_cases")
    print("  - test_steps")
    print("  - test_runs")
    print("  - test_executions")
    print("  - test_logs")
    print("  - project_files")
    print("  - ai_test_flows")
    print("\nYou can now start using the platform!\n")


if __name__ == "__main__":
    main()
