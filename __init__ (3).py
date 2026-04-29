from pathlib import Path
from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "Enterprise Multi-Agent KM"
    base_dir: Path = Path(__file__).resolve().parents[3]
    data_dir: Path = base_dir / "data"
    db_path: Path = data_dir / "km.db"
    upload_dir: Path = data_dir / "uploads"
    top_k: int = 5
    chunk_size: int = 900
    chunk_overlap: int = 140


settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
settings.upload_dir.mkdir(parents=True, exist_ok=True)
