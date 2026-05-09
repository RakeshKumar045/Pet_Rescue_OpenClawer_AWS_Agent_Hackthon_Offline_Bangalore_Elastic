from typing import List
from pydantic import BaseModel

class Shelter(BaseModel):
    id: str
    name: str
    city: str
    area: str
    phone: str
    hours: str
    capacity: int
    current_load: int
    tags: List[str]
    notes: str

class Animal(BaseModel):
    id: str
    name: str
    species: str
    breed: str
    age: str
    gender: str
    health_status: str
    location: str
    shelter_id: str
    available: bool
    story: str
    urgency: str

class Vet(BaseModel):
    id: str
    name: str
    clinic: str
    city: str
    area: str
    phone: str
    hours: str
    emergency: bool
    specialties: List[str]
    distance_km: float
    notes: str

shelters = [
    Shelter(
        id="shelter-1",
        name="CUPA Rescue Hub",
        city="Bengaluru",
        area="Koramangala",
        phone="+91 9988776655",
        hours="24x7",
        capacity=120,
        current_load=92,
        tags=["medical", "foster", "urgent"],
        notes="Handles injured dogs, pregnant mothers, and urgent rehoming."
    ),
    Shelter(
        id="shelter-2",
        name="Charlie’s Street Rescue",
        city="Bengaluru",
        area="Whitefield",
        phone="+91 9876543210",
        hours="9am-9pm",
        capacity=60,
        current_load=48,
        tags=["adoption", "foster", "rehab"],
        notes="Strong adoption network and home-based foster volunteers."
    ),
    Shelter(
        id="shelter-3",
        name="CARE Emergency Care",
        city="Bengaluru",
        area="Jayanagar",
        phone="+91 9444332211",
        hours="24x7",
        capacity=80,
        current_load=65,
        tags=["emergency", "vet-access", "night-shift"],
        notes="Nearest to south Bangalore with 24x7 pickup support."
    ),
]

animals = [
    Animal(
        id="animal-1",
        name="Kavi",
        species="Dog",
        breed="Bengal Terrier Mix",
        age="2 years",
        gender="Male",
        health_status="Recovering from fracture",
        location="Koramangala",
        shelter_id="shelter-1",
        available=True,
        story="Found injured near HSR, needs a calm adopter with a fenced yard.",
        urgency="high"
    ),
    Animal(
        id="animal-2",
        name="Mia",
        species="Dog",
        breed="Indian Pariah",
        age="1 year",
        gender="Female",
        health_status="Healthy",
        location="Whitefield",
        shelter_id="shelter-2",
        available=True,
        story="Friendly, active, and good with children. Ideal for a family home.",
        urgency="medium"
    ),
    Animal(
        id="animal-3",
        name="Bolt",
        species="Dog",
        breed="Labrador Mix",
        age="3 years",
        gender="Male",
        health_status="Under observation for skin allergy",
        location="Jayanagar",
        shelter_id="shelter-3",
        available=True,
        story="Loyal and gentle; requires a low-allergen home and regular vet visits.",
        urgency="medium"
    ),
    Animal(
        id="animal-4",
        name="Tara",
        species="Cat",
        breed="Indian Shorthair",
        age="6 months",
        gender="Female",
        health_status="Healthy",
        location="Koramangala",
        shelter_id="shelter-1",
        available=True,
        story="Playful kitten rescued from a traffic island, good with indoor homes.",
        urgency="low"
    ),
    Animal(
        id="animal-5",
        name="Mango",
        species="Dog",
        breed="Beagle Mix",
        age="4 years",
        gender="Male",
        health_status="Recovered from surgery",
        location="Whitefield",
        shelter_id="shelter-2",
        available=False,
        story="Currently in foster care while recovering from treatment.",
        urgency="low"
    ),
]

vets = [
    Vet(
        id="vet-1",
        name="Dr. Priya Rao",
        clinic="24x7 Pet Emergency Care",
        city="Bengaluru",
        area="Koramangala",
        phone="+91 9123456780",
        hours="24x7",
        emergency=True,
        specialties=["trauma", "surgery", "critical care"],
        distance_km=2.5,
        notes="Rapid response team available for urgent pick-ups."
    ),
    Vet(
        id="vet-2",
        name="Dr. Sameer",
        clinic="Whitefield Animal Hospital",
        city="Bengaluru",
        area="Whitefield",
        phone="+91 9012345678",
        hours="9am-10pm",
        emergency=True,
        specialties=["orthopedics", "radiology"],
        distance_km=1.8,
        notes="Open late for rescue consultations and urgent stabilisation."
    ),
    Vet(
        id="vet-3",
        name="Dr. Kavya",
        clinic="CARE Night Vet",
        city="Bengaluru",
        area="Jayanagar",
        phone="+91 9098765432",
        hours="24x7",
        emergency=True,
        specialties=["ICU", "critical care", "surgery"],
        distance_km=3.0,
        notes="Night-shift team with ambulance coordination."
    ),
    Vet(
        id="vet-4",
        name="Dr. Arjun",
        clinic="North Bangalore Vet Clinic",
        city="Bengaluru",
        area="Yelahanka",
        phone="+91 9887766554",
        hours="8am-8pm",
        emergency=False,
        specialties=["general", "vaccination"],
        distance_km=10.2,
        notes="Good for follow-up and adoption medical checks."
    ),
]

def all_documents() -> List[dict]:
    results = []
    for shelter in shelters:
        results.append({
            "type": "shelter",
            "id": shelter.id,
            "title": shelter.name,
            "content": f"{shelter.name} in {shelter.area}, {shelter.city}. {shelter.notes}",
            "metadata": shelter.dict(),
        })
    for animal in animals:
        results.append({
            "type": "animal",
            "id": animal.id,
            "title": f"{animal.name} ({animal.species})",
            "content": f"{animal.name} is a {animal.age} {animal.breed} located in {animal.location}. {animal.story}",
            "metadata": animal.dict(),
        })
    for vet in vets:
        results.append({
            "type": "vet",
            "id": vet.id,
            "title": vet.clinic,
            "content": f"{vet.name} at {vet.clinic} in {vet.area}, {vet.city}. Emergency: {vet.emergency}. {vet.notes}",
            "metadata": vet.dict(),
        })
    return results
