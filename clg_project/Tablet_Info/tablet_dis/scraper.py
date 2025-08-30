import os
import json
import requests
import logging
from .models import Tablet

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def call_models_for_json(messages):
    """
    Call OpenRouter API to get JSON response for medication information
    """
    api_key = os.getenv('OPENROUTER_API_KEY')
    if not api_key:
        logger.error("OPENROUTER_API_KEY not found in environment variables")
        return None
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "Tablet Information System"
    }
    
    data = {
        "model": "openai/gpt-3.5-turbo",
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 800
    }
    
    try:
        logger.debug(f"Calling OpenRouter API with messages: {messages}")
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        content = result['choices'][0]['message']['content'].strip()
        
        # Try to parse as JSON
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # If direct parsing fails, try to extract JSON from the content
            logger.debug(f"Direct JSON parsing failed, trying to extract from: {content}")
            
            # Look for JSON-like content between curly braces
            start = content.find('{')
            end = content.rfind('}') + 1
            
            if start != -1 and end > start:
                json_str = content[start:end]
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    logger.error(f"Failed to extract JSON from response: {content}")
                    return None
            
            logger.error(f"No valid JSON found in response: {content}")
            return None
            
    except requests.exceptions.RequestException as e:
        logger.error(f"API request failed: {e}")
        return None
    except KeyError as e:
        logger.error(f"Unexpected API response format: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error calling API: {e}")
        return None

