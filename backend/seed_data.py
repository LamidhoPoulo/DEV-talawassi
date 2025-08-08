import asyncio
from datetime import datetime, timedelta
from bson import ObjectId
import os
import sys
from pathlib import Path

# Add backend path for imports
backend_dir = Path(__file__).parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

try:
    from database import database
    from auth import get_password_hash
except ImportError:
    from .database import database
    from .auth import get_password_hash

import logging

logger = logging.getLogger(__name__)

async def seed_categories():
    """Insert initial categories"""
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
        },
        {
            "_id": ObjectId(),
            "name": "Économie",
            "icon": "TrendingUp",
            "color": "bg-indigo-500",
            "description": "Économie, gestion, finance",
            "video_count": 0,
            "created_at": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "name": "Sport",
            "icon": "Trophy",
            "color": "bg-orange-500",
            "description": "Éducation physique et sportive",
            "video_count": 0,
            "created_at": datetime.utcnow()
        }
    ]
    
    try:
        # Clear existing categories
        await database.database.categories.delete_many({})
        
        # Insert new categories
        result = await database.database.categories.insert_many(categories)
        logger.info(f"Inserted {len(result.inserted_ids)} categories")
        return categories
    except Exception as e:
        logger.error(f"Error seeding categories: {e}")
        return []

async def seed_users():
    """Insert test users"""
    users = []
    
    # Create test student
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

    # Create test teacher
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

    try:
        # Clear existing users
        await database.database.users.delete_many({})
        
        # Insert new users
        result = await database.database.users.insert_many(users)
        logger.info(f"Inserted {len(result.inserted_ids)} users")
        return users
    except Exception as e:
        logger.error(f"Error seeding users: {e}")
        return []

async def seed_channels(users):
    """Insert test channels"""
    # Find teacher user
    teacher = next((u for u in users if u["role"] == "teacher"), None)
    if not teacher:
        logger.error("No teacher user found for seeding channels")
        return []

    channels = [
        {
            "_id": ObjectId(),
            "name": "Prof. Sarah Math",
            "description": "Mathématiques pour tous niveaux",
            "avatar_url": "https://images.unsplash.com/photo-1494790108755-2616c0763c65?w=150&h=150&fit=crop&crop=face",
            "owner_id": teacher["_id"],
            "subscribers_count": 125000,
            "verified": True,
            "category": "Mathématiques",
            "social_links": {
                "website": "https://prof-sarah-math.fr",
                "twitter": "@profsakarah",
                "linkedin": "sarah-martin-prof"
            },
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "name": "Physique Moderne",
            "description": "Comprendre la physique simplement",
            "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face",
            "owner_id": teacher["_id"],
            "subscribers_count": 89000,
            "verified": True,
            "category": "Sciences",
            "social_links": {
                "website": "https://physique-moderne.fr"
            },
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "name": "Histoire Interactive",
            "description": "L'histoire comme vous ne l'avez jamais vue",
            "avatar_url": "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=150&h=150&fit=crop&crop=face",
            "owner_id": teacher["_id"],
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
            "owner_id": teacher["_id"],
            "subscribers_count": 234000,
            "verified": True,
            "category": "Informatique",
            "social_links": {
                "website": "https://code-academy-fr.com",
                "twitter": "@codeacademyfr"
            },
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]

    try:
        # Clear existing channels
        await database.database.channels.delete_many({})
        
        # Insert new channels
        result = await database.database.channels.insert_many(channels)
        logger.info(f"Inserted {len(result.inserted_ids)} channels")
        return channels
    except Exception as e:
        logger.error(f"Error seeding channels: {e}")
        return []

async def seed_videos(channels):
    """Insert test videos"""
    if not channels:
        logger.error("No channels found for seeding videos")
        return []

    # Create quiz data
    quiz_data_math = {
        "questions": [
            {
                "question": "Quelle est la formule du théorème de Pythagore ?",
                "options": ["a² + b² = c²", "a² - b² = c²", "a + b = c", "a × b = c²"],
                "correct_answer": 0
            },
            {
                "question": "Dans un triangle rectangle, l'hypoténuse est...",
                "options": ["Le côté le plus court", "Le côté opposé à l'angle droit", "Un des côtés adjacents", "La hauteur"],
                "correct_answer": 1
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
            "channel_id": channels[0]["_id"],  # Prof. Sarah Math
            "category": "Mathématiques",
            "level": "Lycée",
            "tags": ["équations", "second degré", "mathématiques", "lycée"],
            "views_count": 45200,
            "rating": 4.8,
            "has_quiz": True,
            "quiz_data": quiz_data_math,
            "resources": [
                {
                    "title": "Fiche de révision PDF",
                    "type": "pdf",
                    "url": "/resources/equations-second-degre.pdf"
                },
                {
                    "title": "Exercices pratiques",
                    "type": "exercise",
                    "url": "/exercises/equations-practice"
                }
            ],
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
            "channel_id": channels[1]["_id"],  # Physique Moderne
            "category": "Sciences",
            "level": "Université",
            "tags": ["physique", "quantique", "sciences", "université"],
            "views_count": 28700,
            "rating": 4.9,
            "has_quiz": True,
            "quiz_data": {
                "questions": [
                    {
                        "question": "Qui est considéré comme le père de la mécanique quantique ?",
                        "options": ["Einstein", "Planck", "Bohr", "Heisenberg"],
                        "correct_answer": 1
                    }
                ]
            },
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
            "channel_id": channels[2]["_id"],  # Histoire Interactive
            "category": "Histoire",
            "level": "Collège",
            "tags": ["révolution", "française", "histoire", "collège"],
            "views_count": 67100,
            "rating": 4.7,
            "has_quiz": True,
            "quiz_data": {
                "questions": [
                    {
                        "question": "En quelle année a commencé la Révolution française ?",
                        "options": ["1789", "1799", "1792", "1804"],
                        "correct_answer": 0
                    }
                ]
            },
            "resources": [],
            "created_at": datetime.utcnow() - timedelta(days=7),
            "updated_at": datetime.utcnow()
        }
    ]

    try:
        # Clear existing videos
        await database.database.videos.delete_many({})
        
        # Insert new videos
        result = await database.database.videos.insert_many(videos)
        logger.info(f"Inserted {len(result.inserted_ids)} videos")
        return videos
    except Exception as e:
        logger.error(f"Error seeding videos: {e}")
        return []

async def seed_database():
    """Seed the entire database with test data"""
    try:
        logger.info("Starting database seeding...")
        
        # Connect to database
        await database.connect_to_mongo()
        
        # Seed in order due to dependencies
        categories = await seed_categories()
        users = await seed_users()
        channels = await seed_channels(users)
        videos = await seed_videos(channels)
        
        logger.info("Database seeding completed successfully!")
        logger.info(f"Created: {len(categories)} categories, {len(users)} users, {len(channels)} channels, {len(videos)} videos")
        
    except Exception as e:
        logger.error(f"Error during database seeding: {e}")
    finally:
        await database.close_mongo_connection()

if __name__ == "__main__":
    # For running seed script directly
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from datetime import timedelta
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Run seeding
    asyncio.run(seed_database())