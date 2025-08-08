#!/usr/bin/env python3
"""
Script to seed the Talawassi database with initial data
Run with: python seed_script.py
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the backend directory to the path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from seed_data import seed_database
import logging

def main():
    """Main function to run database seeding"""
    print("🌱 Seeding Talawassi database...")
    print("=" * 50)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    try:
        # Run the seeding process
        asyncio.run(seed_database())
        print("\n🎉 Database seeding completed successfully!")
        print("✅ You can now use the Talawassi platform with real data")
        print("\nTest accounts created:")
        print("📧 Student: student@talawassi.fr (password: password123)")
        print("🎓 Teacher: sarah@talawassi.fr (password: teacher123)")
        
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()