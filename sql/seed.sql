USE student_management;

INSERT IGNORE INTO students (student_number, first_name, last_name, email, date_of_birth) VALUES
  ('S1001', 'Avery', 'Morgan', 'avery.morgan@example.test', '2007-03-14'),
  ('S1002', 'Jordan', 'Lee', 'jordan.lee@example.test', '2006-11-02'),
  ('S1003', 'Riley', 'Patel', 'riley.patel@example.test', '2007-07-19'),
  ('S1004', 'Casey', 'Nguyen', 'casey.nguyen@example.test', '2006-05-26'),
  ('S1005', 'Taylor', 'Shah', 'taylor.shah@example.test', '2007-01-08'),
  ('S1006', 'Morgan', 'Diaz', 'morgan.diaz@example.test', '2006-09-11');

INSERT IGNORE INTO courses (course_code, course_name, description) VALUES
  ('MATH-101', 'Foundations of Mathematics', 'Core mathematical reasoning and problem solving.'),
  ('SCI-110', 'Introduction to Biology', 'An introduction to cells, ecosystems, and scientific inquiry.'),
  ('ENG-105', 'Academic Writing', 'Reading, research, and evidence-based writing.');

INSERT IGNORE INTO academic_terms (term_name, start_date, end_date) VALUES
  ('Fall 2026', '2026-08-17', '2026-12-18'),
  ('Spring 2027', '2027-01-11', '2027-05-21');

INSERT IGNORE INTO enrollments (student_id, course_id, term_id, enrolled_on)
SELECT s.student_id, c.course_id, t.term_id, '2026-08-17'
FROM students s
CROSS JOIN courses c
JOIN academic_terms t ON t.term_name = 'Fall 2026'
WHERE s.student_number IN ('S1001', 'S1002', 'S1003', 'S1004', 'S1005', 'S1006');

INSERT IGNORE INTO attendance (enrollment_id, attendance_date, status, notes)
SELECT e.enrollment_id,
       dates.attendance_date,
       CASE
         WHEN e.student_id = (SELECT student_id FROM students WHERE student_number = 'S1004')
              AND dates.attendance_date = '2026-09-08' THEN 'Absent'
         WHEN e.student_id = (SELECT student_id FROM students WHERE student_number = 'S1006')
              AND dates.attendance_date = '2026-09-09' THEN 'Late'
         ELSE 'Present'
       END,
       NULL
FROM enrollments e
JOIN academic_terms t ON t.term_id = e.term_id AND t.term_name = 'Fall 2026'
CROSS JOIN (
  SELECT DATE('2026-09-08') AS attendance_date
  UNION ALL SELECT DATE('2026-09-09')
) AS dates;

INSERT IGNORE INTO assessments (course_id, term_id, assessment_name, assessment_date, points_possible)
SELECT c.course_id, t.term_id, a.assessment_name, a.assessment_date, a.points_possible
FROM courses c
JOIN academic_terms t ON t.term_name = 'Fall 2026'
CROSS JOIN (
  SELECT 'Unit 1 Quiz' AS assessment_name, DATE('2026-09-15') AS assessment_date, 20.00 AS points_possible
  UNION ALL SELECT 'Midterm', DATE('2026-10-20'), 100.00
) AS a;

INSERT IGNORE INTO assessment_scores (assessment_id, enrollment_id, course_id, term_id, points_earned)
SELECT a.assessment_id, e.enrollment_id, e.course_id, e.term_id,
       CASE
         WHEN a.assessment_name = 'Unit 1 Quiz' THEN 14 + MOD(e.student_id * 3 + e.course_id, 7)
         ELSE 68 + MOD(e.student_id * 7 + e.course_id * 3, 31)
       END
FROM assessments a
JOIN enrollments e ON e.course_id = a.course_id AND e.term_id = a.term_id
WHERE a.assessment_name IN ('Unit 1 Quiz', 'Midterm');
