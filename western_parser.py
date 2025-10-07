import pdfplumber
import re
import sys

class WesternParser:
    def __init__(self, output_callback=None):
        self.output_callback = output_callback
        self.term_order_map = {}

    def _log(self, message, tag=None):
        print(f"[Parser LOG] {message}", file=sys.stderr)
        if self.output_callback:
            self.output_callback(message, tag)

    def extract_and_parse(self, pdf_path):
        self._log("--- Starting PDF Text Extraction ---")
        print(f"DEBUG: WesternParser.extract_and_parse called with path: {pdf_path}") # Console debug

        full_text = self._extract_text_from_pdf(pdf_path)
        self._log(f"Raw Extracted Text Sample (first 2000 chars):\n{full_text[:2000]}...\n", 'raw_text')

        try:
            with open("extracted_transcript_debug.txt", "w", encoding="utf-8") as f:
                f.write(full_text)
            self._log("Raw extracted text saved to 'extracted_transcript_debug.txt'. Please inspect this file!", 'info')
        except Exception as e:
            self._log(f"Warning: Could not save raw text to file: {e}", 'warning')


        self._log("--- Starting Transcript Parsing ---")
        print("DEBUG: _parse_transcript_text starting...")

        self.term_order_map = {}

        all_course_attempts = self._parse_transcript_text(full_text)

        self._log(f"DEBUG: Finished _parse_transcript_text. Found {len(all_course_attempts)} unique courses with attempts.")
        for course_code, attempts in all_course_attempts.items():
            self._log(f"DEBUG: Course '{course_code}' has {len(attempts)} attempts.")

        final_courses_for_gpa = self._process_repeated_courses(all_course_attempts)

        self._log(f"DEBUG: Final courses for GPA calculation: {len(final_courses_for_gpa)} courses.")
        print(f"DEBUG: Final parsed courses for GPA: {final_courses_for_gpa}")

        return final_courses_for_gpa

    def _extract_text_from_pdf(self, pdf_path):
        full_text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    full_text += page.extract_text() + "\n"
            self._log("PDF text extraction complete.")
            print("DEBUG: pdfplumber.extract_text successful.")
        except Exception as e:
            self._log(f"Error extracting text from PDF: {e}", 'error')
            print(f"ERROR: pdfplumber.open or extract_text failed: {e}")
            raise
        return full_text

    def _parse_transcript_text(self, text):
        all_course_attempts = {}

        term_pattern = re.compile(r'(\d{4})\s+(Fall/Winter|Summer|Fall|Winter)')

        course_line_pattern = re.compile(
            r'^\s*([A-Z]{2,8}\s+\d{3,4}[A-Z]?)\s+'  # Course Code (allowing 1+ spaces)
            r'(.*?)'                                # Capture Description (non-greedy)
            r'\s+'                                  # 1+ spaces separating description from credits
            r'(\d+\.\d{2})\s+'                      # Attempted credits
            r'(\d+\.\d{2})\s+'                      # Earned credits
            r'([A-Z]{1,3}|\d{1,3}(?:\.\d)?)\s*$'    # Grade
        )

        lines = text.split('\n')
        print(f"DEBUG: Total lines to parse: {len(lines)}")
        for line_num, line in enumerate(lines):
            line = line.strip()

            term_match = term_pattern.search(line)
            if term_match:
                year = int(term_match.group(1))
                season = term_match.group(2)
                season_order = {'Fall/Winter': 0, 'Winter': 0, 'Fall': 0, 'Summer': 1}.get(season, 0)
                term_key = f"{year}{season_order}"
                if term_key not in self.term_order_map:
                    self.term_order_map[term_key] = len(self.term_order_map) + 1
                self._log(f"Found Term: '{line}', assigned order: {self.term_order_map[term_key]}", 'raw_text')
                print(f"DEBUG: Line {line_num}: Term '{line}' found, term_order_map: {self.term_order_map}")
                continue

            current_term_order = max(self.term_order_map.values()) if self.term_order_map else 0

            match = course_line_pattern.search(line)
            if match:
                course_code = match.group(1).strip()
                attempted_credits_str = match.group(3).strip()
                earned_credits_str = match.group(4).strip()
                grade_str = match.group(5).strip()

                print(f"DEBUG: Line {line_num}: Course line matched. Code='{course_code}', Grade_str='{grade_str}', Credits_str='{attempted_credits_str}'") # Console debug

                try:
                    attempted_credits = float(attempted_credits_str)
                    earned_credits = float(earned_credits_str)

                    grade_value = None
                    if grade_str.upper() in ['F', 'XF', 'INC', 'DNW']:
                        grade_value = 0.0
                        self._log(f"Parsed grade 'F' for '{course_code}', setting to 0.0 for GPA.", 'raw_text')
                    elif grade_str.upper() == 'WDN':
                        grade_value = None
                        self._log(f"Ignoring '{grade_str}' grade for '{course_code}' (withdrawn, not GPA calculable).", 'warning')
                    else:
                        grade_value = float(grade_str)
                        self._log(f"Parsed numeric grade '{grade_str}' for '{course_code}'.", 'raw_text')

                    if grade_value is not None:
                        course_info = {
                            'course_code': course_code,
                            'grade': grade_value,
                            'attempted_credits': attempted_credits,
                            'earned_credits': earned_credits,
                            'term_order': current_term_order,
                            'line_num': line_num
                        }

                        if course_code not in all_course_attempts:
                            all_course_attempts[course_code] = []
                        all_course_attempts[course_code].append(course_info)
                        self._log(f"Added course attempt: {course_info}", 'raw_text')
                        print(f"DEBUG: Successfully parsed and added: {course_info}") # Console debug

                except ValueError as ve:
                    self._log(f"Warning: Could not convert grade/credits from line {line_num}: '{line}' - {ve}", 'warning')
                    print(f"ERROR: ValueError on line {line_num} for '{line}': {ve}") # Console debug

        print(f"DEBUG: _parse_transcript_text completed. Found {len(all_course_attempts)} unique courses.") # Console debug
        return all_course_attempts

    def _process_repeated_courses(self, all_course_attempts):
        final_courses_for_gpa = []
        self._log("--- Processing for Repeated Courses ---", 'header')
        print("DEBUG: _process_repeated_courses starting.") # Console debug

        for course_code, attempts in all_course_attempts.items():
            print(f"DEBUG: Processing course '{course_code}' with {len(attempts)} attempts.")
            attempts.sort(key=lambda x: (x['term_order'], x['line_num']), reverse=True)

            most_recent_valid_attempt = None
            for attempt in attempts:
                print(f"DEBUG:   Checking attempt: {attempt}") # Console debug
                if attempt['earned_credits'] > 0:
                    most_recent_valid_attempt = attempt
                    self._log(f"Found most recent *valid* attempt for {course_code}: Grade {attempt['grade']:.0f}, Earned Credits {attempt['earned_credits']:.2f}", 'info')
                    break

            if most_recent_valid_attempt:
                final_courses_for_gpa.append({
                    'course_code': most_recent_valid_attempt['course_code'],
                    'grade': most_recent_valid_attempt['grade'],
                    'credits': most_recent_valid_attempt['attempted_credits']
                })
                self._log(f"Selected for GPA: Course {most_recent_valid_attempt['course_code']} (Grade: {most_recent_valid_attempt['grade']:.0f}, Credits: {most_recent_valid_attempt['attempted_credits']:.1f})", 'info')
                print(f"DEBUG:   Selected for GPA: {most_recent_valid_attempt['course_code']}") # Console debug
            else:
                self._log(f"Note: Course {course_code} - No valid attempt with earned credits found to contribute to GPA.", 'warning')
                print(f"DEBUG:   Course {course_code} has no valid attempts with earned credits for GPA.") # Console debug

        print("DEBUG: _process_repeated_courses completed.") # Console debug
        print(final_courses_for_gpa)
        return final_courses_for_gpa