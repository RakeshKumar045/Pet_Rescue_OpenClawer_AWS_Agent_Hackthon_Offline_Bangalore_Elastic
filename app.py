import os
from typing import Optional
from pydantic import BaseModel
from agent import PetRescueAgent, AdopterProfile

try:
    from fastapi import FastAPI, HTTPException
except ImportError as exc:
    raise ImportError(
        'FastAPI is required to run app.py. Install with `pip install fastapi uvicorn`.'
    ) from exc

app = FastAPI(title='Pet Rescue & Adoption Coordinator')
agent = PetRescueAgent()

class AdopterRequest(BaseModel):
    name: str
    city: str
    area: Optional[str] = None
    preferred_species: Optional[str] = None
    preferred_breed: Optional[str] = None
    age_range: Optional[str] = None
    energy_level: Optional[str] = None
    home_type: Optional[str] = None
    experience: Optional[str] = None
    emergency_support: bool = False

class MatchResponse(BaseModel):
    matches: list
    shelter_summary: list

@app.get('/animals')
def get_animals(species: Optional[str] = None, city: Optional[str] = None, breed: Optional[str] = None):
    results = agent.available_animals(species=species, city=city, breed=breed)
    return {'count': len(results), 'animals': [animal.dict() for animal in results]}

@app.get('/vets/emergency')
def get_emergency_vets(city: str, area: Optional[str] = None, specialty: Optional[str] = None):
    results = agent.emergency_vets(city=city, area=area, specialty=specialty)
    return {'count': len(results), 'vets': [vet.dict() for vet in results]}

@app.post('/match-adopter', response_model=MatchResponse)
def match_adopter(request: AdopterRequest):
    profile = AdopterProfile(**request.dict())
    matches = agent.match_adopter(profile)
    if not matches:
        raise HTTPException(status_code=404, detail='No matching animals found')
    shelter_summary = [shelter.dict() for shelter in agent.shelter_summary(city=profile.city)]
    return {'matches': [animal.dict() for animal in matches], 'shelter_summary': shelter_summary}

@app.post('/coordinate-rescue')
def coordinate_rescue(animal_id: str, pickup_area: str, emergency: bool = True):
    plan = agent.coordinate_rescue(animal_id=animal_id, from_area=pickup_area, emergency=emergency)
    if 'error' in plan:
        raise HTTPException(status_code=404, detail=plan['error'])
    return plan

@app.post('/rescue-brief')
def rescue_brief(animal_id: str, incident_description: str):
    brief = agent.rescue_brief(animal_id=animal_id, incident_description=incident_description)
    if 'error' in brief:
        raise HTTPException(status_code=400, detail=brief['error'])
    return brief

@app.post('/search')
def semantic_search(query: str, k: Optional[int] = 5):
    try:
        results = agent.semantic_search(query=query, k=k)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return {'count': len(results), 'results': results}

@app.post('/build-search-index')
def build_search_index():
    try:
        store = agent.build_search_index()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return {'status': 'built', 'persist_directory': store.persist_directory}

@app.post('/index-elasticsearch')
def index_elasticsearch(index_name: Optional[str] = 'pet-rescue-docs'):
    try:
        result = agent.index_elasticsearch(index_name=index_name)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return result

@app.get('/tools')
def list_tools():
    return {'tools': agent.list_tools()}

if __name__ == '__main__':
    import uvicorn
    port = int(os.getenv('PORT', 8080))
    uvicorn.run('app:app', host='0.0.0.0', port=port, reload=True)
