from pydantic import BaseModel


class SourceReference(BaseModel):
    title: str
    reference: str
    url: str | None = None

