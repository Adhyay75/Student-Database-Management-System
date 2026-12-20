"""Streamlit staff interface for the Student Database Management System."""

from datetime import date
from typing import Any, Dict, List, Tuple

import mysql.connector
import streamlit as st

from db import execute, fetch_all
from queries import (
    attendance_report,
    course_grade_summary,
    enrollment_report,
    grade_report,
    list_assessments,
    list_courses,
    list_enrollments,
    list_students,
    list_terms,
)


st.set_page_config(page_title="Student Database Management System", page_icon="🎓", layout="wide")


def _academic_filters() -> Tuple[int, int, str, str]:
    courses = list_courses()
    terms = list_terms()
    if not courses or not terms:
        st.info("Add at least one course and one academic term in Academic Setup to continue.")
        st.stop()
    cols = st.columns(2)
    with cols[0]:
        course_label = st.selectbox(
            "Course", courses,
            format_func=lambda row: "{} — {}".format(row["course_code"], row["course_name"]),
            key="filter_course",
        )
    with cols[1]:
        term_label = st.selectbox(
            "Academic term", terms,
            format_func=lambda row: row["term_name"],
            key="filter_term",
        )
    return (
        int(course_label["course_id"]),
        int(term_label["term_id"]),
        str(course_label["course_name"]),
        str(term_label["term_name"]),
    )


def page_overview() -> None:
    st.title("Student Database Management System")
    st.write("Manage student records, attendance, and grades from one local staff workspace.")
    counts = fetch_all(
        "SELECT (SELECT COUNT(*) FROM students) AS students, "
        "(SELECT COUNT(*) FROM courses) AS courses, "
        "(SELECT COUNT(*) FROM enrollments) AS enrollments, "
        "(SELECT COUNT(*) FROM attendance) AS attendance_records, "
        "(SELECT COUNT(*) FROM assessments) AS assessments"
    )[0]
    cols = st.columns(5)
    for col, (label, key) in zip(
        cols,
        [("Students", "students"), ("Courses", "courses"), ("Enrollments", "enrollments"),
         ("Attendance entries", "attendance_records"), ("Assessments", "assessments")],
    ):
        col.metric(label, counts[key])
    st.subheader("Quick start")
    st.markdown(
        "1. Add students in **Students**.\n"
        "2. Add courses and academic terms, then enroll students in **Academic Setup**.\n"
        "3. Record daily attendance and assessments in their respective sections.\n"
        "4. Use **Reports** to filter enrollment, attendance, and grade summaries."
    )


def page_students() -> None:
    st.title("Students")
    add_tab, edit_tab, view_tab = st.tabs(["Add student", "Edit student", "Student directory"])

    with add_tab:
        with st.form("add_student_form", clear_on_submit=True):
            student_number = st.text_input("Student number", max_chars=20).strip()
            first_name = st.text_input("First name", max_chars=80).strip()
            last_name = st.text_input("Last name", max_chars=80).strip()
            email = st.text_input("Email", max_chars=254).strip()
            birth_date = st.date_input("Date of birth (optional)", value=None, min_value=date(1900, 1, 1))
            submitted = st.form_submit_button("Add student", type="primary")
        if submitted:
            if not all((student_number, first_name, last_name, email)):
                st.error("Student number, name, and email are required.")
            elif "@" not in email:
                st.error("Enter a valid email address.")
            else:
                execute(
                    "INSERT INTO students (student_number, first_name, last_name, email, date_of_birth) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (student_number, first_name, last_name, email, birth_date),
                )
                st.success("Student added.")
                st.rerun()

    students = list_students()
    with edit_tab:
        if not students:
            st.info("No students have been added yet.")
        else:
            selected = st.selectbox(
                "Student to edit", students,
                format_func=lambda row: "{} — {} {}".format(
                    row["student_number"], row["first_name"], row["last_name"]
                ),
                key="edit_student",
            )
            with st.form("edit_student_form"):
                first_name = st.text_input("First name", value=selected["first_name"], max_chars=80).strip()
                last_name = st.text_input("Last name", value=selected["last_name"], max_chars=80).strip()
                email = st.text_input("Email", value=selected["email"], max_chars=254).strip()
                submitted = st.form_submit_button("Save changes", type="primary")
            if submitted:
                if not all((first_name, last_name, email)) or "@" not in email:
                    st.error("Enter a first name, last name, and valid email address.")
                else:
                    execute(
                        "UPDATE students SET first_name = %s, last_name = %s, email = %s WHERE student_id = %s",
                        (first_name, last_name, email, selected["student_id"]),
                    )
                    st.success("Student details updated.")
                    st.rerun()
    with view_tab:
        st.dataframe(students, use_container_width=True, hide_index=True)


