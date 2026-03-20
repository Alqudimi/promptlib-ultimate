import re
from typing import Dict, Any, Optional, List
from jinja2 import Template, Environment, StrictUndefined, meta
from promptlib.core.models.prompt import Prompt

class ExecutionEngine:
    def __init__(self):
        self.env = Environment(undefined=StrictUndefined)

    def extract_variables(self, content: str) -> set:
        ast = self.env.parse(content)
        return meta.find_undeclared_variables(ast)

    def render(self, prompt: Prompt, variables: Optional[Dict[str, Any]] = None) -> str:
        # Merge default variables with provided ones
        merged_vars = {**prompt.variables, **(variables or {})}
        
        # Check for missing required variables
        required = self.extract_variables(prompt.content)
        missing = [v for v in required if v not in merged_vars]
        
        if missing:
            raise ValueError(f"Missing required variables: {', '.join(missing)}")
            
        template = self.env.from_string(prompt.content)
        return template.render(**merged_vars)

class OptimizationEngine:
    def lint(self, prompt: Prompt) -> List[str]:
        issues = []
        if len(prompt.content) < 10:
            issues.append("Prompt content is very short.")
        if not prompt.description:
            issues.append("Prompt description is missing.")
        if not prompt.tags:
            issues.append("No tags assigned to prompt.")
            
        # Check for balanced braces
        if prompt.content.count('{{') != prompt.content.count('}}'):
            issues.append("Imbalanced template braces '{{' or '}}'.")
            
        return issues

    def suggest_improvements(self, prompt: Prompt) -> List[str]:
        suggestions = []
        if "{{context}}" not in prompt.content:
            suggestions.append("Consider adding a {{context}} variable for better grounding.")
        if "instruction" not in prompt.content.lower():
            suggestions.append("Explicitly stating 'Instruction:' can improve model adherence.")
        return suggestions
