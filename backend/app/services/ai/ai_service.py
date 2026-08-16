from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from app.core.config import settings


class AIService(ABC):
    @abstractmethod
    async def extract_requirements(self, text: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def recommend_access_method(self, requirements: Dict[str, Any]) -> str:
        pass


class LLMProvider(AIService):
    def __init__(self):
        self.api_key = settings.AI_API_KEY
        self.model = settings.AI_MODEL
    
    async def extract_requirements(self, text: str) -> Dict[str, Any]:
        if not self.api_key:
            raise ValueError("AI API key not configured")
        
        # Placeholder for actual LLM implementation
        # This would use OpenAI API or similar
        import httpx
        import json
        
        prompt = f"""
        Extract the following information from this request: "{text}"
        
        Return JSON with these fields:
        - item: the main item needed
        - category: general category
        - date: date needed (if mentioned)
        - start_time: start time (if mentioned)
        - end_time: end time (if mentioned)
        - duration_hours: duration in hours
        - budget: budget amount (if mentioned)
        - location: location (if mentioned)
        - radius_km: search radius (if mentioned)
        - purpose: purpose of the need
        """
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.3
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    content = result["choices"][0]["message"]["content"]
                    # Parse the JSON response
                    return json.loads(content)
        except Exception as e:
            print(f"LLM extraction failed: {e}")
        
        return {}
    
    async def recommend_access_method(self, requirements: Dict[str, Any]) -> str:
        if not self.api_key:
            raise ValueError("AI API key not configured")
        
        # Placeholder for LLM-based recommendation
        return "rent"


class FallbackParser(AIService):
    """Deterministic rule-based parser that works without AI API"""
    
    async def extract_requirements(self, text: str) -> Dict[str, Any]:
        text_lower = text.lower()
        result = {
            "item": "",
            "category": None,
            "date": None,
            "start_time": None,
            "end_time": None,
            "duration_hours": None,
            "budget": None,
            "location": None,
            "radius_km": None,
            "purpose": None
        }
        
        # Extract item (first noun phrase or keyword)
        common_items = [
            "projector", "camera", "laptop", "drone", "speaker", "microphone",
            "tent", "camping gear", "bicycle", "car", "tools", "ladder",
            "furniture", "appliance", "gaming console", "vr headset"
        ]
        
        for item in common_items:
            if item in text_lower:
                result["item"] = item
                break
        
        if not result["item"]:
            # Try to extract first significant word
            words = text_lower.split()
            for word in words:
                if len(word) > 3 and word not in ["need", "want", "looking", "for", "the", "a", "an"]:
                    result["item"] = word
                    break
        
        # Extract budget
        import re
        budget_patterns = [
            r'₹(\d+)',
            r'rs\.?\s*(\d+)',
            r'rupees?\s*(\d+)',
            r'(\d+)\s*rupees?',
            r'under\s*₹?(\d+)',
            r'below\s*₹?(\d+)'
        ]
        
        for pattern in budget_patterns:
            match = re.search(pattern, text_lower)
            if match:
                result["budget"] = float(match.group(1))
                break
        
        # Extract duration
        duration_patterns = [
            r'(\d+)\s*hours?',
            r'(\d+)\s*hrs?',
            r'(\d+)\s*h\b'
        ]
        
        for pattern in duration_patterns:
            match = re.search(pattern, text_lower)
            if match:
                result["duration_hours"] = int(match.group(1))
                break
        
        # Extract time range
        time_pattern = r'(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)\s*(?:to|-)\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)'
        time_match = re.search(time_pattern, text_lower)
        if time_match:
            result["start_time"] = time_match.group(1)
            result["end_time"] = time_match.group(2)
        
        # Extract date
        date_keywords = ["today", "tomorrow", "next week", "this weekend"]
        for keyword in date_keywords:
            if keyword in text_lower:
                result["date"] = keyword
                break
        
        # Extract location/radius
        location_pattern = r'within\s*(\d+)\s*km'
        location_match = re.search(location_pattern, text_lower)
        if location_match:
            result["radius_km"] = float(location_match.group(1))
        
        # Extract purpose
        purpose_keywords = ["event", "party", "work", "project", "trip", "function"]
        for keyword in purpose_keywords:
            if keyword in text_lower:
                result["purpose"] = keyword
                break
        
        return result
    
    async def recommend_access_method(self, requirements: Dict[str, Any]) -> str:
        """Rule-based access method recommendation"""
        
        duration = requirements.get("duration_hours", 0)
        budget = requirements.get("budget", 0)
        
        # Decision logic
        if duration <= 24:
            return "rent"
        elif duration <= 168:  # 1 week
            if budget > 10000:
                return "rent"
            else:
                return "borrow"
        elif duration <= 720:  # 1 month
            if budget > 50000:
                return "buy"
            else:
                return "rent"
        else:
            return "buy"


def get_ai_service() -> AIService:
    if settings.AI_API_KEY and settings.AI_PROVIDER == "openai":
        return LLMProvider()
    return FallbackParser()
