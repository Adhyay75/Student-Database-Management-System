CREATE DATABASE IF NOT EXISTS student_management
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

USE student_management;

CREATE TABLE IF NOT EXISTS students (
  student_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  student_number VARCHAR(20) NOT NULL,
  first_name VARCHAR(80) NOT NULL,
  last_name VARCHAR(80) NOT NULL,
  email VARCHAR(254) NOT NULL,
  date_of_birth DATE NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (student_id),
  UNIQUE KEY uq_students_number (student_number),
  UNIQUE KEY uq_students_email (email),
  KEY idx_students_name (last_name, first_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS courses (
  course_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  course_code VARCHAR(20) NOT NULL,
  course_name VARCHAR(120) NOT NULL,
  description VARCHAR(500) NULL,
  PRIMARY KEY (course_id),
  UNIQUE KEY uq_courses_code (course_code)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS academic_terms (
  term_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  term_name VARCHAR(80) NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE NOT NULL,
  PRIMARY KEY (term_id),
  UNIQUE KEY uq_terms_name (term_name),
  CONSTRAINT chk_terms_dates CHECK (end_date >= start_date)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS enrollments (
  enrollment_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  student_id INT UNSIGNED NOT NULL,
  course_id INT UNSIGNED NOT NULL,
  term_id INT UNSIGNED NOT NULL,
  enrolled_on DATE NOT NULL,
  PRIMARY KEY (enrollment_id),
  UNIQUE KEY uq_enrollment_student_course_term (student_id, course_id, term_id),
  UNIQUE KEY uq_enrollment_scope (enrollment_id, course_id, term_id),
  KEY idx_enrollments_course_term (course_id, term_id, student_id),
  CONSTRAINT fk_enrollments_student FOREIGN KEY (student_id)
    REFERENCES students (student_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_enrollments_course FOREIGN KEY (course_id)
    REFERENCES courses (course_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_enrollments_term FOREIGN KEY (term_id)
    REFERENCES academic_terms (term_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS attendance (
  attendance_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  enrollment_id INT UNSIGNED NOT NULL,
  attendance_date DATE NOT NULL,
  status ENUM('Present', 'Absent', 'Late', 'Excused') NOT NULL,
  notes VARCHAR(500) NULL,
  PRIMARY KEY (attendance_id),
  UNIQUE KEY uq_attendance_enrollment_date (enrollment_id, attendance_date),
  KEY idx_attendance_date_status (attendance_date, status),
  CONSTRAINT fk_attendance_enrollment FOREIGN KEY (enrollment_id)
    REFERENCES enrollments (enrollment_id) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS assessments (
  assessment_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  course_id INT UNSIGNED NOT NULL,
  term_id INT UNSIGNED NOT NULL,
  assessment_name VARCHAR(120) NOT NULL,
  assessment_date DATE NOT NULL,
  points_possible DECIMAL(7,2) NOT NULL,
  PRIMARY KEY (assessment_id),
  UNIQUE KEY uq_assessment_scope (assessment_id, course_id, term_id),
  UNIQUE KEY uq_assessment_name (course_id, term_id, assessment_name),
  KEY idx_assessments_course_term_date (course_id, term_id, assessment_date),
  CONSTRAINT fk_assessments_course FOREIGN KEY (course_id)
    REFERENCES courses (course_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_assessments_term FOREIGN KEY (term_id)
    REFERENCES academic_terms (term_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_assessments_points CHECK (points_possible > 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS assessment_scores (
  score_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  assessment_id INT UNSIGNED NOT NULL,
  enrollment_id INT UNSIGNED NOT NULL,
  course_id INT UNSIGNED NOT NULL,
  term_id INT UNSIGNED NOT NULL,
  points_earned DECIMAL(7,2) NOT NULL,
  recorded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (score_id),
  UNIQUE KEY uq_score_assessment_enrollment (assessment_id, enrollment_id),
  KEY idx_scores_enrollment (enrollment_id, assessment_id),
  CONSTRAINT fk_scores_assessment_scope FOREIGN KEY (assessment_id, course_id, term_id)
    REFERENCES assessments (assessment_id, course_id, term_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_scores_enrollment_scope FOREIGN KEY (enrollment_id, course_id, term_id)
    REFERENCES enrollments (enrollment_id, course_id, term_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT chk_scores_points CHECK (points_earned >= 0)
) ENGINE=InnoDB;
