"""GSU Smart Campus Scheduler. Run `python main.py` (menu) or `python main.py --all`."""
import argparse
import sys
from pathlib import Path
from scheduler import m1_prereq, m2_logic, m3_exam, m4_route, m5_counting


def run(choice, data):
    if choice == "1":
        for name in ("a1_prerequisites.csv", "a2_cycle_test.csv"):
            print(f"\n--- {name} ---")
            m1_prereq.report(data / name)
    elif choice == "2":
        m2_logic.report(data / "a3_rules.csv")
    elif choice == "3":
        m3_exam.report(data / "a4_enrollments.csv")
    elif choice == "4":
        m4_route.report(data / "a5_campus_map.csv")
    elif choice == "5":
        m5_counting.report(data / "a6_counting.csv")


def safe_run(choice, data):
    """Report bad or missing files as a message instead of crashing."""
    try:
        run(choice, data)
    except (OSError, ValueError) as e:
        print("Error:", e)


def custom_route(data):
    try:
        graph = m4_route.load(data / "a5_campus_map.csv")
        print("Locations:", ", ".join(sorted(graph)))
        m4_route.show_path(graph, input("From: ").strip(), input("To: ").strip())
    except (OSError, ValueError) as e:
        print("Error:", e)


def main():
    # Allow logic symbols to print on Windows consoles.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="GSU Smart Campus Scheduler")
    parser.add_argument("--data", default=Path(__file__).parent / "data", type=Path)
    parser.add_argument("--all", action="store_true", help="run every module once")
    args = parser.parse_args()
    if args.all:
        for choice in "12345":
            print(f"\n{'=' * 20} MODULE {choice} {'=' * 20}")
            safe_run(choice, args.data)
        return
    while True:
        print("\n1 Prerequisites  2 Logic rules  3 Exam schedule  4 Campus routes"
              "\n5 Counting (CSV)  6 Counting (type inputs)  7 Route (choose places)  0 Exit")
        try:
            choice = input("Choose: ").strip()
            if choice == "0":
                break
            if choice == "6":
                m5_counting.interactive()
            elif choice == "7":
                custom_route(args.data)
            elif choice in set("12345"):
                safe_run(choice, args.data)
            else:
                print("Invalid choice.")
        except (EOFError, KeyboardInterrupt):
            break


if __name__ == "__main__":
    main()
