from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class New_Job(BaseModel):
    type : str
    payload : str
