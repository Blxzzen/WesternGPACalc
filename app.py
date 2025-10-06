import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox

from parser import PdfParser
from calc import Calc

class GPACalculatorApp:
    def __init__(self, master):
        self.master = master
        master.title("Western Unofficial Transcript GPA Calculator")
        master.geometry("800x700")
        master.resizable(True, True)

        self.pdf_path = None

        self.parser = PdfParser(output_callback=self._update_text_output)
        self.calculator = Calc(output_callback=self._update_text_output)

        self.main_frame = tk.Frame(master, padx=10, pady=10)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.label_title = tk.Label(self.main_frame, text="Upload Unofficial Transcript PDF", font=("Arial", 16, "bold"))
        self.label_title.pack(pady=10)

        self.frame_file_selection = tk.Frame(self.main_frame)
        self.frame_file_selection.pack(pady=5)

        self.label_file = tk.Label(self.frame_file_selection, text="No PDF selected.")
        self.label_file.pack(side=tk.LEFT, padx=5)

        self.btn_browse = tk.Button(self.frame_file_selection, text="Browse PDF", command=self.browse_pdf)
        self.btn_browse.pack(side=tk.LEFT, padx=5)

        self.btn_calculate = tk.Button(self.main_frame, text="Calculate GPA", command=self.calculate_gpa, state=tk.DISABLED)
        self.btn_calculate.pack(pady=10)

        self.label_gpa_result = tk.Label(self.main_frame, text="Calculated Cumulative GPA: N/A", font=("Arial", 14, "bold"))
        self.label_gpa_result.pack(pady=10)

        self.frame_output = tk.Frame(self.main_frame)
        self.frame_output.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        self.label_debug = tk.Label(self.frame_output, text="Debug Info:", font=("Arial", 10, "italic"))
        self.label_debug.pack(anchor=tk.W)

        self.text_output = scrolledtext.ScrolledText(self.frame_output, wrap=tk.WORD, font=("Courier New", 10))
        self.text_output.pack(fill=tk.BOTH, expand=True)

        self.text_output.tag_config('header', foreground='blue', font=("Arial", 12, "bold"))
        self.text_output.tag_config('raw_text', foreground='gray')
        self.text_output.tag_config('warning', foreground='orange')
        self.text_output.tag_config('error', foreground='red')
        self.text_output.tag_config('result', foreground='green', font=("Arial", 14, "bold"))
        self.text_output.tag_config('info', foreground='darkgreen')

    def _update_text_output(self, message, tag=None):
        self.text_output.insert(tk.END, message + "\n", tag)
        self.text_output.see(tk.END)

    def browse_pdf(self):
        filetypes = [("PDF files", "*.pdf")]
        path = filedialog.askopenfilename(title="Select Unofficial Transcript PDF", filetypes=filetypes)
        if path:
            self.pdf_path = path
            self.label_file.config(text=f"Selected: {self.pdf_path.split('/')[-1]}")
            self.btn_calculate.config(state=tk.NORMAL)
            self.text_output.delete(1.0, tk.END) # Clear previous output
            self.label_gpa_result.config(text="Calculated Cumulative GPA: N/A")
            self.update_debug("PDF selected. Ready for processing.")
            self._update_text_output("PDF selected. Ready for processing.", 'info')
        else:
            self.update_debug("No PDF selected.")
            self._update_text_output("No PDF selected.", 'warning')

    def update_debug(self, message):
        self.label_debug.config(text=f"Debug Info: {message}")

    def calculate_gpa(self):
        if not self.pdf_path:
            messagebox.showwarning("No PDF", "Please select a PDF file first.")
            return

        self.update_debug("Processing PDF and calculating GPA...")
        self.text_output.delete(1.0, tk.END)
        self._update_text_output("--- Starting GPA Calculation Process ---", 'header')

        try:
            courses_for_gpa = self.parser.extract_and_parse(self.pdf_path)

            self._update_text_output("\n--- Parsed Course Data (Active Attempts) ---", 'header')
            if courses_for_gpa:
                for course in courses_for_gpa:
                    self._update_text_output(f"Course: {course['course_code']}, Grade: {course['grade']:.0f}, Credits: {course['credits']:.1f}", 'info')
            else:
                self._update_text_output("No course data extracted or valid for GPA. Check parsing logic and transcript.", 'warning')
            self._update_text_output("\n", 'info')

            gpa = self.calculator.calculate_cumulative_gpa(courses_for_gpa)

            self.label_gpa_result.config(text=f"Calculated Cumulative GPA: {gpa:.2f}")
            self.update_debug("GPA calculation complete!")
            self._update_text_output(f"\nFinal Cumulative GPA: {gpa:.2f}\n", 'result')

        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")
            self.update_debug(f"Error: {e}")
            self._update_text_output(f"ERROR: {e}", 'error')
            self.label_gpa_result.config(text="GPA: Error")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    root = tk.Tk()
    app = GPACalculatorApp(root)
    root.mainloop()