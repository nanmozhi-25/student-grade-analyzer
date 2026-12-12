"""
Student Grade Analyzer
----------------------
Enter marks for several students and subjects, then get a performance
report with total, average, grade, pass/fail status and class summary.
"""

try:
    import matplotlib.pyplot as plt
except ImportError:          # charts are optional
    plt = None

PASS_MARK = 40          # minimum marks needed in EVERY subject to pass
MAX_MARK = 100

# (minimum average, grade) checked from highest to lowest
GRADE_SCALE = [
    (90, "A+"),
    (80, "A"),
    (70, "B"),
    (60, "C"),
    (50, "D"),
    (40, "E"),
]


def read_positive_int(prompt, minimum=1):
    """Keep asking until the user enters an integer >= minimum."""
    while True:
        value = input(prompt).strip()
        if value.isdigit() and int(value) >= minimum:
            return int(value)
        print(f"  Please enter a whole number (at least {minimum}).")


def read_mark(subject):
    """Keep asking until a valid mark between 0 and MAX_MARK is entered."""
    while True:
        value = input(f"  Marks in {subject} (0-{MAX_MARK}): ").strip()
        try:
            mark = float(value)
        except ValueError:
            print("  Invalid input. Enter a number.")
            continue
        if 0 <= mark <= MAX_MARK:
            return mark
        print(f"  Marks must be between 0 and {MAX_MARK}.")


def calculate_total_and_average(marks):
    """marks: dict of subject -> mark. Returns (total, average)."""
    total = sum(marks.values())
    average = total / len(marks)
    return total, average


def get_grade(average):
    for minimum, grade in GRADE_SCALE:
        if average >= minimum:
            return grade
    return "F"


def get_status(marks):
    """Pass only if every subject is at or above PASS_MARK."""
    failed = [subject for subject, mark in marks.items() if mark < PASS_MARK]
    return ("FAIL", failed) if failed else ("PASS", [])


def collect_data():
    subjects = []
    subject_count = read_positive_int("Number of subjects: ")
    for i in range(1, subject_count + 1):
        name = input(f"Name of subject {i}: ").strip() or f"Subject {i}"
        subjects.append(name)

    students = {}
    student_count = read_positive_int("Number of students: ")
    for i in range(1, student_count + 1):
        name = input(f"\nName of student {i}: ").strip() or f"Student {i}"
        while name in students:
            name = input("  Name already used, enter a different name: ").strip()
        students[name] = {subject: read_mark(subject) for subject in subjects}
    return subjects, students


def analyze(students):
    """Build a result dictionary for every student."""
    results = {}
    for name, marks in students.items():
        total, average = calculate_total_and_average(marks)
        status, failed = get_status(marks)
        results[name] = {
            "marks": marks,
            "total": total,
            "average": average,
            "grade": get_grade(average),
            "status": status,
            "failed": failed,
        }
    return results


def print_student_report(name, result):
    print("\n" + "=" * 44)
    print(f"Report for: {name}")
    print("-" * 44)
    for subject, mark in result["marks"].items():
        flag = "" if mark >= PASS_MARK else "  <-- below pass mark"
        print(f"{subject:<20}{mark:>8.1f}{flag}")
    print("-" * 44)
    print(f"{'Total':<20}{result['total']:>8.1f}")
    print(f"{'Average':<20}{result['average']:>8.2f}")
    print(f"{'Grade':<20}{result['grade']:>8}")
    print(f"{'Status':<20}{result['status']:>8}")
    if result["failed"]:
        print("Needs improvement in:", ", ".join(result["failed"]))


def print_class_summary(subjects, results):
    print("\n" + "=" * 44)
    print("CLASS SUMMARY")
    print("=" * 44)

    passed = sum(1 for r in results.values() if r["status"] == "PASS")
    total_students = len(results)
    print(f"Students: {total_students} | Passed: {passed} | "
          f"Failed: {total_students - passed}")
    print(f"Pass percentage: {passed / total_students * 100:.1f}%")

    topper = max(results, key=lambda n: results[n]["average"])
    lowest = min(results, key=lambda n: results[n]["average"])
    print(f"Topper: {topper} ({results[topper]['average']:.2f})")
    print(f"Lowest: {lowest} ({results[lowest]['average']:.2f})")

    print("\nSubject-wise class average:")
    for subject in subjects:
        scores = [r["marks"][subject] for r in results.values()]
        print(f"  {subject:<20}{sum(scores) / len(scores):>8.2f}")

    grade_count = {}
    for r in results.values():
        grade_count[r["grade"]] = grade_count.get(r["grade"], 0) + 1
    print("\nGrade distribution:")
    for grade in [g for _, g in GRADE_SCALE] + ["F"]:
        if grade in grade_count:
            print(f"  {grade:<3}{'#' * grade_count[grade]} ({grade_count[grade]})")


def show_charts(subjects, results):
    """Draw 3 charts: student averages, subject averages, grade distribution."""
    if plt is None:
        print("\n(Charts skipped. Install matplotlib: pip install matplotlib)")
        return

    names = list(results.keys())
    averages = [results[n]["average"] for n in names]

    # Chart 1: average marks of each student
    plt.figure("Student Average Performance")
    plt.bar(names, averages, color="steelblue")
    plt.title("Student Average Performance")
    plt.xlabel("Students")
    plt.ylabel("Average Marks")
    plt.ylim(0, 100)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig("chart_student_average.png")

    # Chart 2: average marks of each subject
    subject_avgs = []
    for subject in subjects:
        scores = [r["marks"][subject] for r in results.values()]
        subject_avgs.append(sum(scores) / len(scores))
    plt.figure("Subject-wise Average Marks")
    plt.bar(subjects, subject_avgs, color="darkorange")
    plt.title("Subject-wise Average Marks")
    plt.xlabel("Subjects")
    plt.ylabel("Average Marks")
    plt.ylim(0, 100)
    plt.tight_layout()
    plt.savefig("chart_subject_average.png")

    # Chart 3: grade distribution
    grade_count = {}
    for r in results.values():
        grade_count[r["grade"]] = grade_count.get(r["grade"], 0) + 1
    plt.figure("Grade Distribution")
    plt.pie(list(grade_count.values()), labels=list(grade_count.keys()),
            autopct="%1.0f%%", startangle=90)
    plt.title("Grade Distribution")
    plt.savefig("chart_grade_distribution.png")

    print("\nCharts saved as PNG files in this folder.")
    plt.show()


def main():
    print("=== Student Grade Analyzer ===\n")
    subjects, students = collect_data()
    results = analyze(students)

    for name, result in results.items():
        print_student_report(name, result)
    print_class_summary(subjects, results)
    show_charts(subjects, results)


if __name__ == "__main__":
    main()
