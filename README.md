# Pacagen Biological Analysis Toolkit

A unified desktop GUI dashboard for biological analysis, combining **automated cell counting** and **plate spatial bias diagnostics** in a sleek, responsive, slate-dark dark mode interface.

Calculations are offloaded to background threads and subprocesses to keep the GUI fluid, and the app features dynamic loading spinners, progress bars, real-time logging, cancel capabilities, and multi-process safety locks.

---

## 🚀 Features

### 1. 🔬 Cell Counter Dashboard
- **Cellpose Segmentation**: Segment and count microscope cell nuclei on local CPU.
- **Annotated Image Previews**: Generates bounding boxes around identified cells and renders them directly in the UI.
- **Logs Console**: Read sub-process initialization and segmentation details in real-time.
- **Subprocess Killing**: Abort CPU-heavy processes instantly with the **Cancel** button to immediately release memory and CPU cores.

### 2. 📊 Plating Effect Analyzer
- **Auto-layout Detection**: Scans Excel sheets and automatically detects where the plate data grid starts based on row letters (A, B, C...) or numerical blocks.
- **Dynamic Dimension Entries**: Input any custom plate layout (e.g. `8x12` for 96-well, `16x24` for 384-well) directly in the GUI.
- **Edge Evaporation Buffering**: Automatically excludes the outermost perimeter (1-well border) of the selected dimension to evaluate the active inner grid.
- **Spatial Autocorrelation**: Computes **Moran's I** to detect localized neighbor correlation/clustering.
- **ANOVA Diagnostics**: Calculates Row-wise and Column-wise one-way ANOVA p-values to detect drift gradients.
- **Interactive heatmaps**: Plots and renders standardized Z-score heatmaps in the UI (standardized to active plate deviations).
- **Diagnostic Banners**: Instantly flashes a red banner (`Result: PLATING EFFECT DETECTED`) if a systematic pattern exists, or green (`Result: NO PLATING EFFECT`) if the variance behaves like random noise.

---

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8 to 3.11 installed on your system.
- Tkinter installed (default on Windows. On Linux/Debian, install with `sudo apt install python3-tk`).

### Install Dependencies
Open your shell/PowerShell inside the project root directory and run:
```powershell
pip install -r requirements.txt
```

*Note: The first time you run the Cell Counter, the program will load the pre-trained Cellpose model. If weights are not locally cached, it may download them automatically.*

---

## 🖥️ Running the Application

To launch the desktop toolkit dashboard, run the following command from the project root:
```powershell
python gui_app.py
```

---

## 📖 How to Use

### 🔬 Using the Cell Counter Tab
1. Click **"Select Microscope Image"** to choose your input file (e.g., `Pacagen_interview/assignment_1/images/B10_01_FL3_merge.jpg`).
2. Click **"Run Cell Count"** (emerald green button).
3. Watch the progress bar slide and the timer update as the logs stream in real-time.
4. **To abort**: Click the red **"Cancel Process"** button at any time to instantly kill the sub-process.
5. Once complete, view the cell count and the annotated bounding box image rendered inside the preview card.
6. Outputs are saved to `cell_count/output/`.

### 📊 Using the Plating Effect Tab
1. Input your plate layout dimensions:
   - **Rows**: Enter total rows (default `16` for 384-well).
   - **Cols**: Enter total columns (default `24` for 384-well).
2. Click **"Select Excel Readings file"** and select your `.xlsx` data sheet.
3. Click **"Run Spatial Analysis"**.
4. Check the logs and metrics grid. If Moran's I or Row/Col ANOVA are statistically significant ($p < 0.05$), the app will identify systematic plating bias.
5. Review the Z-Score heatmap to inspect row/column drift visually.
6. Outputs are saved to `plating_effect/images/`.

---

## 🏗️ Standalone CLI Usage (Optional)

You can also run both scripts directly from the command line:

### Standalone Cell Counter:
```powershell
python cell_count/cell_counter.py <path_to_image> --output_dir <path_to_output>
```

### Standalone Plate Analyzer:
```powershell
python plating_effect/analyze_plate.py <path_to_excel> --rows <num_rows> --cols <num_cols> --output_dir <path_to_output>
```
