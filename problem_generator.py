import json
import re
import random
from groq import Groq

DOMAINS = [
    {
        "name": "string manipulation",
        "example_problem": "Write a function solution(s) that returns the longest substring without repeating characters.",
        "example_input": '"abcabcbb"',
        "example_output": '"abc"'
    },
    {
        "name": "list operations",
        "example_problem": "Write a function solution(nums) that returns the second largest number in a list.",
        "example_input": "[3, 1, 4, 1, 5, 9]",
        "example_output": "5"
    },
    {
        "name": "math and number theory",
        "example_problem": "Write a function solution(n) that returns the sum of all prime numbers up to n.",
        "example_input": "10",
        "example_output": "17"
    },
    {
        "name": "dictionary and counting",
        "example_problem": "Write a function solution(s) that returns the first non-repeating character in a string.",
        "example_input": '"leetcode"',
        "example_output": '"l"'
    },
    {
        "name": "pattern and matrix",
        "example_problem": "Write a function solution(matrix) that rotates a 2D list 90 degrees clockwise.",
        "example_input": "[[1,2],[3,4]]",
        "example_output": "[[3,1],[4,2]]"
    },
    {
        "name": "recursion and backtracking",
        "example_problem": "Write a function solution(n) that returns all valid combinations of n pairs of parentheses.",
        "example_input": "2",
        "example_output": '["(())", "()()"]'
    },
    {
        "name": "sorting and searching",
        "example_problem": "Write a function solution(nums, target) that returns index of target using binary search, -1 if not found.",
        "example_input": "[1, 3, 5, 7, 9], 5",
        "example_output": "2"
    },
    {
        "name": "stack and queue logic",
        "example_problem": "Write a function solution(s) that returns True if the brackets in string s are balanced.",
        "example_input": '"({[]})"',
        "example_output": "True"
    },
    {
        "name": "two pointer problems",
        "example_problem": "Write a function solution(nums) that returns the maximum sum of a contiguous subarray.",
        "example_input": "[-2, 1, -3, 4, -1, 2, 1, -5, 4]",
        "example_output": "6"
    },
    {
        "name": "greedy algorithms",
        "example_problem": "Write a function solution(coins, amount) that returns the minimum number of coins to make the amount.",
        "example_input": "[1, 5, 10, 25], 36",
        "example_output": "3"
    }
]


class ProblemGenerator:
    def __init__(self, api_key: str, model="llama-3.3-70b-versatile"):
        self.client = Groq(api_key=api_key)
        self.model = model
        self.last_domains_used = []

    def generate(self, attempt=0):
        if attempt > 4:
            return None

        # Pick domain — avoid last 3 to force variety
        available = [d for d in DOMAINS if d["name"] not in self.last_domains_used]
        if not available:
            available = DOMAINS
            self.last_domains_used = []

        domain = random.choice(available)
        self.last_domains_used.append(domain["name"])
        if len(self.last_domains_used) > 3:
            self.last_domains_used.pop(0)

        prompt = f"""Generate ONE Python coding problem from this exact domain: {domain["name"]}

Use this only as a style reference — make a DIFFERENT problem:
Style example: {domain["example_problem"]}

Return ONLY valid JSON in exactly this format — no explanation, no markdown, nothing else:

{{
  "problem": "Write a function solution(...) that ...",
  "test_cases": [
    {{"input": {domain["example_input"]}, "output": {domain["example_output"]}}},
    {{"input": {domain["example_input"]}, "output": {domain["example_output"]}}},
    {{"input": {domain["example_input"]}, "output": {domain["example_output"]}}}
  ],
  "difficulty_reason": "why this is challenging"
}}

STRICT RULES:
- function name must be exactly: solution
- inputs: simple types only (int, str, list of ints, list of strings)
- outputs: simple types only (int, str, bool, list)
- test case outputs must be 100 percent mathematically correct
- exactly 3 test cases, all with different inputs
- DO NOT generate Fibonacci problems
- DO NOT generate factorial problems
- domain must be: {domain["name"]} only
- problems must be HARD — model should struggle to solve them
- use complex algorithms: dynamic programming, graph traversal, advanced recursion
- avoid simple loops or basic conditions — minimum medium-hard leetcode level
- DO NOT generate easy problems like counting, sum, or basic searching
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=800
            )
            raw = response.choices[0].message.content
            result = self._parse(raw)
            if result:
                return result
            return self.generate(attempt + 1)
        except Exception as e:
            print(f"  Generator error: {e}")
            return None

    def _parse(self, text):
        try:
            text = re.sub(r'```json|```python|```', '', text).strip()
            start = text.find('{')
            end = text.rfind('}')
            if start == -1 or end == -1:
                return None

            data = json.loads(text[start:end+1])

            if 'problem' not in data or 'test_cases' not in data:
                return None

            if not isinstance(data['problem'], str):
                if isinstance(data['problem'], dict):
                    values = list(data['problem'].values())
                    data['problem'] = str(values[0]) if values else ""
                else:
                    data['problem'] = str(data['problem'])

            if not data['problem'].strip():
                return None

            if not isinstance(data['test_cases'], list):
                return None

            valid_tests = [
                tc for tc in data['test_cases']
                if isinstance(tc, dict) and 'input' in tc and 'output' in tc
            ]

            if len(valid_tests) == 0:
                return None

            data['test_cases'] = valid_tests
            return data

        except Exception:
            return None
