from pydantic import BaseModel

class EvidenceQueryRewriteResult(BaseModel):
    standalone_query: str = ""

    @property
    def query(self) -> str:
        return self.standalone_query