def get_comprehensive_fallback_data(tablet_name):
    """
    Provide comprehensive fallback data for common medications
    """
    # Normalize tablet name for lookup
    name_lower = tablet_name.lower().strip()
    
    # Common medications with their information
    fallback_data = {
        'paracetamol': {
            "name_en": "Paracetamol",
            "benefits_en": "Reduces fever and relieves mild to moderate pain including headache, toothache, and muscle pain.",
            "side_effects_en": "Generally well tolerated. Rare side effects may include skin rash, nausea, and liver damage with overdose.",
            "dosage_en": "Adults: 500-1000mg every 4-6 hours. Maximum 4g per day. Children: 10-15mg/kg every 4-6 hours.",
            "age_group_en": "Adults and children over 2 months"
        },
        'ibuprofen': {
            "name_en": "Ibuprofen",
            "benefits_en": "Anti-inflammatory drug that reduces pain, fever, and inflammation. Effective for headaches, dental pain, menstrual pain, and arthritis.",
            "side_effects_en": "May cause stomach upset, heartburn, dizziness. Avoid if history of stomach ulcers or kidney problems.",
            "dosage_en": "Adults: 200-400mg every 4-6 hours. Maximum 1200mg per day. Take with food.",
            "age_group_en": "Adults and children over 6 months"
        },
        'aspirin': {
            "name_en": "Aspirin",
            "benefits_en": "Reduces pain, fever, and inflammation. Also used for cardiovascular protection in low doses.",
            "side_effects_en": "May cause stomach irritation, bleeding, allergic reactions. Not suitable for children under 16.",
            "dosage_en": "Adults: 300-900mg every 4 hours for pain. 75-100mg daily for heart protection.",
            "age_group_en": "Adults only (not for children under 16)"
        },
        'albuterol': {
            "name_en": "Albuterol",
            "benefits_en": "Bronchodilator that opens airways. Used for asthma, COPD, and exercise-induced bronchospasm.",
            "side_effects_en": "May cause tremors, nervousness, rapid heartbeat, headache, throat irritation.",
            "dosage_en": "Inhaler: 1-2 puffs every 4-6 hours as needed. Nebulizer: 2.5mg 3-4 times daily.",
            "age_group_en": "Adults and children 4 years and older"
        },
        'amoxicillin': {
            "name_en": "Amoxicillin",
            "benefits_en": "Antibiotic effective against bacterial infections including respiratory, ear, throat, and urinary tract infections.",
            "side_effects_en": "Common: nausea, diarrhea, stomach upset. Allergic reactions possible in penicillin-sensitive patients.",
            "dosage_en": "Adults: 250-500mg every 8 hours. Children: 20-40mg/kg daily divided into 3 doses.",
            "age_group_en": "All ages as prescribed by doctor"
        },
        'metformin': {
            "name_en": "Metformin",
            "benefits_en": "Controls blood sugar levels in type 2 diabetes. Helps improve insulin sensitivity and may aid weight management.",
            "side_effects_en": "Common: nausea, diarrhea, stomach upset, metallic taste. Take with meals to reduce side effects.",
            "dosage_en": "Adults: Start 500mg twice daily with meals. May increase to maximum 2000mg daily.",
            "age_group_en": "Adults and children 10 years and older"
        },
        'omeprazole': {
            "name_en": "Omeprazole",
            "benefits_en": "Reduces stomach acid production. Treats acid reflux, heartburn, stomach ulcers, and GERD.",
            "side_effects_en": "Generally well tolerated. May cause headache, nausea, diarrhea, abdominal pain.",
            "dosage_en": "Adults: 20-40mg once daily before breakfast. Take 30-60 minutes before eating.",
            "age_group_en": "Adults and children 1 year and older"
        },
        'lisinopril': {
            "name_en": "Lisinopril",
            "benefits_en": "ACE inhibitor that lowers blood pressure and protects heart and kidneys. Used for hypertension and heart failure.",
            "side_effects_en": "May cause dry cough, dizziness, headache, elevated potassium levels. Monitor blood pressure regularly.",
            "dosage_en": "Adults: Start 10mg once daily. May adjust to 20-40mg daily based on response.",
            "age_group_en": "Adults only"
        },
        'atorvastatin': {
            "name_en": "Atorvastatin",
            "benefits_en": "Lowers cholesterol and reduces risk of heart disease and stroke. Helps prevent cardiovascular events.",
            "side_effects_en": "May cause muscle pain, headache, nausea, constipation. Rarely causes serious muscle problems.",
            "dosage_en": "Adults: 10-80mg once daily in the evening. Regular cholesterol monitoring required.",
            "age_group_en": "Adults only"
        },
        'cetirizine': {
            "name_en": "Cetirizine",
            "benefits_en": "Antihistamine for allergic reactions, hay fever, hives, and itching. Non-drowsy formula available.",
            "side_effects_en": "May cause drowsiness, dry mouth, fatigue, headache. Less sedating than older antihistamines.",
            "dosage_en": "Adults: 10mg once daily. Children 6-12 years: 5-10mg once daily.",
            "age_group_en": "Adults and children 6 months and older"
        }
    }
    
    # Try exact match first
    if name_lower in fallback_data:
        return fallback_data[name_lower]
    
    # Try partial matching
    for key, value in fallback_data.items():
        if name_lower in key or key in name_lower:
            return value
    
    # Generic fallback for unknown medications
    return {
        "name_en": tablet_name.title(),
        "benefits_en": "Please consult a healthcare professional for information about this medication's benefits and uses.",
        "side_effects_en": "Please consult a healthcare professional for information about this medication's side effects and precautions.",
        "dosage_en": "Please follow your doctor's prescription and consult a healthcare professional for proper dosage information.",
        "age_group_en": "Please consult a healthcare professional for age-appropriate usage"
    }

