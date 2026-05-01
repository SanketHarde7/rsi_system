import sys
import subprocess
import re
import json
import tempfile
import os
from groq import Groq


class Judge:
    def __init__(self, api_key: str, model="llama-3.3-70b-versatile"):
        self.client = Groq(api_key=api_key)
        self.model = model

    def verify_code(self, solution_code, test_cases):
        if not test_cases:
            return 0.0, []

        passed = 0
        results = []
        for tc in test_cases:
            result = self._run_test(solution_code, tc['input'], tc['output'])
            results.append(result)
            if result['passed']:
                passed += 1

        pass_rate = passed / len(test_cases)
        return pass_rate, results

    def _run_test(self, code, input_val, expected_output):
        # Build the test script string
        test_script = f"""# -*- coding: utf-8 -*-
{code}

input_val = {repr(input_val)}

try:
    # If input is list, try unpacked first then single
    if isinstance(input_val, list):
        try:
            # Try unpacking: solution(*[3, 2]) -> solution(3, 2)
            result = solution(*input_val)
        except TypeError:
            # Fallback: solution([3, 2])
            result = solution(input_val)
    else:
        result = solution(input_val)
        
    print(repr(result))
except Exception as e:
    print(f"ERROR: {{e}}")
"""
        try:
            with tempfile.NamedTemporaryFile(
                mode='w',
                suffix='.py',
                delete=False,
                encoding='utf-8'
            ) as f:
                f.write(test_script)
                tmp_path = f.name

            proc = subprocess.run(
                [sys.executable, tmp_path],
                capture_output=True,
                text=True,
                timeout=5,
                encoding='utf-8',
                errors='replace'
            )
            os.unlink(tmp_path)

            output = proc.stdout.strip()
            expected = repr(expected_output)

            # Show debug info
            print(f"\n    [DEBUG] input    : {repr(input_val)}")
            print(f"    [DEBUG] got      : {output[:80]}")
            print(f"    [DEBUG] expected : {expected[:80]}")
            if proc.stderr:
                print(f"    [DEBUG] stderr   : {proc.stderr[:80]}")

            passed = (output == expected or output == str(expected_output))
            return {"passed": passed, "got": output, "expected": expected}

        except subprocess.TimeoutExpired:
            return {"passed": False, "got": "TIMEOUT", "expected": repr(expected_output)}
        except Exception as e:
            return {"passed": False, "got": f"RUNNER_ERROR: {e}", "expected": repr(expected_output)}

    def ai_judge(self, problem, solution_code, pass_rate):
        prompt = f"""Rate this Python solution from 1 to 10.
Return ONLY valid JSON — no extra text, no markdown.

Problem: {problem}

Code:
{solution_code}

Pass rate on test cases: {pass_rate * 100:.0f}%

Return exactly this format:
{{"score": 7, "reason": "correct but inefficient", "is_genuinely_hard": true}}

Score guide:
1-3 = wrong or broken
4-6 = partially correct
7-8 = correct, room for improvement
9-10 = optimal"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=200
            )
            text = response.choices[0].message.content
            text = re.sub(r'```json|```', '', text).strip()
            start = text.find('{')
            end = text.rfind('}')
            if start != -1 and end != -1:
                return json.loads(text[start:end+1])
        except Exception as e:
            print(f"  Judge error: {e}")

        return {"score": 5, "reason": "could not parse judgment", "is_genuinely_hard": True}