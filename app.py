import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
import sv_ttk

from western_parser import WesternParser
from western_calc import WesternCalc

class GUI:
    def __init__(self, master):
        self.master = master
        master.title("GPA Calc (calc is short for calculator btw)")
        master.geometry("1000x600")
        master.minsize(1000, 600)
        master.resizable(False, False)

        sv_ttk.set_theme("dark")

        self.pdf_path = None
        self.pdf_path_var = tk.StringVar()

        self.parser = WesternParser(output_callback=self._update_text_output)
        self.calculator = WesternCalc(output_callback=self._update_text_output)

        master.grid_rowconfigure(0, weight=1)
        master.grid_columnconfigure(0, weight=1)

        self.main_frame = ttk.Frame(master, padding=10)
        self.main_frame.grid(row=0, column=0, sticky="nsew")

        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(7, weight=1)

        current_row = 0

        self.label_title = ttk.Label(self.main_frame, text="Upload Unofficial Transcript PDF", font=("Tahoma", 18, "bold"))
        self.label_title.grid(row=current_row, column=0, columnspan=2, pady=(15,10))
        current_row += 1

        self.input_frame = ttk.Frame(self.main_frame)
        self.input_frame.grid(row=current_row, column=0, columnspan=2, pady=10)

        self.pdf_entry = ttk.Entry(self.input_frame, textvariable=self.pdf_path_var, width=60, state='readonly')
        self.pdf_entry.pack(side=tk.LEFT, padx=(0, 10))

        self.btn_browse = ttk.Button(self.input_frame, text="Browse PDF", command=self.browse_pdf, style="Accent.TButton")
        self.btn_browse.pack(side=tk.LEFT)
        current_row += 1

        self.btn_calculate = ttk.Button(self.main_frame, text="Calculate GPA", command=self.calculate_gpa, state=tk.DISABLED, style="Accent.TButton")
        self.btn_calculate.grid(row=current_row, column=0, columnspan=2, pady=(10,15))
        current_row += 1

        self.label_gpa_percent = ttk.Label(self.main_frame, text="Cumulative Average: N/A", font=("Tahoma", 16, "bold"))
        self.label_gpa_percent.grid(row=current_row, column=0, columnspan=2, pady=2)
        current_row += 1
        self.label_gpa_4_0 = ttk.Label(self.main_frame, text="Cumulative GPA: N/A", font=("Tahoma", 16, "bold"))
        self.label_gpa_4_0.grid(row=current_row, column=0, columnspan=2, pady=2)
        current_row += 1

        self.label_debug = ttk.Label(self.main_frame, text="Debug Info:", font=("Tahoma", 10, "italic"))
        self.label_debug.grid(row=current_row, column=0, sticky="w", padx=10, pady=(20,5))
        current_row += 1

        self.text_output = tk.Text(self.main_frame, wrap=tk.WORD, font=("Courier New", 10),
                                   background="#1c1c1c", foreground="#fafafa",
                                   relief="flat", borderwidth=0)

        self.vsb = ttk.Scrollbar(self.main_frame, orient="vertical", command=self.text_output.yview)

        self.vsb.grid(row=current_row, column=1, sticky="ns")
        self.text_output.grid(row=current_row, column=0, columnspan=1, pady=(5,10), padx=(10,0), sticky="nsew")

        self.text_output['yscrollcommand'] = self.vsb.set

        self.main_frame.grid_rowconfigure(current_row, weight=1)

        self.text_output.tag_config('header', foreground='#ADD8E6', font=("Tahoma", 12, "bold"))
        self.text_output.tag_config('raw_text', foreground='#E0E0E0')
        self.text_output.tag_config('warning', foreground='orange')
        self.text_output.tag_config('error', foreground='red')
        self.text_output.tag_config('result', foreground='#00FF00', font=("Tahoma", 14, "bold"))
        self.text_output.tag_config('info', foreground='#90EE90')

    def _update_text_output(self, message, tag=None):
        self.text_output.insert(tk.END, message + "\n", tag)
        self.text_output.see(tk.END)

    def browse_pdf(self):
        filetypes = [("PDF files", "*.pdf")]
        path = filedialog.askopenfilename(title="Select Unofficial Transcript PDF", filetypes=filetypes)
        if path:
            self.pdf_path = path
            self.pdf_path_var.set(path)

            self.btn_calculate.config(state=tk.NORMAL)
            self.text_output.delete(1.0, tk.END)
            self.label_gpa_percent.config(text="Calculated Cumulative % GPA: N/A")
            self.label_gpa_4_0.config(text="Calculated Cumulative 4.0 GPA: N/A")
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
                    self._update_text_output(f"Course: {course['course_code']}, Grade: {course['grade']:.0f}%, Credits: {course['credits']:.1f}", 'info')
                self._update_text_output("\n", 'info')

                percentage_gpa, four_point_gpa = self.calculator.calculate_cumulative_gpa(courses_for_gpa)

                self.label_gpa_percent.config(text=f"Calculated Cumulative % GPA: {percentage_gpa:.2f}%")
                self.label_gpa_4_0.config(text=f"Calculated Cumulative 4.0 GPA: {four_point_gpa:.2f}")
                self.update_debug("GPA calculation complete!")
                self._update_text_output(f"\nFinal Cumulative Percentage GPA: {percentage_gpa:.2f}%", 'result')
                self._update_text_output(f"Final Cumulative 4.0 GPA: {four_point_gpa:.2f}\n", 'result')

            else:
                self._update_text_output("No course data extracted or valid for GPA. Cannot calculate GPA.", 'warning')
                self.label_gpa_percent.config(text="Calculated Cumulative % GPA: N/A")
                self.label_gpa_4_0.config(text="Calculated Cumulative 4.0 GPA: N/A")
                self.update_debug("GPA calculation complete with no valid courses.")


        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")
            self.update_debug(f"Error: {e}")
            self._update_text_output(f"ERROR: {e}", 'error')
            self.label_gpa_percent.config(text="Calculated Cumulative % GPA: Error")
            self.label_gpa_4_0.config(text="Calculated Cumulative 4.0 GPA: Error")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    root = tk.Tk()
    sv_ttk.set_theme("dark")
    app = GUI(root)
    root.mainloop()