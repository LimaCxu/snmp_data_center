from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from datetime import datetime

class WritingData(BaseModel):
    bucket_name: str
    measurement: str
    tag: Dict[str,str]
    field: Any
    timestamp: Optional[datetime] = None

class ReadingData(BaseModel):
    bucket_name: str
    time_interval: int = None
    measurement: str
    tag: Dict[str,str]
    field: List[str]