from pydantic import BaseModel
from typing import List


class ContentResult(BaseModel):

    titles: List[str]

    content: str

    hashtags: List[str]

    keywords: List[str]