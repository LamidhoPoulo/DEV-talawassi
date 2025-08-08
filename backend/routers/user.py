from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List
from ..models import VideoResponse, UserProgress
from ..auth import get_current_active_user
from ..database import database
from bson import ObjectId
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/user", tags=["User"])

@router.get("/progress")
async def get_user_progress(current_user: dict = Depends(get_current_active_user)):
    """Get user's overall progress and statistics"""
    try:
        user_id = str(current_user["_id"])
        
        # Get all user progress
        progress_list = await database.get_user_progress(user_id)
        
        # Calculate statistics
        total_videos = len(progress_list) if progress_list else 0
        completed_videos = len([p for p in progress_list if p.get("completed", False)]) if progress_list else 0
        total_watch_time = sum([p.get("watch_time", 0) for p in progress_list]) if progress_list else 0
        
        # Get user's current progress from user document
        user_progress = current_user.get("progress", {})
        
        return {
            "user_id": user_id,
            "level": current_user.get("profile", {}).get("level", "Débutant"),
            "points_total": user_progress.get("points_total", 0),
            "streak": user_progress.get("streak", 0),
            "completed_courses": user_progress.get("completed_courses", 0),
            "badges": user_progress.get("badges", []),
            "videos_started": total_videos,
            "videos_completed": completed_videos,
            "total_watch_time": total_watch_time,  # in seconds
            "recent_progress": progress_list[-10:] if progress_list else []  # Last 10 videos
        }

    except Exception as e:
        logger.error(f"Error getting user progress: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve user progress"
        )

@router.get("/favorites")
async def get_user_favorites(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_active_user)
):
    """Get user's favorite videos"""
    try:
        user_id = str(current_user["_id"])
        
        # Get favorite video IDs
        pipeline = [
            {"$match": {"user_id": ObjectId(user_id)}},
            {"$sort": {"created_at": -1}},
            {"$skip": skip},
            {"$limit": limit},
            {
                "$lookup": {
                    "from": "videos",
                    "localField": "video_id",
                    "foreignField": "_id",
                    "as": "video"
                }
            },
            {"$unwind": "$video"},
            {
                "$lookup": {
                    "from": "channels",
                    "localField": "video.channel_id",
                    "foreignField": "_id",
                    "as": "channel"
                }
            },
            {"$unwind": "$channel"},
            {
                "$addFields": {
                    "video.channel_name": "$channel.name",
                    "video.channel_avatar": "$channel.avatar_url",
                    "video.channel_verified": "$channel.verified"
                }
            },
            {
                "$replaceRoot": {"newRoot": "$video"}
            }
        ]

        cursor = database.database.favorites.aggregate(pipeline)
        favorite_videos = await cursor.to_list(length=limit)
        
        # Get user progress for these videos
        user_progress_list = await database.get_user_progress(user_id)
        progress_lookup = {}
        if user_progress_list:
            for progress in user_progress_list:
                video_id = str(progress["video_id"])
                progress_lookup[video_id] = progress

        # Convert to response format
        from .videos import video_doc_to_response
        video_responses = []
        for video in favorite_videos:
            video_id = str(video["_id"])
            user_progress = progress_lookup.get(video_id)
            video_response = video_doc_to_response(video, user_progress)
            video_responses.append(video_response)

        return video_responses

    except Exception as e:
        logger.error(f"Error getting user favorites: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve favorites"
        )

@router.post("/favorites/{video_id}")
async def add_to_favorites(
    video_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Add video to favorites"""
    try:
        if not ObjectId.is_valid(video_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid video ID"
            )

        user_id = str(current_user["_id"])
        
        # Check if video exists
        video = await database.get_video_by_id(video_id)
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )

        # Add to favorites
        favorite_doc = {
            "user_id": ObjectId(user_id),
            "video_id": ObjectId(video_id),
            "created_at": datetime.utcnow()
        }

        try:
            await database.database.favorites.insert_one(favorite_doc)
            return {"message": "Video added to favorites"}
        except Exception as e:
            if "duplicate key" in str(e).lower():
                return {"message": "Video already in favorites"}
            raise

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding video {video_id} to favorites: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add to favorites"
        )

@router.delete("/favorites/{video_id}")
async def remove_from_favorites(
    video_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Remove video from favorites"""
    try:
        if not ObjectId.is_valid(video_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid video ID"
            )

        user_id = str(current_user["_id"])
        
        result = await database.database.favorites.delete_one({
            "user_id": ObjectId(user_id),
            "video_id": ObjectId(video_id)
        })

        if result.deleted_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found in favorites"
            )

        return {"message": "Video removed from favorites"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing video {video_id} from favorites: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to remove from favorites"
        )