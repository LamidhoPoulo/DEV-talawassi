from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Optional
from ..models import (
    VideoResponse, 
    ProgressUpdate, 
    QuizSubmission, 
    QuizResult, 
    VideoProgress
)
from ..auth import get_current_active_user
from ..database import database
from bson import ObjectId
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/videos", tags=["Videos"])

def video_doc_to_response(video_doc: dict, user_progress: dict = None) -> VideoResponse:
    """Convert video document to VideoResponse"""
    progress_percentage = 0
    if user_progress:
        progress_percentage = user_progress.get("progress_percentage", 0)
    
    return VideoResponse(
        id=str(video_doc["_id"]),
        title=video_doc["title"],
        description=video_doc["description"],
        thumbnail_url=video_doc["thumbnail_url"],
        video_url=video_doc["video_url"],
        duration=video_doc["duration"],
        channel_id=str(video_doc["channel_id"]),
        channel_name=video_doc.get("channel_name", ""),
        channel_avatar=video_doc.get("channel_avatar", ""),
        channel_verified=video_doc.get("channel_verified", False),
        category=video_doc["category"],
        level=video_doc["level"],
        tags=video_doc["tags"],
        views_count=video_doc["views_count"],
        rating=video_doc["rating"],
        has_quiz=video_doc["has_quiz"],
        resources=video_doc["resources"],
        created_at=video_doc["created_at"],
        progress=progress_percentage
    )

@router.get("", response_model=List[VideoResponse])
async def get_videos(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    level: Optional[str] = None,
    has_quiz: Optional[bool] = None,
    current_user: dict = Depends(get_current_active_user)
):
    """Get videos with optional filters and pagination"""
    try:
        # Build filters
        filters = {}
        if category:
            filters["category"] = category
        if level:
            filters["level"] = level
        if has_quiz is not None:
            filters["has_quiz"] = has_quiz

        # Get videos
        videos = await database.get_videos(skip=skip, limit=limit, filters=filters)
        
        # Get user progress for these videos
        user_id = str(current_user["_id"])
        video_ids = [str(v["_id"]) for v in videos]
        user_progress_list = await database.get_user_progress(user_id)
        
        # Create progress lookup
        progress_lookup = {}
        if user_progress_list:
            for progress in user_progress_list:
                video_id = str(progress["video_id"])
                progress_lookup[video_id] = progress

        # Convert to response format
        video_responses = []
        for video in videos:
            video_id = str(video["_id"])
            user_progress = progress_lookup.get(video_id)
            video_response = video_doc_to_response(video, user_progress)
            video_responses.append(video_response)

        return video_responses

    except Exception as e:
        logger.error(f"Error getting videos: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve videos"
        )

@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Get video by ID"""
    try:
        if not ObjectId.is_valid(video_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid video ID"
            )

        video = await database.get_video_by_id(video_id)
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )

        # Get user progress for this video
        user_id = str(current_user["_id"])
        user_progress = await database.get_user_progress(user_id, video_id)
        
        return video_doc_to_response(video, user_progress)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting video {video_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve video"
        )

@router.post("/{video_id}/view")
async def record_video_view(
    video_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Record a video view"""
    try:
        if not ObjectId.is_valid(video_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid video ID"
            )

        # Increment view count
        success = await database.increment_video_views(video_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )

        return {"message": "View recorded successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error recording view for video {video_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to record view"
        )

@router.post("/{video_id}/progress")
async def update_video_progress(
    video_id: str,
    progress_data: ProgressUpdate,
    current_user: dict = Depends(get_current_active_user)
):
    """Update user progress for a video"""
    try:
        if not ObjectId.is_valid(video_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid video ID"
            )

        # Validate progress percentage
        if not 0 <= progress_data.progress_percentage <= 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Progress percentage must be between 0 and 100"
            )

        user_id = str(current_user["_id"])
        
        # Prepare progress update
        update_data = {
            "progress_percentage": progress_data.progress_percentage,
            "completed": progress_data.progress_percentage >= 100
        }
        
        if progress_data.watch_time is not None:
            update_data["watch_time"] = progress_data.watch_time

        # Update progress
        success = await database.upsert_progress(user_id, video_id, update_data)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update progress"
            )

        # Update user's total progress if video completed
        if progress_data.progress_percentage >= 100:
            # Get current user progress
            current_progress = current_user.get("progress", {})
            completed_courses = current_progress.get("completed_courses", 0)
            points = current_progress.get("points_total", 0)
            
            # Update user progress
            await database.update_user(user_id, {
                "progress.completed_courses": completed_courses + 1,
                "progress.points_total": points + 100  # Award 100 points for completion
            })

        return {"message": "Progress updated successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating progress for video {video_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update progress"
        )

@router.get("/{video_id}/quiz")
async def get_video_quiz(
    video_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Get quiz for a video"""
    try:
        if not ObjectId.is_valid(video_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid video ID"
            )

        video = await database.get_video_by_id(video_id)
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )

        if not video.get("has_quiz", False):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Video does not have a quiz"
            )

        quiz_data = video.get("quiz_data", {"questions": []})
        
        # Return quiz without correct answers
        quiz_questions = []
        for i, question in enumerate(quiz_data.get("questions", [])):
            quiz_questions.append({
                "question_id": i,
                "question": question["question"],
                "options": question["options"]
            })

        return {
            "video_id": video_id,
            "questions": quiz_questions
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting quiz for video {video_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve quiz"
        )

@router.post("/{video_id}/quiz/submit", response_model=QuizResult)
async def submit_quiz(
    video_id: str,
    submission: QuizSubmission,
    current_user: dict = Depends(get_current_active_user)
):
    """Submit quiz answers and get results"""
    try:
        if not ObjectId.is_valid(video_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid video ID"
            )

        video = await database.get_video_by_id(video_id)
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )

        if not video.get("has_quiz", False):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Video does not have a quiz"
            )

        quiz_data = video.get("quiz_data", {"questions": []})
        questions = quiz_data.get("questions", [])
        
        if len(submission.answers) != len(questions):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Number of answers does not match number of questions"
            )

        # Calculate score
        correct_count = 0
        correct_answers = []
        
        for i, (answer, question) in enumerate(zip(submission.answers, questions)):
            correct_answer = question["correct_answer"]
            correct_answers.append(correct_answer)
            if answer == correct_answer:
                correct_count += 1

        total_questions = len(questions)
        score = int((correct_count / total_questions) * 100) if total_questions > 0 else 0
        passed = score >= 60  # 60% to pass

        # Update user progress with quiz score
        user_id = str(current_user["_id"])
        existing_progress = await database.get_user_progress(user_id, video_id)
        
        quiz_attempts = 1
        if existing_progress:
            quiz_attempts = existing_progress.get("quiz_attempts", 0) + 1

        progress_update = {
            "quiz_score": score,
            "quiz_attempts": quiz_attempts
        }
        
        await database.upsert_progress(user_id, video_id, progress_update)

        # Award points for passing quiz
        if passed and (not existing_progress or not existing_progress.get("quiz_score", 0) >= 60):
            current_progress = current_user.get("progress", {})
            points = current_progress.get("points_total", 0)
            await database.update_user(user_id, {
                "progress.points_total": points + 50  # Award 50 points for passing quiz
            })

        return QuizResult(
            score=score,
            total_questions=total_questions,
            correct_answers=correct_answers,
            passed=passed
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting quiz for video {video_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit quiz"
        )