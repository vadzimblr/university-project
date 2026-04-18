from typing import Optional, List
from sqlalchemy.orm import Session

from ..models.document import Document


class DocumentRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create(
        self,
        filename: str,
        owner_sub: str,
        file_size: Optional[int] = None,
        mime_type: Optional[str] = None,
    ) -> Document:
        document = Document(
            filename=filename,
            owner_sub=owner_sub,
            file_size=file_size,
            mime_type=mime_type
        )
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        return document
    
    def get_by_id(self, document_id: str, owner_sub: Optional[str] = None) -> Optional[Document]:
        query = self.db.query(Document).filter(Document.id == document_id)
        if owner_sub is not None:
            query = query.filter(Document.owner_sub == owner_sub)
        return query.first()
    
    def get_by_filename(self, filename: str, owner_sub: Optional[str] = None) -> Optional[Document]:
        query = self.db.query(Document).filter(Document.filename == filename)
        if owner_sub is not None:
            query = query.filter(Document.owner_sub == owner_sub)
        return query.first()

    def list_by_owner(self, owner_sub: str) -> List[Document]:
        return (
            self.db.query(Document)
            .filter(Document.owner_sub == owner_sub)
            .order_by(Document.created_at.desc())
            .all()
        )
    
    def update(self, document: Document) -> Document:
        self.db.commit()
        self.db.refresh(document)
        return document
    
    def delete(self, document_id: str, owner_sub: Optional[str] = None) -> bool:
        document = self.get_by_id(document_id, owner_sub=owner_sub)
        if document:
            self.db.delete(document)
            self.db.commit()
            return True
        return False
