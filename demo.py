import os
from dotenv import load_dotenv
from agent import PetRescueAgent, AdopterProfile

load_dotenv('.env')

if __name__ == '__main__':
    agent = PetRescueAgent()

    print('=== Pet Rescue Agent Demo ===')
    print('Available tools:', agent.list_tools())

    print('\n=== Available animals ===')
    animals = agent.available_animals(city='Bengaluru')
    for animal in animals:
        print(f'- {animal.name} ({animal.species}, {animal.breed}) — {animal.location} — {animal.urgency}')

    print('\n=== Emergency vets ===')
    vets = agent.emergency_vets(city='Bengaluru', area='Koramangala')
    for vet in vets:
        print(f'- {vet.name} at {vet.clinic} ({vet.area}) — {vet.phone}')

    print('\n=== Adopter matching sample ===')
    profile = AdopterProfile(
        name='Rescue Coordinator',
        city='Bengaluru',
        preferred_species='Dog',
        emergency_support=True,
    )
    matches = agent.match_adopter(profile)
    for animal in matches:
        print(f'- {animal.name}: {animal.story}')

    print('\n=== Rescue brief sample ===')
    brief = agent.rescue_brief(
        animal_id='animal-1',
        incident_description='Found injured near a busy road with visible leg trauma.'
    )
    if isinstance(brief, dict) and brief.get('error'):
        print('Rescue brief unavailable:', brief['error'])
    else:
        print('Rescue brief:')
        print(brief.get('summary', 'No summary available.'))

    print('\n=== Semantic search sample ===')
    try:
        results = agent.semantic_search('urgent injured dog near Koramangala', k=3)
        for result in results:
            print(f"- {result['title']}: {result['metadata'].get('type')}")
    except Exception as exc:
        print('Semantic search failed:', exc)
