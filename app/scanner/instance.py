from app.clip_engine.instance import clip_engine
from app.reference_manager.instance import reference_manager
from app.scanner.service import Scanner

scanner = Scanner(reference_manager=reference_manager, clip_engine=clip_engine)
