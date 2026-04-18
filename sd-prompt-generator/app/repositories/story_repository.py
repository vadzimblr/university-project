from sqlalchemy.orm import Session

from app.models.entities.Story import Story


class StoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, uuid: str, owner_sub: str) -> Story:
        story = Story(uuid=uuid, owner_sub=owner_sub)
        self.db.add(story)
        self.db.commit()
        self.db.refresh(story)
        return story

    def get_by_uuid(self, uuid: str) -> type[Story] | None:
        return self.db.query(Story).filter(Story.uuid == uuid).first()

    def get_by_uuid_and_owner(self, uuid: str, owner_sub: str) -> type[Story] | None:
        return (
            self.db.query(Story)
            .filter(
                Story.uuid == uuid,
                Story.owner_sub == owner_sub,
            )
            .first()
        )
    
    def get_all(self, limit: int = 100, owner_sub: str | None = None) -> list[Story]:
        query = self.db.query(Story)
        if owner_sub is not None:
            query = query.filter(Story.owner_sub == owner_sub)
        return query.order_by(Story.created_at.desc()).limit(limit).all()