def page_academic_setup() -> None:
    st.title("Academic Setup")
    course_tab, term_tab, enroll_tab, roster_tab = st.tabs(
        ["Add course", "Add term", "Enroll student", "Enrollment roster"]
    )
    with course_tab:
        with st.form("add_course_form", clear_on_submit=True):
            course_code = st.text_input("Course code", max_chars=20).strip().upper()
            course_name = st.text_input("Course name", max_chars=120).strip()
            description = st.text_area("Description", max_chars=500).strip()
            submitted = st.form_submit_button("Add course", type="primary")
        if submitted:
            if not course_code or not course_name:
                st.error("Course code and course name are required.")
            else:
                execute(
                    "INSERT INTO courses (course_code, course_name, description) VALUES (%s, %s, %s)",
                    (course_code, course_name, description or None),
                )
                st.success("Course added.")
                st.rerun()
    with term_tab:
        with st.form("add_term_form", clear_on_submit=True):
            term_name = st.text_input("Term name", max_chars=80).strip()
            start_date = st.date_input("Start date", value=date.today(), key="term_start")
            end_date = st.date_input("End date", value=date.today(), key="term_end")
            submitted = st.form_submit_button("Add term", type="primary")
        if submitted:
            if not term_name:
                st.error("Term name is required.")
            elif end_date < start_date:
                st.error("The end date must be on or after the start date.")
            else:
                execute(
                    "INSERT INTO academic_terms (term_name, start_date, end_date) VALUES (%s, %s, %s)",
                    (term_name, start_date, end_date),
                )
                st.success("Academic term added.")
                st.rerun()
    with enroll_tab:
        students, courses, terms = list_students(), list_courses(), list_terms()
        if not students or not courses or not terms:
            st.info("Add at least one student, course, and term before creating an enrollment.")
        else:
            with st.form("enrollment_form", clear_on_submit=True):
                student = st.selectbox(
                    "Student", students,
                    format_func=lambda row: "{} — {} {}".format(
                        row["student_number"], row["first_name"], row["last_name"]
                    ),
                )
                course = st.selectbox(
                    "Course", courses,
                    format_func=lambda row: "{} — {}".format(row["course_code"], row["course_name"]),
                )
                term = st.selectbox("Term", terms, format_func=lambda row: row["term_name"])
                enrolled_on = st.date_input("Enrollment date", value=date.today())
                submitted = st.form_submit_button("Enroll student", type="primary")
            if submitted:
                execute(
                    "INSERT INTO enrollments (student_id, course_id, term_id, enrolled_on) "
                    "VALUES (%s, %s, %s, %s)",
                    (student["student_id"], course["course_id"], term["term_id"], enrolled_on),
                )
                st.success("Enrollment added.")
                st.rerun()
    with roster_tab:
        course_id, term_id, _, _ = _academic_filters()
        st.dataframe(enrollment_report(course_id, term_id), use_container_width=True, hide_index=True)


def page_attendance() -> None:
    st.title("Attendance")
    course_id, term_id, course_name, term_name = _academic_filters()
    enrollments = list_enrollments(course_id, term_id)
    if not enrollments:
        st.info("There are no enrollments for this course and term.")
        return
    with st.form("attendance_form", clear_on_submit=True):
        enrollment = st.selectbox(
            "Student", enrollments,
            format_func=lambda row: "{} — {} {}".format(
                row["student_number"], row["first_name"], row["last_name"]
            ),
        )
        attendance_date = st.date_input("Attendance date", value=date.today())
        status = st.selectbox("Status", ["Present", "Absent", "Late", "Excused"])
        notes = st.text_input("Notes (optional)", max_chars=500).strip()
        submitted = st.form_submit_button("Save attendance", type="primary")
    if submitted:
        execute(
            "INSERT INTO attendance (enrollment_id, attendance_date, status, notes) "
            "VALUES (%s, %s, %s, %s) ON DUPLICATE KEY UPDATE status = VALUES(status), notes = VALUES(notes)",
            (enrollment["enrollment_id"], attendance_date, status, notes or None),
        )
        st.success("Attendance saved. An existing entry for that date was updated.")
        st.rerun()
    st.caption("{} · {}".format(course_name, term_name))


