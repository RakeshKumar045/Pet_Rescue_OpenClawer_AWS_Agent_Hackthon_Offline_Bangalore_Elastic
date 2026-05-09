from typing import List, Dict


def normalize_post(raw: Dict) -> Dict:
    return {
        'source': raw.get('source', 'unknown'),
        'title': raw.get('title', ''),
        'description': raw.get('description', ''),
        'location': raw.get('location', ''),
        'contact': raw.get('contact', ''),
        'urgency': raw.get('urgency', 'medium'),
        'animal_type': raw.get('animal_type', 'unknown'),
        'timestamp': raw.get('timestamp'),
    }


def crawl_whatsapp_group(posts: List[Dict]) -> List[Dict]:
    return [normalize_post(post) for post in posts]


def crawl_missing_pet_page(html_content: str) -> List[Dict]:
    # Placeholder: parse structured rescue posts from HTML with a real crawler
    return []


def crawl_vet_directory(listings: List[Dict]) -> List[Dict]:
    return [
        {
            'source': item.get('source', 'vet-directory'),
            'title': item.get('clinic_name', ''),
            'location': item.get('area', ''),
            'contact': item.get('phone', ''),
            'emergency': item.get('emergency', True),
            'notes': item.get('notes', ''),
        }
        for item in listings
    ]
