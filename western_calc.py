import sys

class WesternCalc:
    def __init__(self, output_callback=None):
        self.output_callback = output_callback

        # Western percentage to 4.0 GPA conversion scale,
        # Order is IMPORTANT !!!!!!! DO NOT REORDER: highest percentage range first for correct matching
        self.gpa_scale = [
            (90, 4.0),  # A+ (90-100)
            (85, 3.9),  # A  (85-89)
            (80, 3.7),  # A  (80-84)
            (77, 3.3),  # B  (77-79)
            (73, 3.0),  # B  (73-76)
            (70, 2.7),  # B  (70-72)
            (67, 2.3),  # C  (67-69)
            (63, 2.0),  # C  (63-66)
            (60, 1.7),  # C  (60-62)
            (57, 1.3),  # D  (57-59)
            (53, 1.0),  # D  (53-56)
            (50, 0.7),  # D  (50-52)
            (0, 0.0)    # F  (Below 50) - Note: 0.0 if grade is 'F' from parser
        ]

    def _log(self, message, tag=None):
        print(f"[Calculator LOG] {message}", file=sys.stderr)
        if self.output_callback:
            self.output_callback(message, tag)

    def _convert_percentage_to_4_0_gpa(self, percentage_grade):
        for min_percentage, gpa_value in self.gpa_scale:
            if percentage_grade >= min_percentage:
                return gpa_value
        return 0.0 # Should only happen for grades < 0 if they existed, or for F if not caught by 0% minimum

    def calculate_cumulative_gpa(self, courses_data):
        total_percentage_grade_points = 0.0
        total_four_point_grade_points = 0.0
        total_credits = 0.0

        self._log("--- Starting GPA Calculation ---", 'header')
        print("DEBUG: WesternCalc.calculate_cumulative_gpa starting.")

        if not courses_data:
            self._log("No valid courses provided for GPA calculation. GPA will be 0.0.", 'warning')
            print("DEBUG: No courses_data provided, returning 0.0 GPA.")
            return 0.0, 0.0

        for course in courses_data:
            percentage_grade = course['grade']
            credits = course['credits']

            four_point_grade = self._convert_percentage_to_4_0_gpa(percentage_grade)

            self._log(f"Including: {course['course_code']} (Grade: {percentage_grade:.0f}%, Credits: {credits:.1f}, 4.0-GPA Equivalent: {four_point_grade:.1f}) in calculation.", 'info')
            print(f"DEBUG:   Adding {course['course_code']} Percentage Grade: {percentage_grade}, 4.0 GPA Equivalent: {four_point_grade}, Credits: {credits} to calculation.")

            total_percentage_grade_points += (percentage_grade * credits)
            total_four_point_grade_points += (four_point_grade * credits)
            total_credits += credits

        if total_credits == 0:
            self._log("Total credits are zero after processing, cannot calculate GPA. Returning 0.0 for both.", 'warning')
            print("ERROR: Total credits are 0, cannot calculate GPA. Returning 0.0 for both.")
            return 0.0, 0.0

        calculated_percentage_gpa = total_percentage_grade_points / total_credits
        calculated_four_point_gpa = total_four_point_grade_points / total_credits

        self._log(f"Calculated Cumulative Percentage GPA: {calculated_percentage_gpa:.2f}% (Total Grade Points: {total_percentage_grade_points:.2f}, Total Credits: {total_credits:.1f})", 'info')
        self._log(f"Calculated Cumulative 4.0 GPA: {calculated_four_point_gpa:.2f} (Total 4.0 GPA Points: {total_four_point_grade_points:.2f}, Total Credits: {total_credits:.1f})", 'info')
        print(f"DEBUG: GPA calculation complete. Percentage Result: {calculated_percentage_gpa:.2f}%, 4.0 GPA Result: {calculated_four_point_gpa:.2f}")

        return calculated_percentage_gpa, calculated_four_point_gpa