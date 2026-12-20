"""Reusable reporting and form queries used by the Streamlit interface."""

from datetime import date
from typing import Any, Dict, List

from db import fetch_all


def list_students() -> List[Dict[str, Any]]:
    return fetch_all(
        "SELECT student_id, student_number, first_name, last_name, email, date_of_birth "
        "FROM students ORDER BY last_name, first_name"
    )


def list_courses() -> List[Dict[str, Any]]:
    return fetch_all("SELECT course_id, course_code, course_name FROM courses ORDER BY course_code")


def list_terms() -> List[Dict[str, Any]]:
    return fetch_all(
        "SELECT term_id, term_name, start_date, end_date FROM academic_terms "
        "ORDER BY start_date DESC"
    )


def list_enrollments(course_id: int, term_id: int) -> List[Dict[str, Any]]:
    return fetch_all(
        "SELECT e.enrollment_id, e.student_id, e.course_id, e.term_id, "
        "s.student_number, s.first_name, s.last_name "
        "FROM enrollments e JOIN students s ON s.student_id = e.student_id "
        "WHERE e.course_id = %s AND e.term_id = %s "
        "ORDER BY s.last_name, s.first_name",
        (course_id, term_id),
    )


def list_assessments(course_id: int, term_id: int) -> List[Dict[str, Any]]:
    return fetch_all(
        "SELECT assessment_id, course_id, term_id, assessment_name, assessment_date, points_possible "
        "FROM assessments WHERE course_id = %s AND term_id = %s "
        "ORDER BY assessment_date, assessment_name",
        (course_id, term_id),
    )


def enrollment_report(course_id: int, term_id: int) -> List[Dict[str, Any]]:
    return fetch_all(
        "SELECT c.course_code, c.course_name, t.term_name, s.student_number, "
        "s.first_name, s.last_name, e.enrolled_on "
        "FROM enrollments e JOIN students s ON s.student_id = e.student_id "
        "JOIN courses c ON c.course_id = e.course_id "
        "JOIN academic_terms t ON t.term_id = e.term_id "
        "WHERE e.course_id = %s AND e.term_id = %s "
        "ORDER BY s.last_name, s.first_name",
        (course_id, term_id),
    )


def attendance_report(
    course_id: int, term_id: int, start_date: date, end_date: date
) -> List[Dict[str, Any]]:
    return fetch_all(
        "SELECT s.student_number, CONCAT(s.first_name, ' ', s.last_name) AS student_name, "
        "COUNT(a.attendance_id) AS recorded_sessions, "
        "COALESCE(SUM(a.status IN ('Present', 'Late')), 0) AS attended_sessions, "
        "ROUND(100.0 * SUM(a.status IN ('Present', 'Late')) / "
        "NULLIF(COUNT(a.attendance_id), 0), 1) AS attendance_rate_pct "
        "FROM enrollments e JOIN students s ON s.student_id = e.student_id "
        "LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id "
        "AND a.attendance_date BETWEEN %s AND %s "
        "WHERE e.course_id = %s AND e.term_id = %s "
        "GROUP BY s.student_id, s.student_number, s.first_name, s.last_name "
        "ORDER BY attendance_rate_pct, s.last_name, s.first_name",
        (start_date, end_date, course_id, term_id),
    )


def grade_report(course_id: int, term_id: int) -> List[Dict[str, Any]]:
    return fetch_all(
        "SELECT s.student_number, CONCAT(s.first_name, ' ', s.last_name) AS student_name, "
        "COUNT(sc.score_id) AS scored_assessments, "
        "COALESCE(SUM(sc.points_earned), 0) AS points_earned, "
        "COALESCE(SUM(a.points_possible), 0) AS points_possible, "
        "ROUND(100.0 * SUM(sc.points_earned) / NULLIF(SUM(a.points_possible), 0), 1) AS grade_pct "
        "FROM enrollments e JOIN students s ON s.student_id = e.student_id "
        "LEFT JOIN assessment_scores sc ON sc.enrollment_id = e.enrollment_id "
        "LEFT JOIN assessments a ON a.assessment_id = sc.assessment_id "
        "WHERE e.course_id = %s AND e.term_id = %s "
        "GROUP BY s.student_id, s.student_number, s.first_name, s.last_name "
        "ORDER BY grade_pct DESC, s.last_name, s.first_name",
        (course_id, term_id),
    )


def course_grade_summary(course_id: int, term_id: int) -> List[Dict[str, Any]]:
    return fetch_all(
        "SELECT c.course_code, c.course_name, t.term_name, COUNT(DISTINCT e.student_id) AS students, "
        "COUNT(DISTINCT sc.score_id) AS scored_assessments, "
        "ROUND(100.0 * SUM(sc.points_earned) / NULLIF(SUM(a.points_possible), 0), 1) AS average_grade_pct "
        "FROM courses c JOIN academic_terms t ON t.term_id = %s "
        "LEFT JOIN enrollments e ON e.course_id = c.course_id AND e.term_id = t.term_id "
        "LEFT JOIN assessment_scores sc ON sc.enrollment_id = e.enrollment_id "
        "LEFT JOIN assessments a ON a.assessment_id = sc.assessment_id "
        "WHERE c.course_id = %s GROUP BY c.course_id, c.course_code, c.course_name, t.term_name",
        (term_id, course_id),
    )
