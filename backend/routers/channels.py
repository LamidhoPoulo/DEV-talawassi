from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Optional
from ..models import ChannelResponse
from ..auth import get_current_active_user
from ..database import database
from bson import ObjectId
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/channels", tags=["Channels"])

def channel_doc_to_response(channel_doc: dict) -> ChannelResponse:
    """Convert channel document to ChannelResponse"""
    return ChannelResponse(
        id=str(channel_doc["_id"]),
        name=channel_doc["name"],
        description=channel_doc["description"],
        avatar_url=channel_doc["avatar_url"],
        subscribers_count=channel_doc["subscribers_count"],
        verified=channel_doc["verified"],
        category=channel_doc["category"],
        social_links=channel_doc.get("social_links", {}),
        created_at=channel_doc["created_at"]
    )

@router.get("", response_model=List[ChannelResponse])
async def get_channels(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    current_user: dict = Depends(get_current_active_user)
):
    """Get channels with optional category filter"""
    try:
        # Apply category filter if provided
        if category:
            cursor = database.database.channels.find(
                {"category": category}
            ).sort("subscribers_count", -1).skip(skip).limit(limit)
        else:
            cursor = database.database.channels.find().sort(
                "subscribers_count", -1
            ).skip(skip).limit(limit)

        channels = await cursor.to_list(length=limit)
        return [channel_doc_to_response(channel) for channel in channels]

    except Exception as e:
        logger.error(f"Error getting channels: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve channels"
        )

@router.get("/{channel_id}", response_model=ChannelResponse)
async def get_channel(
    channel_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Get channel by ID"""
    try:
        if not ObjectId.is_valid(channel_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid channel ID"
            )

        channel = await database.get_channel_by_id(channel_id)
        if not channel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Channel not found"
            )

        return channel_doc_to_response(channel)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting channel {channel_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve channel"
        )

@router.get("/{channel_id}/videos")
async def get_channel_videos(
    channel_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_active_user)
):
    """Get videos for a specific channel"""
    try:
        if not ObjectId.is_valid(channel_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid channel ID"
            )

        # Check if channel exists
        channel = await database.get_channel_by_id(channel_id)
        if not channel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Channel not found"
            )

        # Get videos for this channel
        pipeline = [
            {"$match": {"channel_id": ObjectId(channel_id)}},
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
            {"$sort": {"created_at": -1}},
            {"$skip": skip},
            {"$limit": limit}
        ]

        cursor = database.database.videos.aggregate(pipeline)
        videos = await cursor.to_list(length=limit)

        # Get user progress for these videos
        user_id = str(current_user["_id"])
        user_progress_list = await database.get_user_progress(user_id)
        
        # Create progress lookup
        progress_lookup = {}
        if user_progress_list:
            for progress in user_progress_list:
                video_id = str(progress["video_id"])
                progress_lookup[video_id] = progress

        # Convert to response format
        from .videos import video_doc_to_response
        video_responses = []
        for video in videos:
            video_id = str(video["_id"])
            user_progress = progress_lookup.get(video_id)
            video_response = video_doc_to_response(video, user_progress)
            video_responses.append(video_response)

        return video_responses

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting videos for channel {channel_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve channel videos"
        )

@router.post("/{channel_id}/subscribe")
async def subscribe_to_channel(
    channel_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Subscribe to a channel"""
    try:
        if not ObjectId.is_valid(channel_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid channel ID"
            )

        user_id = str(current_user["_id"])
        
        # Check if channel exists
        channel = await database.get_channel_by_id(channel_id)
        if not channel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Channel not found"
            )

        # Create subscription
        subscription_doc = {
            "user_id": ObjectId(user_id),
            "channel_id": ObjectId(channel_id),
            "subscribed_at": datetime.utcnow()
        }

        try:
            await database.database.subscriptions.insert_one(subscription_doc)
            
            # Increment channel subscriber count
            await database.database.channels.update_one(
                {"_id": ObjectId(channel_id)},
                {"$inc": {"subscribers_count": 1}}
            )
            
            return {"message": "Successfully subscribed to channel"}
        except Exception as e:
            if "duplicate key" in str(e).lower():
                return {"message": "Already subscribed to this channel"}
            raise

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error subscribing to channel {channel_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to subscribe to channel"
        )

@router.delete("/{channel_id}/subscribe")
async def unsubscribe_from_channel(
    channel_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Unsubscribe from a channel"""
    try:
        if not ObjectId.is_valid(channel_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid channel ID"
            )

        user_id = str(current_user["_id"])
        
        # Remove subscription
        result = await database.database.subscriptions.delete_one({
            "user_id": ObjectId(user_id),
            "channel_id": ObjectId(channel_id)
        })

        if result.deleted_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subscription not found"
            )

        # Decrement channel subscriber count
        await database.database.channels.update_one(
            {"_id": ObjectId(channel_id)},
            {"$inc": {"subscribers_count": -1}}
        )

        return {"message": "Successfully unsubscribed from channel"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error unsubscribing from channel {channel_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to unsubscribe from channel"
        )