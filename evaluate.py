
import json
import re
from pathlib import Path

from assistant import answer


ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "data" / "evaluation_qa.json"


def normalize_fact(value):
    return re.sub(r"[,₹\s]", "", str(value).lower())


def main():
    questions = json.loads(DATASET.read_text(encoding="utf-8"))

    total = len(questions)
    covered_questions = 0
    uncovered_questions = 0
    correct_facts = 0
    correct_sections = 0
    uncovered_correct = 0

    print(f"\nEvaluating {total} questions\n")

    for item in questions:
        question = item["question"]
        expected_section = item["section"]
        result = answer(question)

        answer_text = result["answer"].lower()
        actual_section = result["section"]

        if expected_section is None:
            uncovered_questions += 1

            if actual_section is None and "please ask hr" in answer_text:
                uncovered_correct += 1
                status = "PASS"
            else:
                status = "FAIL"

            print(f"[{status}] {question}")
            print("       Expected: HR fallback")
            print(f"       Actual:   {actual_section}")
            print(f"       Answer:   {result['answer']}\n")
            continue

        covered_questions += 1

        correct_fact = all(
            normalize_fact(value) in normalize_fact(answer_text)
            for value in item["must_include"]
        )

        correct_section = (
            actual_section is not None
            and actual_section.startswith(expected_section)
        )

        if correct_fact:
            correct_facts += 1

        if correct_section:
            correct_sections += 1

        status = "PASS" if correct_fact and correct_section else "FAIL"

        print(f"[{status}] {question}")
        print(f"       Expected: {expected_section}")
        print(f"       Actual:   {actual_section}")
        print(f"       Answer:   {result['answer']}\n")

    print("=" * 50)
    print("EVALUATION RESULTS")
    print("=" * 50)
    print(f"Total questions: {total}")
    print(f"Covered questions: {covered_questions}")
    print(f"Uncovered questions: {uncovered_questions}")
    print(f"Right facts: {correct_facts}/{covered_questions}")
    print(f"Right sections: {correct_sections}/{covered_questions}")
    print(
        f"Uncovered correctly sent to HR: "
        f"{uncovered_correct}/{uncovered_questions}"
    )


if __name__ == "__main__":
    main()
