from pydantic import BaseModel


class EvidenceQueryRewriteResult(BaseModel):
## Based on the output format requirements defined for this class,
# tell the LLM what structure should be returned.
    standalone_query: str = ""

    @property
    def query(self) -> str:
        return self.standalone_query