from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from ..models import CategoryResponse
from ..auth import get_current_active_user
from ..database import database
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/categories", tags=["Categories"])

def category_doc_to_response(category_doc: dict) -> CategoryResponse:
    """Convert category document to CategoryResponse"""
    return CategoryResponse(
        id=str(category_doc["_id"]),
        name=category_doc["name"],
        icon=category_doc["icon"],
        color=category_doc["color"],
        description=category_doc["description"],
        video_count=category_doc.get("video_count", 0)
    )

@router.get("", response_model=List[CategoryResponse])
async def get_categories(current_user: dict = Depends(get_current_active_user)):
    """Get all categories"""
    try:
        categories = await database.get_categories()
        
        # Count videos for each category
        for category in categories:
            # Get video count for this category
            filters = {"category": category["name"]}
            videos = await database.get_videos(skip=0, limit=1, filters=filters)
            
            # Update video count (in a real app, this would be done more efficiently)
            video_count_pipeline = [
                {"$match": {"category": category["name"]}},
                {"$count": "total"}
            ]
            
            cursor = database.database.videos.aggregate(video_count_pipeline)
            count_result = await cursor.to_list(length=1)
            video_count = count_result[0]["total"] if count_result else 0
            
            category["video_count"] = video_count

        return [category_doc_to_response(cat) for cat in categories]

    except Exception as e:
        logger.error(f"Error getting categories: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve categories"
        )

@router.get("/{category_name}/videos")
async def get_videos_by_category(
    category_name: str,
    skip: int = 0,
    limit: int = 20,
    current_user: dict = Depends(get_current_active_user)
):
    """Get videos for a specific category"""
    try:
        filters = {"category": category_name}
        videos = await database.get_videos(skip=skip, limit=limit, filters=filters)
        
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

    except Exception as e:
        logger.error(f"Error getting videos for category {category_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve videos for category"
        )