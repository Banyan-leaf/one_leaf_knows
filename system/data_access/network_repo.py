from system.storage.database import NetworkSession
from system.storage.models import NetworkFingerprint
from datetime import date

class NetworkRepository:
    def create_fingerprint(self, entity_uuid: str, core_text: str, g_net: str, version: int = 1):
        session = NetworkSession()
        try:
            fp = NetworkFingerprint(
                entity_uuid=entity_uuid,
                core_text=core_text,
                g_net=g_net,
                version=version,
                snapshot_date=date.today()
            )
            session.add(fp)
            session.commit()
            return fp
        finally:
            session.close()

    def get_latest_by_uuid(self, entity_uuid: str):
        session = NetworkSession()
        try:
            return session.query(NetworkFingerprint)\
                .filter_by(entity_uuid=entity_uuid)\
                .order_by(NetworkFingerprint.version.desc())\
                .first()
        finally:
            session.close()

    def delete_all_fingerprints_by_entity(self, entity_uuid: str):
        session = NetworkSession()
        try:
            session.query(NetworkFingerprint).filter_by(entity_uuid=entity_uuid).delete()
            session.commit()
        finally:
            session.close()