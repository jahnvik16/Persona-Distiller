"""
FastAPI backend for Persona Distiller.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List

from backend.schemas.input import PersonaInput
from backend.agents.identity_resolver import IdentityResolver
from backend.agents.clarification_agent import ClarificationAgent
from backend.agents.data_harvester import DataHarvester
from backend.agents.signal_extractor import SignalExtractor
from backend.agents.persona_synthesizer import PersonaSynthesizer

app = FastAPI(title="Persona Distiller API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Agents
identity_resolver = IdentityResolver()
clarification_agent = ClarificationAgent()
data_harvester = DataHarvester()
signal_extractor = SignalExtractor()
persona_synthesizer = PersonaSynthesizer()

class DistillRequest(BaseModel):
    name: str
    role: Optional[str] = None
    description: Optional[str] = None
    profile_links: Optional[str] = None

@app.post("/api/distill")
async def distill_persona(request: DistillRequest):
    # 1. Parse Input
    links = []
    if request.profile_links:
        links = [link.strip() for link in request.profile_links.split(",") if link.strip()]
    
    user_input = PersonaInput(
        name=request.name,
        role=request.role,
        description=request.description,
        profile_links=links if links else None
    )
    
    # 2. Resolve Identity
    try:
        resolution_result = identity_resolver.resolve(user_input)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Identity resolution failed: {str(e)}")

    if not resolution_result["can_proceed"]:
        # Ambiguous identity
        clarification = clarification_agent.clarify(resolution_result)
        return {
            "status": "ambiguous",
            "ambiguity_score": resolution_result.get("ambiguity_score"),
            "reason": resolution_result.get("reason"),
            "clarification": clarification
        }

    resolved_identity = resolution_result["resolved_identity"]

    # 3. Harvest Data
    try:
        harvest_result = data_harvester.harvest(resolved_identity)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data harvesting failed: {str(e)}")

    if harvest_result['total_chunks'] == 0:
        return {
            "status": "no_data",
            "message": "No data found for this identity."
        }

    # 4. Extract Signals
    try:
        extraction_result = signal_extractor.extract(harvest_result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Signal extraction failed: {str(e)}")

    # 5. Synthesize Persona
    try:
        persona = persona_synthesizer.synthesize(extraction_result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Persona synthesis failed: {str(e)}")

    return {
        "status": "success",
        "persona": persona,
        "meta": {
            "signals_count": extraction_result['total_signals'],
            "chunks_count": harvest_result['total_chunks']
        }
    }

# Mount static files (Frontend)
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
