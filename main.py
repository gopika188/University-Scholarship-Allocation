# University Scholarship Allocation System


def evaluate_applicant(student, criteria):
    """Check whether a student satisfies all eligibility criteria."""
    subjects = student["subjects"]
    total_marks = sum(subjects.values())
    max_marks = len(subjects) * 100
    aggregate_pct = (total_marks / max_marks) * 100

    min_subject_score = min(subjects.values())
    reasons = []

    if aggregate_pct < criteria["min_aggregate_pct"]:
        reasons.append(f"Aggregate {aggregate_pct:.2f}% < {criteria['min_aggregate_pct']}%")

    if min_subject_score < criteria["min_subject_score"]:
        reasons.append(f"Lowest subject score {min_subject_score} < {criteria['min_subject_score']}")

    if student["attendance_pct"] < criteria["min_attendance_pct"]:
        reasons.append(f"Attendance {student['attendance_pct']:.2f}% < {criteria['min_attendance_pct']}%")

    if student["annual_income"] > criteria["max_annual_income"]:
        reasons.append(f"Income Rs.{student['annual_income']} > Rs.{criteria['max_annual_income']}")

    is_eligible = len(reasons) == 0
    return {
        "student_id": student["student_id"],
        "name": student["name"],
        "aggregate_pct": round(aggregate_pct, 2),
        "attendance_pct": round(student["attendance_pct"], 2),
        "annual_income": student["annual_income"],
        "eligible": is_eligible,
        "reasons": reasons,
    }


def allocate_scholarships(applicants, criteria, total_scholarships):
    """Evaluate applicants, rank eligible ones with tie-breakers, and allocate seats."""
    evaluated = [evaluate_applicant(student, criteria) for student in applicants]

    eligible_students = [record for record in evaluated if record["eligible"]]
    ineligible_students = [record for record in evaluated if not record["eligible"]]

    # Sort eligible students:
    # 1. Higher aggregate_pct -> negative for descending
    # 2. Lower annual_income -> positive for ascending
    # 3. Higher attendance_pct -> negative for descending
    # 4. Earlier student_id -> ascending
    eligible_students.sort(
        key=lambda r: (
            -r["aggregate_pct"],
            r["annual_income"],
            -r["attendance_pct"],
            r["student_id"],
        )
    )

    ranked_list = []
    for index, student in enumerate(eligible_students, start=1):
        entry = dict(student)
        entry["rank"] = index
        entry["awarded"] = index <= total_scholarships
        ranked_list.append(entry)

    return ranked_list, ineligible_students


def display_results(ranked_list, ineligible_students, total_scholarships):
    """Print ranked eligible students and ineligible applicants."""
    print("=" * 78)
    print(f"SCHOLARSHIP ALLOCATION RESULTS (Total Scholarships Available: {total_scholarships})")
    print("=" * 78)

    if not ranked_list:
        print("No students met all eligibility criteria.")
    else:
        print(f"{'Rank':<5} {'ID':<8} {'Name':<18} {'Agg %':<8} {'Income (Rs.)':<14} {'Att %':<8} {'Status'}")
        print("-" * 78)
        for item in ranked_list:
            status = "AWARDED" if item["awarded"] else "Waitlisted"
            print(
                f"{item['rank']:<5} "
                f"{item['student_id']:<8} "
                f"{item['name']:<18} "
                f"{item['aggregate_pct']:<8.2f} "
                f"{item['annual_income']:<14} "
                f"{item['attendance_pct']:<8.2f} "
                f"{status}"
            )

    print("\n" + "=" * 78)
    print("INELIGIBLE APPLICANTS")
    print("=" * 78)
    if not ineligible_students:
        print("None")
    else:
        for item in ineligible_students:
            reason_text = "; ".join(item["reasons"])
            print(f"- {item['student_id']} ({item['name']}): {reason_text}")


if __name__ == "__main__":
    criteria = {
        "min_aggregate_pct": 75.0,
        "min_subject_score": 60,
        "min_attendance_pct": 75.0,
        "max_annual_income": 300000,
    }

    applicants = [
        {
            "student_id": "STU101",
            "name": "Ananya Rao",
            "subjects": {"Math": 88, "Physics": 84, "Programming": 90, "Electronics": 82},
            "attendance_pct": 89.0,
            "annual_income": 220000,
        },
        {
            "student_id": "STU102",
            "name": "Karthik Nair",
            "subjects": {"Math": 92, "Physics": 80, "Programming": 86, "Electronics": 86},
            "attendance_pct": 91.5,
            "annual_income": 220000,  # Tied on aggregate (86.0%) and income with STU101; higher attendance
        },
        {
            "student_id": "STU103",
            "name": "Meera Krishnan",
            "subjects": {"Math": 95, "Physics": 55, "Programming": 94, "Electronics": 90},
            "attendance_pct": 95.0,
            "annual_income": 150000,  # Fails subject minimum (55 < 60)
        },
        {
            "student_id": "STU104",
            "name": "Rohan Kulkarni",
            "subjects": {"Math": 85, "Physics": 86, "Programming": 87, "Electronics": 86},
            "attendance_pct": 85.0,
            "annual_income": 180000,  # Tied on aggregate (86.0%) with STU101/STU102; lower income wins
        },
        {
            "student_id": "STU105",
            "name": "Priya Verma",
            "subjects": {"Math": 90, "Physics": 88, "Programming": 92, "Electronics": 89},
            "attendance_pct": 72.0,
            "annual_income": 120000,  # Fails attendance (72.0% < 75.0%)
        },
        {
            "student_id": "STU106",
            "name": "Vikram Joshi",
            "subjects": {"Math": 80, "Physics": 78, "Programming": 82, "Electronics": 80},
            "attendance_pct": 88.0,
            "annual_income": 450000,  # Fails income limit (450000 > 300000)
        },
    ]

    scholarships_available = 2
    ranked, ineligible = allocate_scholarships(applicants, criteria, scholarships_available)
    display_results(ranked, ineligible, scholarships_available)
