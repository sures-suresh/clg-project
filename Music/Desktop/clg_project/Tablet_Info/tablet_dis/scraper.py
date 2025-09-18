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
            logger.debug(f"Direct JSON parsing failed, trying to extract from: {content}")
            start = content.find('{')
            end = content.rfind('}') + 1
            if start != -1 and end > start:
                try:
                    return json.loads(content[start:end])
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
            "storage_en": tablet.storage_en or "",
            "storage_ta": tablet.storage_ta or "",
            "interactions_en": tablet.interactions_en or "",
            "interactions_ta": tablet.interactions_ta or "",
        }

    # AI prompt
    system_msg = {
        "role": "system",
        "content": (
            "You are a medical information generator. "
            "Return ONLY a valid JSON object. No explanations, no code fences, no markdown."
        ),
    }
    
    user_prompt = (
        f'Provide clear and simple medical information about "{tablet_name}" '
        'as a JSON object with these exact keys: '
        '{"name_en": "...", "name_ta": "...", '
        '"benefits_en": "...", "benefits_ta": "...", '
        '"side_effects_en": "...", "side_effects_ta": "...", '
        '"dosage_en": "...", "dosage_ta": "...", '
        '"age_group_en": "...", "age_group_ta": "...", '
        '"storage_en": "...", "storage_ta": "...", '
        '"interactions_en": "...", "interactions_ta": "..."} '

        # Benefits
        "For benefits_en: Write 3–4 short points separated by new lines. "
        "The FIRST point must clearly say the main health problem this tablet solves. "
        "Other points should describe extra helpful benefits in simple words. "

        # Side Effects
        "For side_effects_en: Write 3–4 bullet-style points separated by new lines. "
        "First point must say who should NOT take this tablet (e.g., pregnant women, children, people with diabetes). "
        "Second point must always start with: 'If taken continuously for a long time, it may cause ...' "
        "Third point must explain the most common side effects (like nausea, dizziness, stomach upset). "
        "Keep the language very simple and easy for common people. "

        # Dosage & Timing
        "For dosage_en: Write in two parts separated by new lines. "
        "First line must start with 'Timing:' and clearly say when to take the tablet. "
        "Second line must start with 'Dosage:' and include both adults and children, like: "
        "'Dosage: Adults 500–1000mg every 6 hours; Children 10–20mg as advised by doctor'. "

        # Age Group
        "For age_group_en: Write in simple words like 'Adults only', 'Children above 6 years', etc. "

        # Storage
        "For storage_en: Write 1–2 simple lines, like 'Store in a cool, dry place away from sunlight. Keep out of reach of children.' "

        # Drug Interactions
        "For interactions_en: Write 2–3 lines in simple words, like 'Do not take with alcohol', 'Avoid combining with other painkillers'. "

        # Tamil instructions
        "For all Tamil fields, provide natural and simple translations. "
        "If a reliable Tamil translation is not possible, leave the Tamil field empty. "

        # Important for parsing
        "Return ONLY the JSON object, no explanations, no markdown."

    )
    
    messages = [system_msg, {"role": "user", "content": user_prompt}]

    info = call_models_for_json(messages)
    if info:
        logger.debug(f"Parsed API JSON: {info}")
        try:
            # Save to database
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
                storage_en=info.get("storage_en", ""),
                storage_ta=info.get("storage_ta", ""),
                interactions_en=info.get("interactions_en", ""),
                interactions_ta=info.get("interactions_ta", ""),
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
            "storage_en": info.get("storage_en", ""),
            "storage_ta": info.get("storage_ta", ""),
            "interactions_en": info.get("interactions_en", ""),
            "interactions_ta": info.get("interactions_ta", ""),
        }

    # If API fails, return minimal fallback
    logger.debug(f"Using fallback data for: {tablet_name}")
    return {
        "name_en": tablet_name.title(),
        "name_ta": "",
        "advantages_en": "Please consult a doctor for full benefits information.",
        "advantages_ta": "",
        "disadvantages_en": "Please consult a doctor for side effects information.",
        "disadvantages_ta": "",
        "dosage_timing_en": "Please follow doctor's prescription.",
        "dosage_timing_ta": "",
        "age_group_en": "Consult a healthcare professional.",
        "age_group_ta": "",
        "storage_en": "Store in a cool, dry place.",
        "storage_ta": "",
        "interactions_en": "Consult a doctor about possible drug interactions.",
        "interactions_ta": "",
    }
