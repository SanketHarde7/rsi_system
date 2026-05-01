import re
from groq import Groq


class Solver:
    def __init__(self, api_key: str, model="llama-3.3-70b-versatile"):
        self.client = Groq(api_key=api_key)
        self.model = model

    def solve(self, problem_statement):
        prompt = f"""Solve this Python problem.
Return ONLY a Python function named exactly 'solution'. No explanation, no markdown.

Problem: {problem_statement}

Example format:
def solution(n):
    # your code here
    return result"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=1000
            )
            raw = response.choices[0].message.content
            return self._extract_code(raw)
        except Exception as e:
            print(f"  Solver error: {e}")
            return "def solution(x):\n    return None"

    def _extract_code(self, text):
        # Try markdown code block first
        match = re.search(r'```python\n([\s\S]*?)```', text)
        if match:
            return match.group(1).strip()

        # Try bare code block
        match = re.search(r'```\n([\s\S]*?)```', text)
        if match:
            return match.group(1).strip()

        # Try to find def solution directly
        match = re.search(r'(def solution[\s\S]*?)(?:\n{2,}|\Z)', text)
        if match:
            return match.group(1).strip()

        return text.strip()
