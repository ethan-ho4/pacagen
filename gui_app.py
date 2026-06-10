import os
import sys
import time
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk

# Add directories to system path to import modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from cell_count.cell_counter import count_cells_in_image
from plating_effect.analyze_plate import analyze_plate

class PacagenApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pacagen Biological Analysis Toolkit")
        self.root.geometry("950x750")
        self.root.minsize(900, 700)
        
        # Configure slate dark styles
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.bg_color = "#1e293b"      # Slate-800
        self.card_color = "#334155"    # Slate-700
        self.accent_color = "#3b82f6"  # Blue-500
        self.btn_run_color = "#10b981" # Emerald-500
        self.text_color = "#f8fafc"    # Slate-50
        self.text_muted = "#cbd5e1"   # Slate-300
        
        self.root.configure(bg=self.bg_color)
        
        # Global Style configuration
        self.style.configure('.', background=self.bg_color, foreground=self.text_color)
        self.style.configure('TFrame', background=self.bg_color)
        self.style.configure('Card.TFrame', background=self.card_color, relief='flat', borderwidth=0)
        
        self.style.configure('TLabel', background=self.bg_color, foreground=self.text_color, font=('Segoe UI', 10))
        self.style.configure('CardText.TLabel', background=self.card_color, foreground=self.text_muted, font=('Segoe UI', 10))
        self.style.configure('CardTitle.TLabel', background=self.card_color, foreground=self.text_color, font=('Segoe UI', 12, 'bold'))
        self.style.configure('Header.TLabel', font=('Segoe UI', 18, 'bold'), background=self.bg_color, foreground=self.accent_color)
        
        # Button Styles
        self.style.configure('TButton', font=('Segoe UI', 10), background=self.card_color, foreground=self.text_color, borderwidth=0, focuscolor='none')
        self.style.map('TButton', background=[('active', '#475569')], foreground=[('active', self.text_color)])
        
        self.style.configure('Select.TButton', font=('Segoe UI', 10, 'bold'), background=self.accent_color, foreground="#ffffff", borderwidth=0)
        self.style.map('Select.TButton', background=[('active', '#2563eb')])
        
        self.style.configure('Run.TButton', font=('Segoe UI', 10, 'bold'), background=self.btn_run_color, foreground="#ffffff", borderwidth=0)
        self.style.map('Run.TButton', background=[('active', '#059669')])
        
        self.style.configure('Cancel.TButton', font=('Segoe UI', 10, 'bold'), background="#ef4444", foreground="#ffffff", borderwidth=0)
        self.style.map('Cancel.TButton', background=[('active', '#dc2626')])
        
        # Notebook (Tabs) Styling
        self.style.configure('TNotebook', background=self.bg_color, borderwidth=0)
        self.style.configure('TNotebook.Tab', background=self.card_color, foreground=self.text_muted, font=('Segoe UI', 10, 'bold'), padding=[15, 6])
        self.style.map('TNotebook.Tab', 
                       background=[('selected', self.bg_color), ('active', '#475569')],
                       foreground=[('selected', self.accent_color), ('active', self.text_color)])
        
        # Progress Bar Styling
        self.style.configure('Horizontal.TProgressbar', 
                             thickness=6, 
                             troughcolor=self.bg_color, 
                             background=self.accent_color, 
                             borderwidth=0, 
                             relief='flat')
                             
        # Spinner frames for visual rotation animation
        self.spinner_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        
        # Build UI
        self.create_widgets()
        self.update_global_ui_state()
        
    def create_widgets(self):
        # Top Header Banner
        header_frame = ttk.Frame(self.root, padding=(20, 15, 20, 5))
        header_frame.pack(fill='x')
        header_label = ttk.Label(header_frame, text="PACAGEN ANALYSIS TOOLKIT", style="Header.TLabel")
        header_label.pack(side='left')
        
        sub_label = ttk.Label(header_frame, text="Cell Counting & Plating Diagnostics", foreground=self.text_muted)
        sub_label.pack(side='left', padx=15, ipady=5)
        
        # Tabs Container
        self.notebook = ttk.Notebook(self.root, padding=15)
        self.notebook.pack(fill='both', expand=True)
        
        # Tab 1: Cell Counting
        self.tab_cell = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_cell, text="🔬 CELL COUNTER")
        self.setup_cell_counter_tab()
        
        # Tab 2: Plating Effect
        self.tab_plate = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_plate, text="📊 PLATING EFFECT ANALYZER")
        self.setup_plate_analyzer_tab()
        
    # -----------------------------------------------------------------
    # TAB 1: CELL COUNTER IMPLEMENTATION
    # -----------------------------------------------------------------
    def setup_cell_counter_tab(self):
        self.cell_image_path = ""
        self.cell_is_running = False
        self.cell_canceled = False
        
        # Top Controls Frame
        ctrl_frame = ttk.Frame(self.tab_cell, padding=(0, 0, 0, 15))
        ctrl_frame.pack(fill='x')
        
        self.btn_select_cell = ttk.Button(ctrl_frame, text="Select Microscope Image", style="Select.TButton", command=self.browse_cell_image)
        self.btn_select_cell.pack(side='left', padx=(0, 10))
        
        self.lbl_cell_path = ttk.Label(ctrl_frame, text="No image selected", foreground=self.text_muted)
        self.lbl_cell_path.pack(side='left', fill='x', expand=True, padx=10)
        
        self.btn_run_cell = ttk.Button(ctrl_frame, text="Run Cell Count", style="Run.TButton", state="disabled", command=self.run_cell_count)
        self.btn_run_cell.pack(side='right')
        
        # Main split content frame
        content_frame = ttk.Frame(self.tab_cell)
        content_frame.pack(fill='both', expand=True)
        
        # Left Panel: Results Card
        left_card = ttk.Frame(content_frame, style="Card.TFrame", padding=15)
        left_card.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        lbl_results_title = ttk.Label(left_card, text="Analysis Results", style="CardTitle.TLabel")
        lbl_results_title.pack(anchor='w', pady=(0, 15))
        
        self.lbl_cell_count_val = ttk.Label(left_card, text="Cell Count: --", font=('Segoe UI', 16, 'bold'), background=self.card_color)
        self.lbl_cell_count_val.pack(anchor='w', pady=(0, 10))
        
        # Progress Bar for cell counter (hidden initially)
        self.cell_progress = ttk.Progressbar(left_card, mode='indeterminate', style='Horizontal.TProgressbar')
        
        # Console output inside Card
        lbl_console = ttk.Label(left_card, text="Execution Logs", style="CardTitle.TLabel", font=('Segoe UI', 10, 'bold'))
        lbl_console.pack(anchor='w', pady=(10, 5))
        
        self.cell_log = tk.Text(left_card, bg="#1e293b", fg=self.text_muted, font=('Consolas', 9), relief='flat', height=18, state='disabled')
        self.cell_log.pack(fill='both', expand=True)
        
        # Right Panel: Annotated Image Card
        right_card = ttk.Frame(content_frame, style="Card.TFrame", padding=15)
        right_card.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        lbl_img_title = ttk.Label(right_card, text="Annotated Cell Segments Output", style="CardTitle.TLabel")
        lbl_img_title.pack(anchor='w', pady=(0, 10))
        
        self.cell_image_preview = ttk.Label(right_card, text="Segmentation preview will appear here\n(Bounding boxes indicate identified cells)", background=self.card_color, foreground=self.text_muted, anchor='center', justify='center')
        self.cell_image_preview.pack(fill='both', expand=True)
        
    def browse_cell_image(self):
        if self.cell_is_running or self.plate_is_running:
            return
        file_path = filedialog.askopenfilename(
            title="Select Microscope Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.tif *.tiff"), ("All Files", "*.*")]
        )
        if file_path:
            self.cell_image_path = file_path
            self.lbl_cell_path.configure(text=os.path.basename(file_path))
            
            # Clear previous results
            self.lbl_cell_count_val.configure(text="Cell Count: --")
            self.cell_image_preview.configure(image='', text="Segmentation preview will appear here\n(Bounding boxes indicate identified cells)")
            self.clear_text_widget(self.cell_log)
            self.update_global_ui_state()
            
    def run_cell_count(self):
        if not self.cell_image_path:
            return
            
        # If already running, acting as Cancel button
        if self.cell_is_running:
            self.cancel_cell_count()
            return
            
        if self.plate_is_running:
            return
            
        self.cell_is_running = True
        self.cell_canceled = False
        self.update_global_ui_state()
        
        self.lbl_cell_count_val.configure(text="Cell Count: Processing... (0.0s)", foreground=self.text_color)
        self.clear_text_widget(self.cell_log)
        
        # Show and start progress bar
        self.cell_progress.pack(after=self.lbl_cell_count_val, fill='x', pady=(0, 10))
        self.cell_progress.start(10)
        
        # Output directory inside cell_count/output
        script_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(script_dir, "cell_count", "output")
        
        # Initialize background timer
        self.cell_start_time = time.time()
        self.cell_timer_running = True
        self.update_cell_timer()
        
        self.append_log(self.cell_log, "[System] Initializing background sub-process...\n")
        
        # Run as a subprocess using sys.executable so we can terminate it instantly
        cmd = [
            sys.executable,
            os.path.join(script_dir, "cell_count", "cell_counter.py"),
            self.cell_image_path,
            "--output_dir",
            output_dir
        ]
        
        try:
            import subprocess
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            self.cell_proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=creationflags
            )
        except Exception as e:
            self.on_cell_count_failure(e)
            return

        def read_output():
            try:
                for line in iter(self.cell_proc.stdout.readline, ''):
                    if self.cell_canceled:
                        break
                    clean_line = line.strip()
                    if clean_line:
                        self.root.after(0, lambda l=clean_line: self.append_log(self.cell_log, l))
                
                self.cell_proc.stdout.close()
                rc = self.cell_proc.wait()
                
                if not self.cell_canceled:
                    self.root.after(0, lambda: self.on_cell_subprocess_done(rc, self.cell_image_path, output_dir))
            except Exception as e:
                if not self.cell_canceled:
                    self.root.after(0, lambda err=e: self.on_cell_count_failure(err))
                    
        threading.Thread(target=read_output, daemon=True).start()

    def cancel_cell_count(self):
        self.cell_canceled = True
        self.cell_is_running = False
        self.cell_timer_running = False
        
        if hasattr(self, 'cell_proc') and self.cell_proc:
            try:
                self.cell_proc.terminate()
                self.cell_proc.kill()
            except Exception:
                pass
                
        self.cell_progress.stop()
        self.cell_progress.pack_forget()
        
        self.lbl_cell_count_val.configure(text="Cell Count: Canceled", foreground="#ef4444")
        self.append_log(self.cell_log, "\n[System] Execution canceled by user.")
        self.update_global_ui_state()

    def on_cell_subprocess_done(self, rc, img_path, output_dir):
        self.cell_is_running = False
        if rc == 0:
            try:
                report_path = os.path.join(output_dir, "cell_counts.txt")
                count = None
                if os.path.exists(report_path):
                    with open(report_path, 'r') as f:
                        lines = f.readlines()
                        if len(lines) >= 2:
                            parts = lines[1].strip().split(',')
                            if len(parts) >= 2:
                                count = int(parts[1])
                
                if count is not None:
                    self.on_cell_count_success(count, img_path, output_dir)
                else:
                    self.on_cell_count_failure("Output file cell_counts.txt format incorrect.")
            except Exception as e:
                self.on_cell_count_failure(e)
        else:
            self.on_cell_count_failure(f"Sub-process terminated with exit code {rc}")
        self.update_global_ui_state()

    def update_cell_timer(self):
        if not hasattr(self, 'cell_timer_running') or not self.cell_timer_running:
            return
        elapsed = time.time() - self.cell_start_time
        spinner_char = self.spinner_frames[int(elapsed * 10) % len(self.spinner_frames)]
        self.lbl_cell_count_val.configure(
            text=f"Cell Count: {spinner_char} Processing... ({elapsed:.1f}s)",
            foreground=self.accent_color
        )
        self.root.after(100, self.update_cell_timer)
        
    def on_cell_count_success(self, count, img_path, output_dir):
        self.cell_is_running = False
        self.cell_timer_running = False
        self.cell_progress.stop()
        self.cell_progress.pack_forget()
        elapsed = time.time() - self.cell_start_time
        self.lbl_cell_count_val.configure(text=f"Cell Count: {count} cells (in {elapsed:.1f}s)", foreground=self.btn_run_color)
        self.append_log(self.cell_log, f"\n[System] Execution finished successfully!\nFound: {count} cells (Time: {elapsed:.1f}s).")
        
        # Load the saved output annotated image
        filename = os.path.basename(img_path)
        annotated_path = os.path.join(output_dir, f"annotated_{filename}")
        self.load_image_preview(annotated_path, self.cell_image_preview)
        self.update_global_ui_state()
        
    def on_cell_count_failure(self, error):
        self.cell_is_running = False
        self.cell_timer_running = False
        self.cell_progress.stop()
        self.cell_progress.pack_forget()
        self.lbl_cell_count_val.configure(text="Cell Count: Error", foreground="#f87171")
        self.append_log(self.cell_log, f"\n[Error] Calculation failed:\n{error}\n")
        if not self.cell_canceled:
            messagebox.showerror("Execution Error", f"Failed to count cells:\n{error}")
        self.update_global_ui_state()

    # -----------------------------------------------------------------
    # TAB 2: PLATING EFFECT ANALYZER IMPLEMENTATION
    # -----------------------------------------------------------------
    def setup_plate_analyzer_tab(self):
        self.excel_file_path = ""
        self.plate_is_running = False
        self.plate_canceled = False
        
        # Top Controls Frame
        ctrl_frame = ttk.Frame(self.tab_plate, padding=(0, 0, 0, 15))
        ctrl_frame.pack(fill='x')
        
        self.btn_select_plate = ttk.Button(ctrl_frame, text="Select Excel Readings file", style="Select.TButton", command=self.browse_excel)
        self.btn_select_plate.pack(side='left', padx=(0, 10))
        
        # Dimensions fields
        lbl_rows = ttk.Label(ctrl_frame, text="Rows:", foreground=self.text_muted)
        lbl_rows.pack(side='left', padx=(10, 2))
        
        self.entry_rows = tk.Entry(
            ctrl_frame, 
            width=4, 
            justify='center', 
            bg="#1e293b", 
            fg="#f8fafc", 
            insertbackground="#f8fafc", 
            disabledbackground="#334155", 
            disabledforeground="#94a3b8", 
            relief='flat', 
            bd=1, 
            font=('Segoe UI', 10, 'bold')
        )
        self.entry_rows.insert(0, "16")
        self.entry_rows.pack(side='left', padx=2)
        
        lbl_cols = ttk.Label(ctrl_frame, text="Cols:", foreground=self.text_muted)
        lbl_cols.pack(side='left', padx=(10, 2))
        
        self.entry_cols = tk.Entry(
            ctrl_frame, 
            width=4, 
            justify='center', 
            bg="#1e293b", 
            fg="#f8fafc", 
            insertbackground="#f8fafc", 
            disabledbackground="#334155", 
            disabledforeground="#94a3b8", 
            relief='flat', 
            bd=1, 
            font=('Segoe UI', 10, 'bold')
        )
        self.entry_cols.insert(0, "24")
        self.entry_cols.pack(side='left', padx=2)
        
        self.lbl_plate_path = ttk.Label(ctrl_frame, text="No Excel file selected", foreground=self.text_muted)
        self.lbl_plate_path.pack(side='left', fill='x', expand=True, padx=15)
        
        self.btn_run_plate = ttk.Button(ctrl_frame, text="Run Spatial Analysis", style="Run.TButton", state="disabled", command=self.run_plate_analysis)
        self.btn_run_plate.pack(side='right')
        
        # Main split content frame
        content_frame = ttk.Frame(self.tab_plate)
        content_frame.pack(fill='both', expand=True)
        
        # Left Panel: Diagnostics Results
        left_card = ttk.Frame(content_frame, style="Card.TFrame", padding=15)
        left_card.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        lbl_results_title = ttk.Label(left_card, text="Diagnostics Summary", style="CardTitle.TLabel")
        lbl_results_title.pack(anchor='w', pady=(0, 15))
        
        # Large Diagnostic Flag Box
        self.lbl_diagnostic_result = ttk.Label(
            left_card, 
            text="Diagnostic Status: --", 
            font=('Segoe UI', 13, 'bold'), 
            background=self.card_color, 
            padding=10
        )
        self.lbl_diagnostic_result.pack(anchor='w', fill='x', pady=(0, 15))
        
        # Progress Bar for plate analyzer (hidden initially)
        self.plate_progress = ttk.Progressbar(left_card, mode='indeterminate', style='Horizontal.TProgressbar')
        
        # Metrics Grid Panel
        self.stats_frame = ttk.Frame(left_card, style="Card.TFrame")
        self.stats_frame.pack(fill='x', pady=5)
        
        self.lbl_morans_i = ttk.Label(self.stats_frame, text="Moran's I: --", style="CardText.TLabel")
        self.lbl_morans_i.pack(anchor='w', pady=2)
        
        self.lbl_row_anova = ttk.Label(self.stats_frame, text="Row ANOVA p-value: --", style="CardText.TLabel")
        self.lbl_row_anova.pack(anchor='w', pady=2)
        
        self.lbl_col_anova = ttk.Label(self.stats_frame, text="Column ANOVA p-value: --", style="CardText.TLabel")
        self.lbl_col_anova.pack(anchor='w', pady=2)
        
        self.lbl_cv = ttk.Label(self.stats_frame, text="Plate Coefficient of Variation (CV%): --", style="CardText.TLabel")
        self.lbl_cv.pack(anchor='w', pady=2)
        
        # Console output
        lbl_logs = ttk.Label(left_card, text="Analysis Logs", style="CardTitle.TLabel", font=('Segoe UI', 10, 'bold'))
        lbl_logs.pack(anchor='w', pady=(15, 5))
        
        self.plate_log = tk.Text(left_card, bg="#1e293b", fg=self.text_muted, font=('Consolas', 9), relief='flat', height=10, state='disabled')
        self.plate_log.pack(fill='both', expand=True)
        
        # Right Panel: Heatmap Image Card
        right_card = ttk.Frame(content_frame, style="Card.TFrame", padding=15)
        right_card.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        lbl_img_title = ttk.Label(right_card, text="Plate Effect Z-Score Heatmap", style="CardTitle.TLabel")
        lbl_img_title.pack(anchor='w', pady=(0, 10))
        
        self.plate_image_preview = ttk.Label(right_card, text="Z-Score heatmap will appear here\n(Red/blue deviations confirm spatial bias)", background=self.card_color, foreground=self.text_muted, anchor='center', justify='center')
        self.plate_image_preview.pack(fill='both', expand=True)
        
    def browse_excel(self):
        if self.cell_is_running or self.plate_is_running:
            return
        file_path = filedialog.askopenfilename(
            title="Select Excel Readings File",
            filetypes=[("Excel Files", "*.xlsx"), ("All Files", "*.*")]
        )
        if file_path:
            self.excel_file_path = file_path
            self.lbl_plate_path.configure(text=os.path.basename(file_path))
            
            # Clear previous results
            self.lbl_diagnostic_result.configure(text="Diagnostic Status: --", foreground=self.text_color, background=self.card_color)
            self.lbl_morans_i.configure(text="Moran's I: --")
            self.lbl_row_anova.configure(text="Row ANOVA p-value: --")
            self.lbl_col_anova.configure(text="Column ANOVA p-value: --")
            self.lbl_cv.configure(text="Plate Coefficient of Variation (CV%): --")
            self.plate_image_preview.configure(image='', text="Z-Score heatmap will appear here\n(Red/blue deviations confirm spatial bias)")
            self.clear_text_widget(self.plate_log)
            self.update_global_ui_state()
            
    def run_plate_analysis(self):
        if not self.excel_file_path:
            return
            
        # If already running, acting as Cancel button
        if self.plate_is_running:
            self.cancel_plate_analysis()
            return
            
        if self.cell_is_running:
            return
            
        # Parse inputs
        try:
            self.plate_rows_val = int(self.entry_rows.get().strip())
            self.plate_cols_val = int(self.entry_cols.get().strip())
            if self.plate_rows_val <= 0 or self.plate_cols_val <= 0:
                raise ValueError("Dimensions must be positive integers.")
        except Exception as e:
            messagebox.showerror("Invalid Dimensions", f"Please enter valid row and column numbers:\n{e}")
            return
            
        self.plate_is_running = True
        self.plate_canceled = False
        self.update_global_ui_state()
        
        self.lbl_diagnostic_result.configure(text="Diagnostic Status: Processing... (0.0s)", foreground=self.text_color, background=self.card_color)
        self.clear_text_widget(self.plate_log)
        
        # Show and start progress bar
        self.plate_progress.pack(after=self.lbl_diagnostic_result, fill='x', pady=(0, 15))
        self.plate_progress.start(10)
        
        # Temp output inside plating_effect/images
        script_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(script_dir, "plating_effect", "images")
        
        # Initialize background timer
        self.plate_start_time = time.time()
        self.plate_timer_running = True
        self.update_plate_timer()
        
        self.append_log(self.plate_log, "[System] Initializing background sub-process...\n")
        
        # Run as a subprocess using sys.executable so we can terminate it instantly
        cmd = [
            sys.executable,
            os.path.join(script_dir, "plating_effect", "analyze_plate.py"),
            self.excel_file_path,
            "--output_dir",
            output_dir,
            "--rows",
            str(self.plate_rows_val),
            "--cols",
            str(self.plate_cols_val)
        ]
        
        try:
            import subprocess
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            self.plate_proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=creationflags
            )
        except Exception as e:
            self.on_plate_analysis_failure(e)
            return

        def read_output():
            try:
                for line in iter(self.plate_proc.stdout.readline, ''):
                    if self.plate_canceled:
                        break
                    clean_line = line.strip()
                    if clean_line:
                        self.root.after(0, lambda l=clean_line: self.append_log(self.plate_log, l))
                
                self.plate_proc.stdout.close()
                rc = self.plate_proc.wait()
                
                if not self.plate_canceled:
                    self.root.after(0, lambda: self.on_plate_subprocess_done(rc, output_dir))
            except Exception as e:
                if not self.plate_canceled:
                    self.root.after(0, lambda err=e: self.on_plate_analysis_failure(err))
                    
        threading.Thread(target=read_output, daemon=True).start()
        
    def cancel_plate_analysis(self):
        self.plate_canceled = True
        self.plate_is_running = False
        self.plate_timer_running = False
        
        if hasattr(self, 'plate_proc') and self.plate_proc:
            try:
                self.plate_proc.terminate()
                self.plate_proc.kill()
            except Exception:
                pass
                
        self.plate_progress.stop()
        self.plate_progress.pack_forget()
        
        self.lbl_diagnostic_result.configure(text="Diagnostic Status: Canceled", foreground="#ef4444", background=self.card_color)
        self.append_log(self.plate_log, "\n[System] Execution canceled by user.")
        self.update_global_ui_state()
        
    def on_plate_subprocess_done(self, rc, output_dir):
        self.plate_is_running = False
        if rc == 0:
            try:
                json_path = os.path.join(output_dir, 'plate_results.json')
                results = None
                if os.path.exists(json_path):
                    import json
                    with open(json_path, 'r') as f:
                        results = json.load(f)
                
                if results is not None:
                    self.on_plate_analysis_success(results)
                else:
                    self.on_plate_analysis_failure("Output file plate_results.json could not be read.")
            except Exception as e:
                self.on_plate_analysis_failure(e)
        else:
            self.on_plate_analysis_failure(f"Sub-process terminated with exit code {rc}")
        self.update_global_ui_state()
        
    def update_plate_timer(self):
        if not hasattr(self, 'plate_timer_running') or not self.plate_timer_running:
            return
        elapsed = time.time() - self.plate_start_time
        spinner_char = self.spinner_frames[int(elapsed * 10) % len(self.spinner_frames)]
        self.lbl_diagnostic_result.configure(
            text=f"Diagnostic Status: {spinner_char} Processing... ({elapsed:.1f}s)",
            foreground=self.accent_color
        )
        self.root.after(100, self.update_plate_timer)
        
    def on_plate_analysis_success(self, results):
        self.plate_is_running = False
        self.plate_timer_running = False
        self.plate_progress.stop()
        self.plate_progress.pack_forget()
        
        is_plating = results['is_plating_effect']
        moran_i = results['moran_i']
        moran_p = results['moran_p']
        row_p = results['row_p']
        col_p = results['col_p']
        plate_cv = results['plate_cv']
        heatmap_path = results['heatmap_path']
        
        # Update Diagnosis Flag
        if is_plating:
            self.lbl_diagnostic_result.configure(
                text="Result: PLATING EFFECT DETECTED", 
                foreground="#ef4444",           # Red-500
                background="#fee2e2"            # Light red-100 bg
            )
            self.append_log(self.plate_log, "[System] Diagnostic: Structured plating effect detected.\nThe spatial variation across the active wells is not random.")
        else:
            self.lbl_diagnostic_result.configure(
                text="Result: NO PLATING EFFECT (RANDOM)", 
                foreground="#10b981",           # Emerald-500
                background="#d1fae5"            # Light emerald-100 bg
            )
            self.append_log(self.plate_log, "[System] Diagnostic: Spatially random variation.\nThe cell counts behave like normal experimental noise.")
            
        # Update metrics
        self.lbl_morans_i.configure(text=f"Moran's I (Spatial): {moran_i:.4f} (p-value: {moran_p:.2e})")
        self.lbl_row_anova.configure(text=f"Row ANOVA p-value:    {row_p:.2e}")
        self.lbl_col_anova.configure(text=f"Column ANOVA p-value: {col_p:.2e}")
        self.lbl_cv.configure(text=f"Plate Coefficient of Variation (CV%): {plate_cv:.2f}%")
        
        # Load Z-score heatmap visual
        self.load_image_preview(heatmap_path, self.plate_image_preview)
        self.update_global_ui_state()
        
    def on_plate_analysis_failure(self, error):
        self.plate_is_running = False
        self.plate_timer_running = False
        self.plate_progress.stop()
        self.plate_progress.pack_forget()
        self.lbl_diagnostic_result.configure(text="Diagnostic Status: Error", foreground="#ef4444", background=self.card_color)
        self.append_log(self.plate_log, f"\n[Error] Calculation failed:\n{error}\n")
        if not self.plate_canceled:
            messagebox.showerror("Execution Error", f"Failed to analyze plate:\n{error}")
        self.update_global_ui_state()

    def update_global_ui_state(self):
        any_running = self.cell_is_running or self.plate_is_running
        
        # Update Cell Counter tab widgets
        if self.cell_is_running:
            self.btn_select_cell.configure(state="disabled")
            self.btn_run_cell.configure(text="Cancel Process", style="Cancel.TButton", state="normal")
        else:
            if any_running:
                self.btn_select_cell.configure(state="disabled")
                self.btn_run_cell.configure(state="disabled")
            else:
                self.btn_select_cell.configure(state="normal")
                if self.cell_image_path:
                    self.btn_run_cell.configure(text="Run Cell Count", style="Run.TButton", state="normal")
                else:
                    self.btn_run_cell.configure(text="Run Cell Count", style="Run.TButton", state="disabled")
                    
        # Update Plate Analyzer tab widgets
        if self.plate_is_running:
            self.btn_select_plate.configure(state="disabled")
            self.entry_rows.configure(state="disabled")
            self.entry_cols.configure(state="disabled")
            self.btn_run_plate.configure(text="Cancel Process", style="Cancel.TButton", state="normal")
        else:
            if any_running:
                self.btn_select_plate.configure(state="disabled")
                self.entry_rows.configure(state="disabled")
                self.entry_cols.configure(state="disabled")
                self.btn_run_plate.configure(state="disabled")
            else:
                self.btn_select_plate.configure(state="normal")
                self.entry_rows.configure(state="normal")
                self.entry_cols.configure(state="normal")
                if self.excel_file_path:
                    self.btn_run_plate.configure(text="Run Spatial Analysis", style="Run.TButton", state="normal")
                else:
                    self.btn_run_plate.configure(text="Run Spatial Analysis", style="Run.TButton", state="disabled")

    # -----------------------------------------------------------------
    # UTILITY HELPERS
    # -----------------------------------------------------------------
    def load_image_preview(self, path, label_widget, max_width=450, max_height=380):
        try:
            img = Image.open(path)
            # Resize image maintaining aspect ratio
            img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            label_widget.configure(image=photo, text="")
            label_widget.image = photo  # Keep a reference!
        except Exception as e:
            label_widget.configure(text=f"Error displaying image:\n{e}", image='')
            
    def append_log(self, text_widget, text):
        text_widget.configure(state='normal')
        text_widget.insert('end', text + "\n")
        text_widget.configure(state='disabled')
        text_widget.see('end')
        
    def clear_text_widget(self, text_widget):
        text_widget.configure(state='normal')
        text_widget.delete('1.0', 'end')
        text_widget.configure(state='disabled')

if __name__ == '__main__':
    root = tk.Tk()
    app = PacagenApp(root)
    root.mainloop()