def page_grades() -> None:
    st.title("Grades and Assessments")
    course_id, term_id, course_name, term_name = _academic_filters()
    assessment_tab, score_tab = st.tabs(["Assessments", "Record scores"])
    with assessment_tab:
        with st.form("assessment_form", clear_on_submit=True):
            assessment_name = st.text_input("Assessment name", max_chars=120).strip()
            assessment_date = st.date_input("Assessment date", value=date.today())
            points_possible = st.number_input("Points possible", min_value=0.01, value=100.0, step=1.0)
            submitted = st.form_submit_button("Add assessment", type="primary")
        if submitted:
            if not assessment_name:
                st.error("Assessment name is required.")
            else:
                execute(
                    "INSERT INTO assessments (course_id, term_id, assessment_name, assessment_date, points_possible) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (course_id, term_id, assessment_name, assessment_date, points_possible),
                )
                st.success("Assessment added.")
                st.rerun()
        st.dataframe(list_assessments(course_id, term_id), use_container_width=True, hide_index=True)
    with score_tab:
        assessments = list_assessments(course_id, term_id)
        enrollments = list_enrollments(course_id, term_id)
        if not assessments or not enrollments:
            st.info("Add an assessment and enroll students in this course and term before recording scores.")
        else:
            with st.form("score_form", clear_on_submit=True):
                assessment = st.selectbox(
                    "Assessment", assessments,
                    format_func=lambda row: "{} ({} points)".format(
                        row["assessment_name"], row["points_possible"]
                    ),
                )
                enrollment = st.selectbox(
                    "Student", enrollments,
                    format_func=lambda row: "{} — {} {}".format(
                        row["student_number"], row["first_name"], row["last_name"]
                    ),
                )
                points_earned = st.number_input(
                    "Points earned", min_value=0.0,
                    max_value=float(assessment["points_possible"]), value=0.0, step=0.5,
                )
                submitted = st.form_submit_button("Save score", type="primary")
            if submitted:
                execute(
                    "INSERT INTO assessment_scores "
                    "(assessment_id, enrollment_id, course_id, term_id, points_earned) "
                    "VALUES (%s, %s, %s, %s, %s) "
                    "ON DUPLICATE KEY UPDATE points_earned = VALUES(points_earned)",
                    (assessment["assessment_id"], enrollment["enrollment_id"], course_id, term_id, points_earned),
                )
                st.success("Score saved. An existing score was updated.")
                st.rerun()
    st.caption("{} · {}".format(course_name, term_name))


def page_reports() -> None:
    st.title("Reports")
    course_id, term_id, course_name, term_name = _academic_filters()
    summary = course_grade_summary(course_id, term_id)
    if summary:
        st.subheader("Course summary")
        st.dataframe(summary, use_container_width=True, hide_index=True)
    enrollment_tab, attendance_tab, grades_tab = st.tabs(
        ["Enrollment", "Attendance", "Grades"]
    )
    with enrollment_tab:
        st.subheader("Enrollment by course and term")
        st.dataframe(enrollment_report(course_id, term_id), use_container_width=True, hide_index=True)
    with attendance_tab:
        st.subheader("Attendance rate")
        start, end = st.columns(2)
        with start:
            start_date = st.date_input("From", value=date.today().replace(month=1, day=1), key="attendance_from")
        with end:
            end_date = st.date_input("To", value=date.today(), key="attendance_to")
        if start_date > end_date:
            st.error("The start date must be on or before the end date.")
        else:
            st.dataframe(
                attendance_report(course_id, term_id, start_date, end_date),
                use_container_width=True, hide_index=True,
            )
    with grades_tab:
        st.subheader("Student grade summaries")
        st.caption("Grade percentage = total points earned ÷ total points possible × 100.")
        st.dataframe(grade_report(course_id, term_id), use_container_width=True, hide_index=True)
    st.caption("Selected: {} · {}".format(course_name, term_name))


PAGES = {
    "Overview": page_overview,
    "Students": page_students,
    "Academic Setup": page_academic_setup,
    "Attendance": page_attendance,
    "Grades": page_grades,
    "Reports": page_reports,
}


def main() -> None:
    st.sidebar.title("Student Records")
    page = st.sidebar.radio("Workspace", list(PAGES.keys()))
    try:
        PAGES[page]()
    except (mysql.connector.Error, RuntimeError) as exc:
        st.error("Could not complete the database request. Check your MySQL connection and input values.")
        st.caption(str(exc))


if __name__ == "__main__":
    main()
