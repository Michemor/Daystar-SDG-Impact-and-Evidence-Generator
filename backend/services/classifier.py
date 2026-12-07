import re
import json
import logging
import os

logger = logging.getLogger(__name__)

# Basic Keyword Ontology (Expanded)
SDG_KEYWORDS = {
    1: ["poverty", "income", "welfare", "poor", "social protection", "microfinance"],
    2: ["hunger", "food security", "agriculture", "nutrition", "crops", "farming"],
    3: ["health", "disease", "mortality", "well-being", "mental health", "hospital", "clinic"],
    4: ["education", "literacy", "school", "training", "university", "learning", "teaching"],
    5: ["gender", "women", "equality", "girls", "female", "empowerment"],
    6: ["water", "sanitation", "hygiene", "drinking", "sewage", "wastewater"],
    7: ["energy", "electricity", "solar", "renewable", "power", "grid"],
    8: ["economy", "growth", "employment", "work", "jobs", "gdp", "tourism"],
    9: ["infrastructure", "innovation", "industry", "manufacturing", "research"],
    10: ["inequality", "migration", "discrimination", "inclusion", "equal opportunity"],
    11: ["cities", "urban", "housing", "transport", "community", "settlement"],
    12: ["consumption", "production", "waste", "recycling", "sustainability", "resource"],
    13: ["climate", "co2", "emissions", "global warming", "carbon", "weather", "greenhouse"],
    14: ["ocean", "marine", "fish", "sea", "coastal", "bluewater"],
    15: ["land", "forest", "biodiversity", "ecosystem", "soil", "deforestation"],
    16: ["peace", "justice", "institution", "violence", "corruption", "law", "governance"],
    17: ["partnership", "cooperation", "collaboration", "capacity building", "data"]
}

class LightweightClassifier:
    """
    A rule-based classifier that scores text against SDG keyword lists.
    Used when heavy ML models (Torch/Transformers) are unavailable.
    """
    
    def classify(self, text):
        """
        Returns a list of dicts: {'sdg': int, 'score': float, 'evidence': str}
        """
        results = []
        text_lower = text.lower()
        
        for sdg_id, keywords in SDG_KEYWORDS.items():
            score = 0
            hits = []
            
            for word in keywords:
                # Simple presence check; can be upgraded to regex
                if word in text_lower:
                    # Weight can be adjusted based on word checks (e.g. "no poverty" > "poverty")
                    count = text_lower.count(word)
                    score += (1.0 + (0.1 * count)) # Base + freq boost
                    hits.append(word)
            
            # Normalize score roughly 0 to 1 (heuristic)
            final_score = min(score / 5.0, 1.0)
            
            if final_score > 0.2:
                results.append({
                    'sdg': sdg_id,
                    'score': round(final_score, 2),
                    'justification': f"Found keywords: {', '.join(hits[:5])}"
                })
        
        # Sort by score desc
        return sorted(results, key=lambda x: x['score'], reverse=True)

# Singleton accessibility
classifier = LightweightClassifier()
