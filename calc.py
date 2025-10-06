import sys

class Calc:
    def __init__(self, output_callback=None):
        self.output_callback = output_callback

    def _log(self, message, tag=None):
        print(f"[Calculator LOG] {message}", file=sys.stderr)
        if self.output_callback:
            self.output_callback(message, tag)

    def calculate_cumulative_gpa(self, courses_data):
        total_grade_points = 0.0
        total_credits = 0.0

        self._log("--- Starting GPA Calculation ---", 'header')
        print("DEBUG: GpaCalculator.calculate_cumulative_gpa starting.")

        if not courses_data:
            self._log("No valid courses provided for GPA calculation. GPA will be 0.0.", 'warning')
            print("DEBUG: No courses_data provided, returning 0.0 GPA.")
            return 0.0

        for course in courses_data:
            grade = course['grade']
            credits = course['credits']

            self._log(f"Including: {course['course_code']} (Grade: {grade:.0f}, Credits: {credits:.1f}) in GPA calculation.", 'info')
            print(f"DEBUG:   Adding {course['course_code']} Grade: {grade}, Credits: {credits} to calculation.")

            total_grade_points += (grade * credits)
            total_credits += credits

        if total_credits == 0:
            self._log("Total credits are zero after processing, cannot calculate GPA.", 'warning')
            print("ERROR: Total credits are 0, cannot calculate GPA. Returning 0.0.")
            return 0.0

        calculated_gpa = total_grade_points / total_credits
        self._log(f"Calculated GPA: {calculated_gpa:.2f} (Total Grade Points: {total_grade_points:.2f}, Total Credits: {total_credits:.1f})", 'info')
        print(f"DEBUG: GPA calculation complete. Result: {calculated_gpa:.2f}")
        return calculated_gpa