#!/usr/bin/env python3
"""
Standalone script to initialize the Talawassi database
"""

import asyncio
import os
import sys
from datetime import datetime, timedelta
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from dotenv import load_dotenv
from pathlib import Path
import logging

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

async def init_database():
    """Initialize the database with seed data"""
    # Connect to database
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    logging.info("Connected to MongoDB")
    
    try:
        # Create categories
        categories = [
            {
                "_id": ObjectId(),
                "name": "Mathématiques",
                "icon": "Calculator",
                "color": "bg-blue-500",
                "description": "Algèbre, géométrie, analyse et plus",
                "video_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Sciences",
                "icon": "Microscope",
                "color": "bg-green-500",
                "description": "Physique, chimie, biologie",
                "video_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Histoire",
                "icon": "BookOpen",
                "color": "bg-amber-500",
                "description": "Histoire mondiale et française",
                "video_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Informatique",
                "icon": "Code",
                "color": "bg-purple-500",
                "description": "Programmation, algorithmique, web",
                "video_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Langues",
                "icon": "Languages",
                "color": "bg-red-500",
                "description": "Français, anglais, espagnol...",
                "video_count": 0,
                "created_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Art & Culture",
                "icon": "Palette",
                "color": "bg-pink-500",
                "description": "Arts plastiques, musique, littérature",
                "video_count": 0,
                "created_at": datetime.utcnow()
            }
        ]
        
        await db.categories.delete_many({})
        result = await db.categories.insert_many(categories)
        logging.info(f"✅ Inserted {len(result.inserted_ids)} categories")
        
        # Create test users
        users = []
        
        # Student user
        student_user = {
            "_id": ObjectId(),
            "username": "student_test",
            "email": "student@talawassi.fr",
            "password_hash": get_password_hash("password123"),
            "role": "student",
            "profile": {
                "first_name": "Élève",
                "last_name": "Test",
                "avatar_url": "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=face",
                "level": "Intermédiaire",
                "bio": "Étudiant passionné de mathématiques et sciences"
            },
            "progress": {
                "points_total": 2450,
                "streak": 7,
                "completed_courses": 23,
                "badges": ["First Steps", "Math Master", "Week Warrior"]
            },
            "preferences": {
                "categories": ["Mathématiques", "Sciences"],
                "notifications": True
            },
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        users.append(student_user)

        # Teacher user
        teacher_user = {
            "_id": ObjectId(),
            "username": "prof_sarah",
            "email": "sarah@talawassi.fr",
            "password_hash": get_password_hash("teacher123"),
            "role": "teacher",
            "profile": {
                "first_name": "Sarah",
                "last_name": "Martin",
                "avatar_url": "https://images.unsplash.com/photo-1494790108755-2616c0763c65?w=150&h=150&fit=crop&crop=face",
                "level": "Expert",
                "bio": "Professeure de mathématiques avec 15 ans d'expérience"
            },
            "progress": {
                "points_total": 5000,
                "streak": 30,
                "completed_courses": 50,
                "badges": ["Teacher", "Math Expert", "Content Creator"]
            },
            "preferences": {
                "categories": ["Mathématiques"],
                "notifications": True
            },
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        users.append(teacher_user)
        
        await db.users.delete_many({})
        result = await db.users.insert_many(users)
        logging.info(f"✅ Inserted {len(result.inserted_ids)} users")
        
        # Create channels
        channels = [
            {
                "_id": ObjectId(),
                "name": "Prof. Sarah Math",
                "description": "Mathématiques pour tous niveaux",
                "avatar_url": "https://images.unsplash.com/photo-1494790108755-2616c0763c65?w=150&h=150&fit=crop&crop=face",
                "owner_id": teacher_user["_id"],
                "subscribers_count": 125000,
                "verified": True,
                "category": "Mathématiques",
                "social_links": {
                    "website": "https://prof-sarah-math.fr"
                },
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Physique Moderne",
                "description": "Comprendre la physique simplement",
                "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face",
                "owner_id": teacher_user["_id"],
                "subscribers_count": 89000,
                "verified": True,
                "category": "Sciences",
                "social_links": {},
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Histoire Interactive",
                "description": "L'histoire comme vous ne l'avez jamais vue",
                "avatar_url": "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=150&h=150&fit=crop&crop=face",
                "owner_id": teacher_user["_id"],
                "subscribers_count": 156000,
                "verified": True,
                "category": "Histoire",
                "social_links": {},
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "name": "Code Academy FR",
                "description": "Programmation pour débutants",
                "avatar_url": "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=face",
                "owner_id": teacher_user["_id"],
                "subscribers_count": 234000,
                "verified": True,
                "category": "Informatique",
                "social_links": {},
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
        ]
        
        await db.channels.delete_many({})
        result = await db.channels.insert_many(channels)
        logging.info(f"✅ Inserted {len(result.inserted_ids)} channels")
        
        # Create videos
        quiz_data = {
            "questions": [
                {
                    "question": "Quelle est la formule du théorème de Pythagore ?",
                    "options": ["a² + b² = c²", "a² - b² = c²", "a + b = c", "a × b = c²"],
                    "correct_answer": 0
                }
            ]
        }
        
        videos = [
            {
                "_id": ObjectId(),
                "title": "Les Équations du Second Degré - Cours Complet",
                "description": "Apprenez à résoudre les équations du second degré avec cette méthode simple et efficace.",
                "thumbnail_url": "https://images.unsplash.com/photo-1635070041078-e363dbe005cb?w=320&h=180&fit=crop",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "duration": "15:32",
                "channel_id": channels[0]["_id"],
                "category": "Mathématiques",
                "level": "Lycée",
                "tags": ["équations", "second degré", "mathématiques"],
                "views_count": 45200,
                "rating": 4.8,
                "has_quiz": True,
                "quiz_data": quiz_data,
                "resources": [],
                "created_at": datetime.utcnow() - timedelta(days=2),
                "updated_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "title": "Introduction à la Mécanique Quantique",
                "description": "Découvrez les bases fascinantes de la physique quantique.",
                "thumbnail_url": "https://images.unsplash.com/photo-1635070041409-e363dbe005cb?w=320&h=180&fit=crop",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "duration": "22:15",
                "channel_id": channels[1]["_id"],
                "category": "Sciences",
                "level": "Université",
                "tags": ["physique", "quantique", "sciences"],
                "views_count": 28700,
                "rating": 4.9,
                "has_quiz": True,
                "quiz_data": quiz_data,
                "resources": [],
                "created_at": datetime.utcnow() - timedelta(days=5),
                "updated_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "title": "La Révolution Française Expliquée",
                "description": "Plongez dans l'histoire de la Révolution française avec des reconstitutions interactives.",
                "thumbnail_url": "https://images.unsplash.com/photo-1581833971358-2c8b550f87b3?w=320&h=180&fit=crop",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "duration": "18:45",
                "channel_id": channels[2]["_id"],
                "category": "Histoire",
                "level": "Collège",
                "tags": ["révolution", "française", "histoire"],
                "views_count": 67100,
                "rating": 4.7,
                "has_quiz": True,
                "quiz_data": quiz_data,
                "resources": [],
                "created_at": datetime.utcnow() - timedelta(days=7),
                "updated_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "title": "Apprendre React en 30 Minutes",
                "description": "Maîtrisez les bases de React avec ce tutoriel complet pour débutants.",
                "thumbnail_url": "https://images.unsplash.com/photo-1633356122544-f134324a6cee?w=320&h=180&fit=crop",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "duration": "29:18",
                "channel_id": channels[3]["_id"],
                "category": "Informatique",
                "level": "Débutant",
                "tags": ["react", "javascript", "programmation"],
                "views_count": 123000,
                "rating": 4.9,
                "has_quiz": True,
                "quiz_data": quiz_data,
                "resources": [],
                "created_at": datetime.utcnow() - timedelta(days=3),
                "updated_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "title": "Géométrie : Théorème de Pythagore",
                "description": "Comprendre et appliquer le théorème de Pythagore avec des exemples concrets.",
                "thumbnail_url": "https://images.unsplash.com/photo-1596495578065-6e0763fa1178?w=320&h=180&fit=crop",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "duration": "12:30",
                "channel_id": channels[0]["_id"],
                "category": "Mathématiques",
                "level": "Collège",
                "tags": ["géométrie", "pythagore", "mathématiques"],
                "views_count": 89500,
                "rating": 4.6,
                "has_quiz": True,
                "quiz_data": quiz_data,
                "resources": [],
                "created_at": datetime.utcnow() - timedelta(days=4),
                "updated_at": datetime.utcnow()
            },
            {
                "_id": ObjectId(),
                "title": "L'Art de la Renaissance",
                "description": "Explorez les chefs-d'œuvre de la Renaissance et leur impact culturel.",
                "thumbnail_url": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=320&h=180&fit=crop",
                "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "duration": "25:45",
                "channel_id": channels[2]["_id"],
                "category": "Art & Culture",
                "level": "Lycée",
                "tags": ["renaissance", "art", "culture"],
                "views_count": 43800,
                "rating": 4.8,
                "has_quiz": True,
                "quiz_data": quiz_data,
                "resources": [],
                "created_at": datetime.utcnow() - timedelta(days=6),
                "updated_at": datetime.utcnow()
            }
        ]
        
        await db.videos.delete_many({})
        result = await db.videos.insert_many(videos)
        logging.info(f"✅ Inserted {len(result.inserted_ids)} videos")
        
        # Create text index for search
        try:
            await db.videos.create_index([
                ("title", "text"),
                ("description", "text"),
                ("tags", "text")
            ])
            logging.info("✅ Created search index")
        except Exception as e:
            logging.info(f"Search index may already exist: {e}")
        
        logging.info("🎉 Database initialization completed successfully!")
        
    finally:
        client.close()

def main():
    """Main function"""
    print("🌱 Initializing Talawassi database...")
    print("=" * 50)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    try:
        asyncio.run(init_database())
        print("\n✅ Database initialized successfully!")
        print("\nTest accounts:")
        print("📧 Student: student@talawassi.fr (password: password123)")
        print("🎓 Teacher: sarah@talawassi.fr (password: teacher123)")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()