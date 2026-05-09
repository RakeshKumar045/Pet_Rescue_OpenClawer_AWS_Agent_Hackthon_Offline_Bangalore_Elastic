import os
from typing import List, Optional
from dotenv import load_dotenv
from pydantic import BaseModel
from data import Shelter, Animal, Vet, shelters, animals, vets

try:
    from vector_search import VectorIndex
except ImportError:
    VectorIndex = None

try:
    from llm_provider import LLMProvider
except ImportError:
    LLMProvider = None

load_dotenv('.env')

class AdopterProfile(BaseModel):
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

class PetRescueAgent:
    def __init__(self):
        self.shelters = shelters
        self.animals = animals
        self.vets = vets
        self.model_provider = os.getenv('MODEL_PROVIDER', 'openai')
        self.openai_key = os.getenv('OPENAI_API_KEY')
        self.vector_index = None
        self.llm = None
        if LLMProvider is not None:
            try:
                self.llm = LLMProvider()
            except Exception:
                self.llm = None

    def _ensure_vector_index(self):
        if VectorIndex is None:
            raise RuntimeError('Vector search dependencies are unavailable. Install langchain-community and jinaai or use only structured search.')
        if self.vector_index is None:
            self.vector_index = VectorIndex()
        return self.vector_index

    def match_adopter(self, profile: AdopterProfile, radius_km: int = 20) -> List[Animal]:
        candidates = [animal for animal in self.animals if animal.available]
        if profile.city:
            candidates = [animal for animal in candidates if animal.location.lower() in profile.city.lower() or any(profile.city.lower() in shelter.city.lower() and shelter.id == animal.shelter_id for shelter in self.shelters)]
        if profile.preferred_species:
            candidates = [animal for animal in candidates if animal.species.lower() == profile.preferred_species.lower()]
        if profile.preferred_breed:
            candidates = [animal for animal in candidates if profile.preferred_breed.lower() in animal.breed.lower()]
        if profile.age_range:
            if 'puppy' in profile.age_range.lower() or 'kitten' in profile.age_range.lower():
                candidates = [animal for animal in candidates if 'month' in animal.age.lower() or '1 year' in animal.age.lower()]
        if profile.emergency_support:
            candidates = sorted(candidates, key=lambda animal: (animal.urgency != 'high', animal.health_status, animal.age))
        else:
            candidates = sorted(candidates, key=lambda animal: (animal.available is False, animal.urgency, animal.health_status, animal.age))
        return candidates[:8]

    def available_animals(self, species: Optional[str] = None, city: Optional[str] = None, breed: Optional[str] = None) -> List[Animal]:
        results = [animal for animal in self.animals if animal.available]
        if species:
            results = [animal for animal in results if animal.species.lower() == species.lower()]
        if city:
            results = [animal for animal in results if animal.location.lower() in city.lower() or any(city.lower() in shelter.city.lower() and shelter.id == animal.shelter_id for shelter in self.shelters)]
        if breed:
            results = [animal for animal in results if breed.lower() in animal.breed.lower()]
        return sorted(results, key=lambda animal: (animal.urgency, animal.health_status, animal.age))

    def emergency_vets(self, city: str, area: Optional[str] = None, specialty: Optional[str] = None) -> List[Vet]:
        results = [vet for vet in self.vets if vet.emergency and vet.city.lower() == city.lower()]
        if area:
            results = [vet for vet in results if area.lower() in vet.area.lower()]
        if specialty:
            results = [vet for vet in results if any(specialty.lower() in spec.lower() for spec in vet.specialties)]
        return sorted(results, key=lambda vet: vet.distance_km)

    def coordinate_rescue(self, animal_id: str, from_area: str, emergency: bool = True) -> dict:
        animal = next((animal for animal in self.animals if animal.id == animal_id), None)
        if not animal:
            return {'error': f'Animal not found: {animal_id}'}
        shelter = next((shelter for shelter in self.shelters if shelter.id == animal.shelter_id), None)
        vets = self.emergency_vets(city='Bengaluru', area=from_area)
        rescue_vet = vets[0] if vets else None

        plan = {
            'animal': animal.dict(),
            'pickup_location': from_area,
            'recommended_shelter': shelter.dict() if shelter else None,
            'recommended_emergency_vet': rescue_vet.dict() if rescue_vet else None,
            'logistics': [
                f"Contact {rescue_vet.name} at {rescue_vet.clinic} via {rescue_vet.phone}." if rescue_vet else "No nearby emergency vet immediately available.",
                f"Send a rescue volunteer to {from_area} for pickup and stabilization.",
                f"Transport to {shelter.name} in {shelter.area}, {shelter.city}." if shelter else "Identify an open shelter or foster home immediately.",
                "Follow up with shelter coordinator for admission and medical handoff."
            ]
        }
        return plan

    def shelter_summary(self, city: Optional[str] = None) -> List[Shelter]:
        results = self.shelters
        if city:
            results = [shelter for shelter in results if shelter.city.lower() == city.lower()]
        return sorted(results, key=lambda shelter: shelter.capacity - shelter.current_load)

    def semantic_search(self, query: str, k: int = 5):
        vector_index = self._ensure_vector_index()
        docs = vector_index.semantic_search(query=query, k=k)
        return [
            {
                'id': doc.metadata.get('id'),
                'title': doc.metadata.get('title'),
                'content': getattr(doc, 'page_content', ''),
                'metadata': doc.metadata,
            }
            for doc in docs
        ]

    def build_search_index(self):
        vector_index = self._ensure_vector_index()
        return vector_index.build_store()

    def index_elasticsearch(self, index_name: str = 'pet-rescue-docs'):
        vector_index = self._ensure_vector_index()
        return vector_index.index_to_elasticsearch(index_name=index_name)

    def rescue_brief(self, animal_id: str, incident_description: str) -> dict:
        animal = next((animal for animal in self.animals if animal.id == animal_id), None)
        if not animal:
            return {'error': f'Animal not found: {animal_id}'}
        shelter = next((shelter for shelter in self.shelters if shelter.id == animal.shelter_id), None)
        vets = self.emergency_vets(city='Bengaluru', area=animal.location)
        vet = vets[0] if vets else None

        if self.llm is None:
            return {
                'error': 'LLM provider unavailable. Set MODEL_PROVIDER=openai or MODEL_PROVIDER=bedrock and install dependencies.'
            }

        prompt = (
            f"You are coordinating an emergency pet rescue in Bengaluru. An animal named {animal.name} "
            f"was found in {animal.location}. Provide a concise rescue briefing including the animal's current state, "
            f"recommended emergency vet, suggested pickup plan, and the best shelter handoff.\n\n"
            f"Animal details:\n"
            f"- Name: {animal.name}\n"
            f"- Species: {animal.species}\n"
            f"- Breed: {animal.breed}\n"
            f"- Age: {animal.age}\n"
            f"- Health: {animal.health_status}\n"
            f"- Location: {animal.location}\n"
            f"- Urgency: {animal.urgency}\n"
            f"- Shelter: {shelter.name if shelter else 'Unknown'} ({shelter.area if shelter else 'Unknown'})\n"
            f"- Incident: {incident_description}\n\n"
            f"Use the nearest emergency vet if available and give actionable next steps."
        )
        summary = self.llm.chat(prompt, temperature=0.6, max_tokens=400)
        return {
            'animal': animal.dict(),
            'recommended_vet': vet.dict() if vet else None,
            'recommended_shelter': shelter.dict() if shelter else None,
            'summary': summary,
        }

    def list_tools(self) -> List[str]:
        return [
            'match_adopter',
            'available_animals',
            'emergency_vets',
            'coordinate_rescue',
            'semantic_search',
            'build_search_index',
            'index_elasticsearch',
            'rescue_brief',
            'shelter_summary',
        ]