def scrape_tablet_details(tablet_name: str):
    """
    Main function to scrape tablet details from API or fallback data
    """
    logger.debug(f"Searching for: {tablet_name}")
    
    # Check if tablet exists in DB
    tablet = Tablet.objects.filter(name_en__iexact=tablet_name).first()
    if tablet:
        logger.debug(f"Found cached data for {tablet_name}")
        return {
            "name_en": tablet.name_en,
            "name_ta": tablet.name_ta or "",
            "advantages_en": tablet.advantages_en,
            "advantages_ta": tablet.advantages_ta or "",
            "disadvantages_en": tablet.disadvantages_en,
            "disadvantages_ta": tablet.disadvantages_ta or "",
            "dosage_timing_en": tablet.dosage_timing_en,
            "dosage_timing_ta": tablet.dosage_timing_ta or "",
            "age_group_en": tablet.age_group_en,
            "age_group_ta": tablet.age_group_ta or "",
        }

    # Try to get data from API
    system_msg = {
        "role": "system",
        "content": (
            "You are a medical information generator. "
            "Return ONLY a valid JSON object. No explanations, no code fences, no markdown."
        ),
    }
    
    user_prompt = (
        f'Provide accurate medical information about "{tablet_name}" '
        'as a JSON object with these exact keys: '
        '{"name_en": "...", "name_ta": "...", "benefits_en": "...", "benefits_ta": "...", '
        '"side_effects_en": "...", "side_effects_ta": "...", "dosage_en": "...", "dosage_ta": "...", '
        '"age_group_en": "...", "age_group_ta": "..."} '
        "Use short, clinical sentences suitable for patient education in both English and Tamil. "
        "For Tamil, provide accurate translations. If unsure about Tamil, leave Tamil fields empty. "
        "Return only the JSON object."
    )
    
    messages = [system_msg, {"role": "user", "content": user_prompt}]

    info = call_models_for_json(messages)
    if info:
        logger.debug(f"Parsed API JSON: {info}")
        try:
            # Save to database for caching
            tablet = Tablet.objects.create(
                name_en=info.get("name_en", tablet_name),
                name_ta=info.get("name_ta", ""),
                advantages_en=info.get("benefits_en", ""),
                advantages_ta=info.get("benefits_ta", ""),
                disadvantages_en=info.get("side_effects_en", ""),
                disadvantages_ta=info.get("side_effects_ta", ""),
                dosage_timing_en=info.get("dosage_en", ""),
                dosage_timing_ta=info.get("dosage_ta", ""),
                age_group_en=info.get("age_group_en", ""),
                age_group_ta=info.get("age_group_ta", ""),
            )
            logger.debug(f"Cached new tablet entry: {tablet.name_en}")
        except Exception as e:
            logger.error(f"Failed to cache tablet data: {e}")
            
        return {
            "name_en": info.get("name_en", tablet_name),
            "name_ta": info.get("name_ta", ""),
            "advantages_en": info.get("benefits_en", ""),
            "advantages_ta": info.get("benefits_ta", ""),
            "disadvantages_en": info.get("side_effects_en", ""),
            "disadvantages_ta": info.get("side_effects_ta", ""),
            "dosage_timing_en": info.get("dosage_en", ""),
            "dosage_timing_ta": info.get("dosage_ta", ""),
            "age_group_en": info.get("age_group_en", ""),
            "age_group_ta": info.get("age_group_ta", ""),
        }

    # Use fallback data if API fails
    logger.debug(f"Using fallback data for: {tablet_name}")
    fb = get_comprehensive_fallback_data(tablet_name)
    
    # Save fallback data to database
    try:
        tablet = Tablet.objects.create(
            name_en=fb.get("name_en", tablet_name),
            name_ta="",
            advantages_en=fb.get("benefits_en", ""),
            advantages_ta="",
            disadvantages_en=fb.get("side_effects_en", ""),
            disadvantages_ta="",
            dosage_timing_en=fb.get("dosage_en", ""),
            dosage_timing_ta="",
            age_group_en=fb.get("age_group_en", ""),
            age_group_ta="",
        )
        logger.debug(f"Cached fallback data for: {tablet.name_en}")
    except Exception as e:
        logger.error(f"Failed to cache fallback data: {e}")
    
    return {
        "name_en": fb.get("name_en", tablet_name),
        "name_ta": "",
        "advantages_en": fb.get("benefits_en", ""),
        "advantages_ta": "",
        "disadvantages_en": fb.get("side_effects_en", ""),
        "disadvantages_ta": "",
        "dosage_timing_en": fb.get("dosage_en", ""),
        "dosage_timing_ta": "",
        "age_group_en": fb.get("age_group_en", ""),
        "age_group_ta": "",
    }
