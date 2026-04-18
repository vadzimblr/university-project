from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.entities.Scene import Scene
from app.models.schemas.request import SceneRequest
from app.repositories.story_repository import StoryRepository
from app.services.prompt_processing_service import PromptProcessingService
from app.utils.auth import get_current_user

router = APIRouter()


def _owner_sub(current_user: dict) -> str:
    return str(current_user.get("sub") or "anonymous")


@router.post("/process-scene")
async def process_scene(
    request: SceneRequest,
    prompt_processing_service: PromptProcessingService = Depends(PromptProcessingService),
    current_user: dict = Depends(get_current_user),
):
    owner_sub = _owner_sub(current_user)
    request_with_owner = request.model_copy(update={"owner_sub": owner_sub})
    return prompt_processing_service.process(request_with_owner)


@router.get("/story/{story_uuid}/scenes")
async def get_story_scenes(
    story_uuid: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    owner_sub = _owner_sub(current_user)
    story = StoryRepository(db).get_by_uuid_and_owner(story_uuid, owner_sub)
    if story is None:
        raise HTTPException(status_code=404, detail="Story not found")

    scenes = (
        db.query(Scene)
        .filter(Scene.story_uuid == story_uuid)
        .order_by(Scene.scene_number)
        .all()
    )

    return [
        {
            "scene_number": scene.scene_number,
            "scene_text": scene.scene_text,
            "processed_at": scene.processed_at,
            "has_result": scene.result is not None,
        }
        for scene in scenes
    ]
