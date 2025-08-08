from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Optional
from ..models import SearchResult
from ..auth import get_current_active_user
from ..database import database
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/search", tags=["Search"])

@router.get("", response_model=SearchResult)
async def search(
    q: str = Query(..., description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category"),
    level: Optional[str] = Query(None, description="Filter by level"),
    has_quiz: Optional[bool] = Query(None, description="Filter by quiz availability"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_active_user)
):
    """Search videos and channels"""
    try:
        # Build filters
        filters = {}
        if category:
            filters["category"] = category
        if level:
            filters["level"] = level
        if has_quiz is not None:
            filters["has_quiz"] = has_quiz

        # Search videos
        videos = await database.search_videos(q, filters, skip, limit)
        
        # Search channels (basic name search)
        channel_pipeline = [
            {
                "$match": {
                    "name": {"$regex": q, "$options": "i"}
                }
            },
            {"$limit": 10}  # Limit channels in search results
        ]
        
        if category:
            channel_pipeline[0]["$match"]["category"] = category

        cursor = database.database.channels.aggregate(channel_pipeline)
        channels = await cursor.to_list(length=10)

        # Get user progress for videos
        user_id = str(current_user["_id"])
        user_progress_list = await database.get_user_progress(user_id)
        
        # Create progress lookup
        progress_lookup = {}
        if user_progress_list:
            for progress in user_progress_list:
                video_id = str(progress["video_id"])
                progress_lookup[video_id] = progress

        # Convert videos to response format
        from .videos import video_doc_to_response
        video_responses = []
        for video in videos:
            video_id = str(video["_id"])
            user_progress = progress_lookup.get(video_id)
            video_response = video_doc_to_response(video, user_progress)
            video_responses.append(video_response)

        # Convert channels to response format
        from .channels import channel_doc_to_response
        channel_responses = [channel_doc_to_response(channel) for channel in channels]

        # Get total count for pagination
        total_count = len(videos) + len(channels)

        return SearchResult(
            videos=video_responses,
            channels=channel_responses,
            total_count=total_count
        )

    except Exception as e:
        logger.error(f"Error searching for '{q}': {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Search failed"
        )

@router.get("/recommendations")
async def get_recommendations(
    limit: int = Query(12, ge=1, le=50),
    current_user: dict = Depends(get_current_active_user)
):
    """Get personalized video recommendations"""
    try:
        user_id = str(current_user["_id"])
        
        # Get user preferences and history
        user_preferences = current_user.get("preferences", {})
        preferred_categories = user_preferences.get("categories", [])
        
        # Get user's watch history
        user_progress = await database.get_user_progress(user_id)
        watched_video_ids = [str(p["video_id"]) for p in user_progress] if user_progress else []

        # Build recommendation pipeline
        pipeline = []
        
        # If user has preferred categories, prioritize them
        if preferred_categories:
            pipeline.append({
                "$match": {
                    "category": {"$in": preferred_categories}
                }
            })
        
        # Exclude already watched videos
        if watched_video_ids:
            from bson import ObjectId
            pipeline.append({
                "$match": {
                    "_id": {"$nin": [ObjectId(vid) for vid in watched_video_ids if ObjectId.is_valid(vid)]}
                }
            })

        # Join with channels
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
            {"$project": {"channel": 0}},
            
            # Sort by rating and views for quality recommendations
            {"$sort": {"rating": -1, "views_count": -1}},
            {"$limit": limit}
        ])

        # If no results with preferred categories, get general recommendations
        cursor = database.database.videos.aggregate(pipeline)
        recommendations = await cursor.to_list(length=limit)
        
        if not recommendations and preferred_categories:
            # Fallback to general recommendations
            general_pipeline = [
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
                {"$project": {"channel": 0}},
                {"$sort": {"rating": -1, "views_count": -1}},
                {"$limit": limit}
            ]
            
            cursor = database.database.videos.aggregate(general_pipeline)
            recommendations = await cursor.to_list(length=limit)

        # Convert to response format
        from .videos import video_doc_to_response
        video_responses = []
        for video in recommendations:
            video_response = video_doc_to_response(video)
            video_responses.append(video_response)

        return {
            "videos": video_responses,
            "recommendation_type": "personalized" if preferred_categories else "popular"
        }

    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get recommendations"
        )