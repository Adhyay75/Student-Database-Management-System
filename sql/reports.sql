USE student_management;

-- Enrollment roster by course and academic term.
SELECT c.course_code, c.course_name, t.term_name,
       s.student_number, s.first_name, s.last_name, e.enrolled_on
FROM enrollments e
JOIN students s ON s.student_id = e.student_id
JOIN courses c ON c.course_id = e.course_id
JOIN academic_terms t ON t.term_id = e.term_id
WHERE c.course_id = 1 AND t.term_id = 1
ORDER BY s.last_name, s.first_name;

-- Attendance rate by student, course, and date range.
SELECT c.course_code, t.term_name, s.student_number,
       CONCAT(s.first_name, ' ', s.last_name) AS student_name,
       COUNT(a.attendance_id) AS recorded_sessions,
       COALESCE(SUM(a.status IN ('Present', 'Late')), 0) AS attended_sessions,
       ROUND(100.0 * SUM(a.status IN ('Present', 'Late')) / NULLIF(COUNT(a.attendance_id), 0), 1) AS attendance_rate_pct
FROM enrollments e
JOIN students s ON s.student_id = e.student_id
JOIN courses c ON c.course_id = e.course_id
JOIN academic_terms t ON t.term_id = e.term_id
LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
  AND a.attendance_date BETWEEN '2026-08-17' AND '2026-12-18'
WHERE c.course_id = 1 AND t.term_id = 1
GROUP BY c.course_code, t.term_name, s.student_number, s.first_name, s.last_name
ORDER BY attendance_rate_pct, s.last_name;

-- Course and student grade summaries. Students with no scores remain visible.
SELECT c.course_code, t.term_name, s.student_number,
       CONCAT(s.first_name, ' ', s.last_name) AS student_name,
       SUM(sc.points_earned) AS points_earned,
       SUM(a.points_possible) AS points_possible,
       ROUND(100.0 * SUM(sc.points_earned) / NULLIF(SUM(a.points_possible), 0), 1) AS grade_pct
FROM enrollments e
JOIN students s ON s.student_id = e.student_id
JOIN courses c ON c.course_id = e.course_id
JOIN academic_terms t ON t.term_id = e.term_id
LEFT JOIN assessment_scores sc ON sc.enrollment_id = e.enrollment_id
LEFT JOIN assessments a ON a.assessment_id = sc.assessment_id
WHERE c.course_id = 1 AND t.term_id = 1
GROUP BY c.course_code, t.term_name, s.student_number, s.first_name, s.last_name
ORDER BY grade_pct DESC, s.last_name;

-- Subquery example: enrolled students whose attendance rate is below the
-- course-wide average for the selected date range.
SELECT roster.student_number, roster.student_name, roster.attendance_rate_pct
FROM (
  SELECT s.student_number,
         CONCAT(s.first_name, ' ', s.last_name) AS student_name,
         100.0 * SUM(a.status IN ('Present', 'Late')) / NULLIF(COUNT(a.attendance_id), 0) AS attendance_rate_pct
  FROM enrollments e
  JOIN students s ON s.student_id = e.student_id
  LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
    AND a.attendance_date BETWEEN '2026-08-17' AND '2026-12-18'
  WHERE e.course_id = 1 AND e.term_id = 1
  GROUP BY s.student_id, s.student_number, s.first_name, s.last_name
) AS roster
WHERE roster.attendance_rate_pct < (
  SELECT AVG(per_student.attendance_rate_pct)
  FROM (
    SELECT 100.0 * SUM(a.status IN ('Present', 'Late')) / NULLIF(COUNT(a.attendance_id), 0) AS attendance_rate_pct
    FROM enrollments e
    LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
      AND a.attendance_date BETWEEN '2026-08-17' AND '2026-12-18'
    WHERE e.course_id = 1 AND e.term_id = 1
    GROUP BY e.student_id
  ) AS per_student
);

-- Inspect optimizer choices for the main report query; adjust IDs/date range
-- to match local data. Run EXPLAIN ANALYZE on MySQL 8.0.18+.
EXPLAIN
SELECT e.enrollment_id, s.student_number, a.attendance_date, a.status
FROM enrollments e
JOIN students s ON s.student_id = e.student_id
LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
  AND a.attendance_date BETWEEN '2026-08-17' AND '2026-12-18'
WHERE e.course_id = 1 AND e.term_id = 1;
