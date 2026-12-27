from system.storage.database import SubjectSession
from system.storage.models import Entity
from sqlalchemy import or_

class SubjectRepository:
    def create_entity(self, uuid: str, node_id: str, title: str, entity_type: str, g_sub: str, core_text: str):
        session = SubjectSession()
        try:
            entity = Entity(
                uuid=uuid,
                node_id=node_id,
                title=title,
                type=entity_type,
                g_sub=g_sub,
                core_text=core_text
            )
            session.add(entity)
            session.commit()
            return entity
        finally:
            session.close()

    def get_by_uuid(self, uuid: str):
        session = SubjectSession()
        try:
            return session.query(Entity).filter_by(uuid=uuid).first()
        finally:
            session.close()

    def get_by_node_id(self, node_id: str):
        session = SubjectSession()
        try:
            return session.query(Entity).filter_by(node_id=node_id).first()
        finally:
            session.close()

    def search(self, keyword: str, limit=50):
        session = SubjectSession()
        try:
            pattern = f"%{keyword}%"
            return session.query(Entity).filter(
                or_(
                    Entity.title.ilike(pattern),
                    Entity.core_text.ilike(pattern),
                    Entity.node_id.ilike(pattern)
                )
            ).limit(limit).all()
        finally:
            session.close()

    def delete_by_uuid(self, uuid: str):
        session = SubjectSession()
        try:
            entity = session.query(Entity).filter_by(uuid=uuid).first()
            if entity:
                session.delete(entity)
                session.commit()
                return True
            return False
        finally:
            session.close()