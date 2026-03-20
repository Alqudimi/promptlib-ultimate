import re
from typing import List, Dict, Any
from promptlib.core.models.prompt import Prompt

class OptimizationEngine:
    def __init__(self):
        pass

    def optimize(self, prompt: Prompt) -> Dict[str, Any]:
        content = prompt.content
        suggestions = []
        
        # 1. Structural Analysis
        if not content.startswith("Instruction:") and "instruction" not in content.lower():
            suggestions.append("Structure: Prefix the main instruction with 'Instruction:' for better model adherence.")
            
        # 2. Redundancy Removal
        words = content.split()
        if len(words) > 50 and len(set(words)) / len(words) < 0.6:
            suggestions.append("Redundancy: Detected repetitive phrases. Consider consolidating content.")
            
        # 3. Clarity Optimization
        if "?" in content and not content.endswith("?"):
            suggestions.append("Clarity: Ensure questions are properly punctuated and positioned.")
            
        # 4. Token Efficiency (Simple heuristic)
        if len(content) > 1000:
            suggestions.append("Efficiency: Large prompt detected. Consider using {{context}} variable for bulk data.")

        # 5. Clarity - Directness
        if any(word in content.lower() for word in ["please", "kindly", "could you"]):
            suggestions.append("Directness: LLMs often perform better with direct instructions. Remove politeness markers like 'please' for better instruction adherence.")

        return {
            "original_content": content,
            "suggestions": suggestions,
            "optimized": self._apply_simple_optimizations(content)
        }

    def _apply_simple_optimizations(self, content: str) -> str:
        # Example of a simple automated optimization: removing double spaces and leading/trailing whitespace
        optimized = re.sub(r'\s+', ' ', content).strip()
        return optimized
