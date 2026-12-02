from pydantic import BaseModel, Field


class ProtocolBody(BaseModel):
    title: str = ""
    drug_id: str
    disease: str
    species: str = "human"
    mechanism_claim: str
    primary_node: str
    primary_readout: str
    claimed_direction: str
    dose_occupancy: float | None = None
    hypothesis: str = ""
    analysis_plan: str = ""
    primary_endpoint: str = ""
    population: str = ""
    comparator: str = ""


class ProtocolCreate(ProtocolBody):
    investigator_alias: str
    institution: str = ""
    email: str | None = None
    consent: bool = False


class EraseIn(BaseModel):
    confirm: str = Field(min_length=2)
