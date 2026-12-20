"""Integration checks for MySQL constraints; see README for setup."""

import uuid

import mysql.connector
import pytest

from db import connection


def _must_reject(cursor, sql, params):
    with pytest.raises(mysql.connector.IntegrityError):
        cursor.execute(sql, params)


def test_foreign_keys_and_unique_constraints_reject_invalid_records():
    suffix = uuid.uuid4().hex[:10]
    with connection() as conn:
        cursor = conn.cursor()
        conn.start_transaction()
        try:
            cursor.execute(
                "INSERT INTO students (student_number, first_name, last_name, email) "
                "VALUES (%s, 'Test', 'Student', %s)",
                ("T" + suffix, "test-" + suffix + "@example.test"),
            )
            student_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO courses (course_code, course_name) VALUES (%s, 'Integrity Test')",
                ("T-" + suffix,),
            )
            course_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO academic_terms (term_name, start_date, end_date) "
                "VALUES (%s, '2026-01-01', '2026-06-30')",
                ("Test " + suffix,),
            )
            term_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO enrollments (student_id, course_id, term_id, enrolled_on) "
                "VALUES (%s, %s, %s, '2026-01-01')",
                (student_id, course_id, term_id),
            )
            enrollment_id = cursor.lastrowid

            _must_reject(
                cursor,
                "INSERT INTO enrollments (student_id, course_id, term_id, enrolled_on) "
                "VALUES (%s, %s, %s, '2026-01-01')",
                (student_id, course_id, term_id),
            )
            _must_reject(
                cursor,
                "INSERT INTO enrollments (student_id, course_id, term_id, enrolled_on) "
                "VALUES (4294967295, %s, %s, '2026-01-01')",
                (course_id, term_id),
            )

            cursor.execute(
                "INSERT INTO attendance (enrollment_id, attendance_date, status) "
                "VALUES (%s, '2026-02-01', 'Present')",
                (enrollment_id,),
            )
            _must_reject(
                cursor,
                "INSERT INTO attendance (enrollment_id, attendance_date, status) "
                "VALUES (%s, '2026-02-01', 'Absent')",
                (enrollment_id,),
            )
            _must_reject(
                cursor,
                "INSERT INTO attendance (enrollment_id, attendance_date, status) "
                "VALUES (4294967295, '2026-02-02', 'Present')",
                (),
            )

            cursor.execute(
                "INSERT INTO assessments (course_id, term_id, assessment_name, assessment_date, points_possible) "
                "VALUES (%s, %s, 'Test Assessment', '2026-03-01', 10)",
                (course_id, term_id),
            )
            assessment_id = cursor.lastrowid
            score = (assessment_id, enrollment_id, course_id, term_id, 8)
            cursor.execute(
                "INSERT INTO assessment_scores "
                "(assessment_id, enrollment_id, course_id, term_id, points_earned) "
                "VALUES (%s, %s, %s, %s, %s)",
                score,
            )
            _must_reject(
                cursor,
                "INSERT INTO assessment_scores "
                "(assessment_id, enrollment_id, course_id, term_id, points_earned) "
                "VALUES (%s, %s, %s, %s, %s)",
                score,
            )
            _must_reject(
                cursor,
                "INSERT INTO assessment_scores "
                "(assessment_id, enrollment_id, course_id, term_id, points_earned) "
                "VALUES (4294967295, %s, %s, %s, %s)",
                (enrollment_id, course_id, term_id, 8),
            )
        finally:
            conn.rollback()
            cursor.close()
