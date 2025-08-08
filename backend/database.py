from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import DuplicateKeyError
import os
from typing import List, Dict, Any, Optional
from bson import ObjectId
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.client: AsyncIOMotorClient = None
        self.database = None

    async def connect_to_mongo(self):
        """Create database connection"""
        self.client = AsyncIOMotorClient(os.environ['MONGO_URL'])
        self.database = self.client[os.environ['DB_NAME']]
        
        # Create indexes for better performance
        await self.create_indexes()
        logger.info("Connected to MongoDB")

    async def close_mongo_connection(self):
        """Close database connection"""
        if self.client:
            self.client.close()
            logger.info("Disconnected from MongoDB")

    async def create_indexes(self):
        """Create database indexes for better performance"""
        try:
            # Users collection
            await self.database.users.create_index("email", unique=True)
            await self.database.users.create_index("username", unique=True)

            # Videos collection
            await self.database.videos.create_index([
                ("title", "text"),
                ("description", "text"),
                ("tags", "text")
            ])
            await self.database.videos.create_index("category")
            await self.database.videos.create_index("level")
            await self.database.videos.create_index("channel_id")
            await self.database.videos.create_index("created_at")

            # Channels collection
            await self.database.channels.create_index("name")
            await self.database.channels.create_index("category")
            await self.database.channels.create_index("owner_id")

            # Progress collection
            await self.database.video_progress.create_index([
                ("user_id", 1),
                ("video_id", 1)
            ], unique=True)

            # Subscriptions collection
            await self.database.subscriptions.create_index([
                ("user_id", 1),
                ("channel_id", 1)
            ], unique=True)

            # Favorites collection
            await self.database.favorites.create_index([
                ("user_id", 1),
                ("video_id", 1)
            ], unique=True)

            logger.info("Database indexes created successfully")

        except Exception as e:
            logger.error(f"Error creating indexes: {e}")

    # User operations
    async def create_user(self, user_data: dict) -> Optional[dict]:
        """Create a new user"""
        try:
            result = await self.database.users.insert_one(user_data)
            user = await self.database.users.find_one({"_id": result.inserted_id})
            return user
        except DuplicateKeyError:
            return None
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return None

    async def get_user_by_email(self, email: str) -> Optional[dict]:
        """Get user by email"""
        return await self.database.users.find_one({"email": email})

    async def get_user_by_id(self, user_id: str) -> Optional[dict]:
        """Get user by ID"""
        return await self.database.users.find_one({"_id": ObjectId(user_id)})

    async def update_user(self, user_id: str, update_data: dict) -> bool:
        """Update user information"""
        try:
            result = await self.database.users.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {**update_data, "updated_at": datetime.utcnow()}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating user: {e}")
            return False

    # Video operations
    async def get_videos(self, skip: int = 0, limit: int = 20, filters: dict = None) -> List[dict]:
        """Get videos with pagination and filters"""
        try:
            pipeline = []
            
            # Add filters if provided
            if filters:
                match_stage = {}
                if filters.get("category"):
                    match_stage["category"] = filters["category"]
                if filters.get("level"):
                    match_stage["level"] = filters["level"]
                if filters.get("has_quiz") is not None:
                    match_stage["has_quiz"] = filters["has_quiz"]
                
                if match_stage:
                    pipeline.append({"$match": match_stage})

            # Join with channels collection to get channel info
            pipeline.extend([
                {
                    "$lookup": {
                        "from": "channels",
                        "localField": "channel_id",
                        "foreignField": "_id",
                        "as": "channel"
                    }
                },
                {"$unwind": "$channel"},
                {
                    "$addFields": {
                        "channel_name": "$channel.name",
                        "channel_avatar": "$channel.avatar_url",
                        "channel_verified": "$channel.verified"
                    }
                },
                {"$project": {"channel": 0}},  # Remove the channel object
                {"$sort": {"created_at": -1}},
                {"$skip": skip},
                {"$limit": limit}
            ])

            cursor = self.database.videos.aggregate(pipeline)
            videos = await cursor.to_list(length=limit)
            return videos
        except Exception as e:
            logger.error(f"Error getting videos: {e}")
            return []

    async def get_video_by_id(self, video_id: str) -> Optional[dict]:
        """Get video by ID with channel information"""
        try:
            pipeline = [
                {"$match": {"_id": ObjectId(video_id)}},
                {
                    "$lookup": {
                        "from": "channels",
                        "localField": "channel_id",
                        "foreignField": "_id",
                        "as": "channel"
                    }
                },
                {"$unwind": "$channel"},
                {
                    "$addFields": {
                        "channel_name": "$channel.name",
                        "channel_avatar": "$channel.avatar_url",
                        "channel_verified": "$channel.verified"
                    }
                },
                {"$project": {"channel": 0}}
            ]
            
            cursor = self.database.videos.aggregate(pipeline)
            videos = await cursor.to_list(length=1)
            return videos[0] if videos else None
        except Exception as e:
            logger.error(f"Error getting video: {e}")
            return None

    async def create_video(self, video_data: dict) -> Optional[dict]:
        """Create a new video"""
        try:
            result = await self.database.videos.insert_one(video_data)
            return await self.get_video_by_id(str(result.inserted_id))
        except Exception as e:
            logger.error(f"Error creating video: {e}")
            return None

    async def increment_video_views(self, video_id: str) -> bool:
        """Increment video views count"""
        try:
            result = await self.database.videos.update_one(
                {"_id": ObjectId(video_id)},
                {"$inc": {"views_count": 1}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error incrementing views: {e}")
            return False

    # Channel operations
    async def get_channels(self, skip: int = 0, limit: int = 20) -> List[dict]:
        """Get channels with pagination"""
        try:
            cursor = self.database.channels.find().sort("subscribers_count", -1).skip(skip).limit(limit)
            return await cursor.to_list(length=limit)
        except Exception as e:
            logger.error(f"Error getting channels: {e}")
            return []

    async def get_channel_by_id(self, channel_id: str) -> Optional[dict]:
        """Get channel by ID"""
        try:
            return await self.database.channels.find_one({"_id": ObjectId(channel_id)})
        except Exception as e:
            logger.error(f"Error getting channel: {e}")
            return None

    async def create_channel(self, channel_data: dict) -> Optional[dict]:
        """Create a new channel"""
        try:
            result = await self.database.channels.insert_one(channel_data)
            return await self.database.channels.find_one({"_id": result.inserted_id})
        except Exception as e:
            logger.error(f"Error creating channel: {e}")
            return None

    # Progress operations
    async def get_user_progress(self, user_id: str, video_id: str = None) -> Optional[dict]:
        """Get user progress for a video or all videos"""
        try:
            query = {"user_id": ObjectId(user_id)}
            if video_id:
                query["video_id"] = ObjectId(video_id)
                return await self.database.video_progress.find_one(query)
            else:
                cursor = self.database.video_progress.find(query)
                return await cursor.to_list(length=None)
        except Exception as e:
            logger.error(f"Error getting progress: {e}")
            return None

    async def upsert_progress(self, user_id: str, video_id: str, progress_data: dict) -> bool:
        """Update or insert user progress"""
        try:
            result = await self.database.video_progress.update_one(
                {
                    "user_id": ObjectId(user_id),
                    "video_id": ObjectId(video_id)
                },
                {
                    "$set": {
                        **progress_data,
                        "last_watched_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    }
                },
                upsert=True
            )
            return result.acknowledged
        except Exception as e:
            logger.error(f"Error updating progress: {e}")
            return False

    # Categories operations
    async def get_categories(self) -> List[dict]:
        """Get all categories"""
        try:
            cursor = self.database.categories.find().sort("name", 1)
            return await cursor.to_list(length=None)
        except Exception as e:
            logger.error(f"Error getting categories: {e}")
            return []

    async def create_category(self, category_data: dict) -> Optional[dict]:
        """Create a new category"""
        try:
            result = await self.database.categories.insert_one(category_data)
            return await self.database.categories.find_one({"_id": result.inserted_id})
        except Exception as e:
            logger.error(f"Error creating category: {e}")
            return None

    # Search operations
    async def search_videos(self, query: str, filters: dict = None, skip: int = 0, limit: int = 20) -> List[dict]:
        """Search videos by text query"""
        try:
            search_pipeline = [
                {
                    "$match": {
                        "$text": {"$search": query}
                    }
                }
            ]

            # Add filters if provided
            if filters:
                filter_match = {}
                if filters.get("category"):
                    filter_match["category"] = filters["category"]
                if filters.get("level"):
                    filter_match["level"] = filters["level"]
                if filters.get("has_quiz") is not None:
                    filter_match["has_quiz"] = filters["has_quiz"]
                
                if filter_match:
                    search_pipeline.append({"$match": filter_match})

            # Join with channels and add pagination
            search_pipeline.extend([
                {
                    "$lookup": {
                        "from": "channels",
                        "localField": "channel_id",
                        "foreignField": "_id",
                        "as": "channel"
                    }
                },
                {"$unwind": "$channel"},
                {
                    "$addFields": {
                        "channel_name": "$channel.name",
                        "channel_avatar": "$channel.avatar_url",
                        "channel_verified": "$channel.verified",
                        "score": {"$meta": "textScore"}
                    }
                },
                {"$project": {"channel": 0}},
                {"$sort": {"score": {"$meta": "textScore"}}},
                {"$skip": skip},
                {"$limit": limit}
            ])

            cursor = self.database.videos.aggregate(search_pipeline)
            return await cursor.to_list(length=limit)
        except Exception as e:
            logger.error(f"Error searching videos: {e}")
            return []

# Global database instance
database = Database()