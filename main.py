from blockchain_logger import BlockchainLogger



import json
import time
import os
from colorama import Fore, Style, init

from problem_generator import ProblemGenerator
from solver import Solver
from judge import Judge
from database import RSIDatabase

init(autoreset=True)
# __init__ mein add karo:

# ── groq api key from .env─────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # .env se lo
# ──────────────────────────────────────────────────────────────────────────

GROQ_MODEL = "llama-3.3-70b-versatile"


def log(msg, color=Fore.WHITE):
    print(f"{color}{msg}{Style.RESET_ALL}")


class RSISystem:
    def __init__(self):
        if GROQ_API_KEY ==os.getenv('GROQ_API_KEY'):
            print("ERROR: GROQ_API_KEY set nahi ki. main.py mein line 10 pe apni key daalo.")
            exit(1)

        self.version = 1
        self.problems_per_cycle = 5

        log("Loading components...", Fore.CYAN)
        self.generator = ProblemGenerator(GROQ_API_KEY, GROQ_MODEL)
        self.solver     = Solver(GROQ_API_KEY, GROQ_MODEL)
        self.judge      = Judge(GROQ_API_KEY, GROQ_MODEL)

        os.makedirs("data", exist_ok=True)
        self.db = RSIDatabase("data/rsi.db")
        log("All components ready.\n", Fore.GREEN)

    def run_cycle(self):
        log(f"\n{'='*55}", Fore.CYAN)
        log(f"  VERSION {self.version} — STARTING CYCLE", Fore.CYAN)
        log(f"{'='*55}\n", Fore.CYAN)

        training_data      = []
        problems_attempted = 0

        for i in range(self.problems_per_cycle):
            log(f"[Problem {i+1}/{self.problems_per_cycle}]", Fore.YELLOW)

            # ── STEP 1: Generate ──────────────────────────────────────
            log("  Generating problem...", Fore.WHITE)
            problem = self.generator.generate()

            if not problem:
                log("  Could not generate valid problem. Skipping.", Fore.RED)
                continue

            problem_text = problem.get('problem', '')
            test_cases   = problem.get('test_cases', [])

            if not isinstance(problem_text, str):
                problem_text = str(problem_text)
            if not problem_text.strip():
                log("  Empty problem. Skipping.", Fore.RED)
                continue

            problems_attempted += 1
            display = problem_text[:95] + "..." if len(problem_text) > 95 else problem_text
            log(f"  Problem   : {display}", Fore.WHITE)
            log(f"  Tests     : {len(test_cases)}", Fore.WHITE)

            # ── STEP 2: Solve ─────────────────────────────────────────
            log("  Solving...", Fore.WHITE)
            solution = self.solver.solve(problem_text)

            # ── STEP 3: Objective verification ────────────────────────
            log("  Running test cases...", Fore.WHITE)
            pass_rate, results = self.judge.verify_code(solution, test_cases)
            passed_count = sum(1 for r in results if r['passed'])

            rate_color = Fore.GREEN if pass_rate >= 0.7 else (Fore.YELLOW if pass_rate > 0 else Fore.RED)
            log(f"  Result    : {passed_count}/{len(test_cases)} passed ({pass_rate*100:.0f}%)", rate_color)

            for r in results:
                if not r['passed']:
                    got = str(r.get('got', ''))[:60]
                    exp = str(r.get('expected', ''))[:60]
                    log(f"  First fail: got={got} | expected={exp}", Fore.RED)
                    break

            # ── STEP 4: AI quality judgment ───────────────────────────
            log("  AI judging...", Fore.WHITE)
            judgment = self.judge.ai_judge(problem_text, solution, pass_rate)
            score    = judgment.get('score', 5)
            reason   = judgment.get('reason', '')[:75]
            log(f"  Score     : {score}/10 — {reason}", Fore.WHITE)

            # ── STEP 5: Save if model struggled ──────────────────────
            is_training = pass_rate < 0.6 or score < 5

            if is_training:
                training_data.append({
                    "instruction": problem_text,
                    "input":       str(test_cases[0]['input']) if test_cases else "",
                    "output":      solution,
                    "pass_rate":   pass_rate,
                    "score":       score
                })
                log("  Status    : SAVED — model struggled here", Fore.MAGENTA)
            else:
                log("  Status    : SKIPPED — too easy for training", Fore.WHITE)

            self.db.save_problem(
                version      = self.version,
                problem_text = problem_text,
                test_cases   = test_cases,
                solution     = solution,
                pass_rate    = pass_rate,
                ai_score     = score,
                is_training  = is_training
            )

            log("", Fore.WHITE)
            time.sleep(0.5)   # small pause — respect Groq rate limits

        # ── Cycle Summary ─────────────────────────────────────────────
        stats = self.db.get_stats(self.version)
        log(f"\n{'='*55}", Fore.CYAN)
        log(f"  CYCLE {self.version} COMPLETE", Fore.CYAN)
        log(f"  Problems attempted  : {problems_attempted}", Fore.WHITE)
        log(f"  Avg pass rate       : {stats[1]*100:.1f}%", Fore.WHITE)
        log(f"  Training examples   : {len(training_data)}", Fore.MAGENTA)
        log(f"{'='*55}", Fore.CYAN)

        if training_data:
            self._export_training_data(training_data)
        else:
            log("\n  No training data this cycle.", Fore.YELLOW)
            log("  Model solved everything — problems may be too easy.", Fore.YELLOW)

        
        self.blockchain.log_record(
        version=self.version,
        problem=problem_text,
        solution=solution,
        pass_rate=pass_rate
)
        self.version += 1

    def _export_training_data(self, data):
        path = f"data/train_v{self.version}.json"
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        log(f"\n  Saved → {path}  ({len(data)} examples)", Fore.GREEN)
        log("  ─────────────────────────────────────", Fore.WHITE)
        log("  Next steps:", Fore.YELLOW)
        log(f"  1. Upload train_v{self.version}.json to Google Colab", Fore.YELLOW)
        log("  2. Run colab_train.ipynb", Fore.YELLOW)
        log(f"  3. Download adapter → place in adapters/v{self.version}/", Fore.YELLOW)
        log("  ─────────────────────────────────────", Fore.WHITE)

    def run(self, cycles=3):
        log("RSI SYSTEM — STARTING", Fore.GREEN)
        log(f"Model    : {GROQ_MODEL}", Fore.WHITE)
        log(f"Cycles   : {cycles}", Fore.WHITE)
        log(f"Problems : {self.problems_per_cycle} per cycle\n", Fore.WHITE)

        for cycle_num in range(cycles):
            self.run_cycle()
            if cycle_num < cycles - 1:
                log(f"\nCycle {self.version - 1} done.", Fore.GREEN)
                input(f"Press ENTER to start cycle {self.version}...\n")

        log("\nAll cycles complete!", Fore.GREEN)
        log("Training files saved in data/", Fore.WHITE)


if __name__ == "__main__":
    system = RSISystem()
    system.run(cycles=3)