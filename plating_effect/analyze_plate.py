import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

def calculate_morans_i(active_data):
    """
    Computes Moran's I spatial autocorrelation and its p-value for a 2D grid of active wells.
    Uses Rook contiguity (only horizontal and vertical adjacencies are considered neighbors).
    """
    grid = active_data.values
    R, C = grid.shape
    N = R * C
    mean_val = np.mean(grid)
    denom = np.sum((grid - mean_val) ** 2)
    
    if denom == 0:
        return 0.0, 1.0
        
    num = 0.0
    W = 0.0
    
    # Calculate sum of spatial weights and sum of cross-products
    for r1 in range(R):
        for c1 in range(C):
            v1 = grid[r1, c1]
            neighbors = []
            if r1 > 0: neighbors.append((r1 - 1, c1))
            if r1 < R - 1: neighbors.append((r1 + 1, c1))
            if c1 > 0: neighbors.append((r1, c1 - 1))
            if c1 < C - 1: neighbors.append((r1, c1 + 1))
            
            for r2, c2 in neighbors:
                v2 = grid[r2, c2]
                num += (v1 - mean_val) * (v2 - mean_val)
                W += 1.0
                
    I = (N / W) * (num / denom)
    
    # Expected Moran's I under spatial randomness
    E_I = -1.0 / (N - 1)
    
    # Variance components under normality assumption
    degrees = []
    for r in range(R):
        for c in range(C):
            deg = 0
            if r > 0: deg += 1
            if r < R - 1: deg += 1
            if c > 0: deg += 1
            if c < C - 1: deg += 1
            degrees.append(deg)
    degrees = np.array(degrees)
    
    S1 = 2.0 * W
    S2 = 4.0 * np.sum(degrees ** 2)
    
    N2 = N * N
    W2 = W * W
    var_num = (N2 * S1 - N * S2 + 3.0 * W2)
    var_den = (W2 * (N2 - 1))
    Var_I = (var_num / var_den) - (E_I ** 2)
    
    z_score = (I - E_I) / np.sqrt(Var_I)
    p_value = 2.0 * (1.0 - stats.norm.cdf(abs(z_score)))
    
    return I, p_value

def check_plating_effect(active_data, row_p_anova, col_p_anova, cv_pct):
    """
    Evaluates the spatial autocorrelation (Moran's I) and ANOVA significance to decide if
    the plate's cell count variability is structured/systematic (plating effect) or random noise.
    """
    moran_i, moran_p = calculate_morans_i(active_data)
    
    # We define a structured plate effect as significant spatial autocorrelation (positive Moran's I with p < 0.05)
    # or significant systematic row/column trends (ANOVA p < 0.05), provided the overall CV% is not negligible (> 1.5%).
    is_spatial_correlated = (moran_i > 0) and (moran_p < 0.05)
    is_row_biased = (row_p_anova < 0.05)
    is_col_biased = (col_p_anova < 0.05)
    
    is_plating_effect = (is_spatial_correlated or is_row_biased or is_col_biased) and (cv_pct > 1.5)
    
    print("\n" + "="*50)
    print("      PLATE EFFECT / SPATIAL BIAS DIAGNOSTIC")
    print("="*50)
    print(f"Moran's I (Spatial Autocorrelation): {moran_i:.4f} (p-value = {moran_p:.4e})")
    print(f"Row Effect (ANOVA p-value):          {row_p_anova:.4e}")
    print(f"Column Effect (ANOVA p-value):       {col_p_anova:.4e}")
    print(f"Total Plate CV%:                     {cv_pct:.2f}%")
    print("-"*50)
    
    if is_plating_effect:
        print("CONCLUSION: >> SYSTEMATIC PLATING EFFECT DETECTED <<")
        reasons = []
        if is_spatial_correlated:
            reasons.append(f"significant positive spatial autocorrelation (Moran's I = {moran_i:.3f}, p < 0.05)")
        if is_row_biased:
            reasons.append(f"systematic row-to-row gradients (ANOVA p = {row_p_anova:.1e})")
        if is_col_biased:
            reasons.append(f"systematic column-to-column gradients (ANOVA p = {col_p_anova:.1e})")
        print(f"Explanation: The cell count variability is not random. It contains {', and '.join(reasons)}.")
    else:
        print("CONCLUSION: >> NO PLATING EFFECT DETECTED (RANDOM VARIABILITY) <<")
        print("Explanation: The variation across the active wells is spatially random, showing enough randomness/variability with no significant row, column, or neighbor-group clustering.")
    print("="*50 + "\n")
    
    return is_plating_effect, moran_i, moran_p

def analyze_plate(file_path, output_dir, num_rows=16, num_cols=24):
    """
    Analyzes cell count readings from an Excel file to detect plate effects.
    Autodetects where the grid of size (num_rows x num_cols) starts in the sheet.
    Extracts the active region (excluding the outer 1-well border) and saves a heatmap.
    Saves metrics to plate_results.json.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print(f"Loading data from {file_path}...")
    xl = pd.ExcelFile(file_path)
    df = xl.parse(xl.sheet_names[0], header=None) # Read raw sheet starting at (0,0)
    
    # -------------------------------------------------------------
    # 1. AUTODETECT THE PLATE GRID LOCATION
    # -------------------------------------------------------------
    start_r, start_c = None, None
    print(f"Searching sheet for {num_rows}x{num_cols} plate layout...")
    
    # Strategy A: Search for a column with letters A, B, C... (up to num_rows)
    for r in range(df.shape[0] - num_rows + 1):
        for c in range(df.shape[1] - num_cols):
            val = str(df.iloc[r, c]).strip().upper()
            if val == 'A':
                # Verify sequence A, B, C...
                match = True
                for k in range(num_rows):
                    expected_letter = chr(65 + k)
                    current_val = str(df.iloc[r + k, c]).strip().upper()
                    if current_val != expected_letter:
                        match = False
                        break
                if match:
                    start_r = r
                    start_c = c + 1 # Plate values start in the next column
                    print(f"Found plate grid indexed by row letters A-{chr(65+num_rows-1)} starting at row {start_r + 1}, column {start_c + 1}")
                    break
        if start_r is not None:
            break
            
    # Strategy B: If row letters are not found, search for a mostly numeric block of size num_rows x num_cols
    if start_r is None:
        for r in range(df.shape[0] - num_rows + 1):
            for c in range(df.shape[1] - num_cols + 1):
                block = df.iloc[r:r+num_rows, c:c+num_cols]
                numeric_count = pd.to_numeric(block.stack(), errors='coerce').notna().sum()
                if numeric_count >= (num_rows * num_cols) * 0.9: # 90% numeric
                    start_r = r
                    start_c = c
                    print(f"Found numeric plate block of size {num_rows}x{num_cols} starting at row {start_r + 1}, column {start_c + 1}")
                    break
            if start_r is not None:
                break
                
    # Strategy C: Fallback to (0, 0)
    if start_r is None:
        start_r = 0
        start_c = 0
        print(f"Warning: Could not autodetect plate grid. Defaulting to top-left (row 1, col 1)")

    # Extract the raw plate grid
    plate_data_raw = df.iloc[start_r:start_r+num_rows, start_c:start_c+num_cols].copy()
    
    # Convert cell counts to numeric floats, coercing text/empty to NaN
    plate_data = plate_data_raw.apply(pd.to_numeric, errors='coerce')
    
    # Determine active region coordinates (exclude outer perimeter edge buffer if grid > 2x2)
    if num_rows > 2 and num_cols > 2:
        active_data = plate_data.iloc[1:num_rows-1, 1:num_cols-1]
        active_row_range = (1, num_rows - 1)
        active_col_range = (1, num_cols - 1)
        active_wells_count = (num_rows - 2) * (num_cols - 2)
    else:
        active_data = plate_data
        active_row_range = (0, num_rows)
        active_col_range = (0, num_cols)
        active_wells_count = num_rows * num_cols

    # -------------------------------------------------------------
    # 2. NORMALIZATION & STATISTICS (Handling NaNs safely)
    # -------------------------------------------------------------
    plate_mean = np.nanmean(active_data.values)
    plate_std = np.nanstd(active_data.values)
    
    if np.isnan(plate_mean) or plate_mean == 0:
        plate_mean = 1.0
        plate_std = 0.0
        
    plate_cv = (plate_std / plate_mean) * 100 if plate_mean != 0 else 0.0
    
    # Standardize to Z-scores
    z_scores = (active_data - plate_mean) / plate_std if plate_std > 0 else (active_data - plate_mean)
    
    # Generate labels for headers
    row_letters = [chr(65 + i) for i in range(num_rows)]
    col_numbers = list(range(1, num_cols + 1))
    
    # Reshape back to full size grid with NaNs for outer empty border wells
    full_grid_zscore = pd.DataFrame(np.nan, index=row_letters, columns=col_numbers)
    full_grid_zscore.iloc[active_row_range[0]:active_row_range[1], active_col_range[0]:active_col_range[1]] = z_scores
    
    print("\n--- Basic Statistics of Active Wells ---")
    print(f"Active Region: Rows {row_letters[active_row_range[0]]}-{row_letters[active_row_range[1]-1]}, Columns {active_col_range[0]+1}-{active_col_range[1]} ({active_wells_count} wells)")
    print(f"Mean Cell Count: {plate_mean:.2f} (± {plate_std:.2f})")
    print(f"Coefficient of Variation (CV%): {plate_cv:.2f}%")
    print(f"Min / Max Cell Count: {np.nanmin(active_data.values):.2f} / {np.nanmax(active_data.values):.2f}")
    
    # -------------------------------------------------------------
    # 3. STATISTICAL ANALYSIS (ANOVA, ignoring NaNs safely)
    # -------------------------------------------------------------
    row_groups = []
    for r in range(active_data.shape[0]):
        vals = active_data.iloc[r].values
        clean_vals = vals[~np.isnan(vals)]
        if len(clean_vals) > 0:
            row_groups.append(clean_vals)
            
    if len(row_groups) > 1:
        row_f, row_p_anova = stats.f_oneway(*row_groups)
    else:
        row_f, row_p_anova = 0.0, 1.0
        
    col_groups = []
    for c in range(active_data.shape[1]):
        vals = active_data.iloc[:, c].values
        clean_vals = vals[~np.isnan(vals)]
        if len(clean_vals) > 0:
            col_groups.append(clean_vals)
            
    if len(col_groups) > 1:
        col_f, col_p_anova = stats.f_oneway(*col_groups)
    else:
        col_f, col_p_anova = 0.0, 1.0
        
    # Run spatial autocorrelation (Moran's I)
    is_plating_effect, moran_i, moran_p = check_plating_effect(active_data, row_p_anova, col_p_anova, plate_cv)
    
    # -------------------------------------------------------------
    # 4. PLOT HEATMAP
    # -------------------------------------------------------------
    sns.set_theme(style='white', context='notebook')
    plt.rcParams['font.family'] = 'sans-serif'
    
    plt.figure(figsize=(14, 8))
    
    # Mask out inactive outer border wells
    mask = np.ones((num_rows, num_cols), dtype=bool)
    mask[active_row_range[0]:active_row_range[1], active_col_range[0]:active_col_range[1]] = False
    
    max_val = max(3.0, np.nanmax(np.abs(full_grid_zscore.values))) if not np.isnan(np.nanmax(np.abs(full_grid_zscore.values))) else 3.0
    
    ax = sns.heatmap(
        full_grid_zscore,
        mask=mask,
        cmap='RdBu_r',
        center=0,
        vmin=-max_val,
        vmax=max_val,
        linewidths=0.5,
        linecolor='lightgrey',
        cbar_kws={'label': 'Z-Score (Standard Deviations from Mean)'}
    )
    
    ax.set_facecolor('#e0e0e0')  # Grey background for outer empty wells
    plt.title('Standardized Cell Count Heatmap (Plate Z-Scores)\nSpatial Auto-correlation and Row/Col ANOVA Analysis', fontsize=16, fontweight='bold', pad=15)
    plt.xlabel(f'Plate Columns (Columns {active_col_range[0]+1} to {active_col_range[1]})', fontsize=12, labelpad=10)
    plt.ylabel(f'Plate Rows (Rows {row_letters[active_row_range[0]]} to {row_letters[active_row_range[1]-1]})', fontsize=12, labelpad=10)
    
    conclusion_text = "PLATING EFFECT DETECTED" if is_plating_effect else "NO PLATING EFFECT (RANDOM)"
    box_color = "#ffcccc" if is_plating_effect else "#ccffcc"
    border_color = "red" if is_plating_effect else "green"
    
    overlay_text = (
        f"Row ANOVA: p = {row_p_anova:.1e}\n"
        f"Col ANOVA: p = {col_p_anova:.1e}\n"
        f"Moran's I: {moran_i:.3f} (p = {moran_p:.1e})\n"
        f"CV%: {plate_cv:.2f}%\n"
        f"Result: {conclusion_text}"
    )
    
    plt.annotate(
        overlay_text,
        xy=(0.02, 0.03),
        xycoords='axes fraction',
        fontsize=11,
        fontweight='bold',
        bbox=dict(boxstyle="round,pad=0.4", fc=box_color, alpha=0.9, ec=border_color, lw=1.5)
    )
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'plate_effect_heatmap.png')
    plt.savefig(output_path, dpi=200, bbox_inches='tight')
    plt.close()
    
    print(f"Saved single plate effect heatmap to: {output_path}")
    
    # Save results to JSON file for GUI communications
    import json
    results = {
        'is_plating_effect': bool(is_plating_effect),
        'moran_i': float(moran_i),
        'moran_p': float(moran_p),
        'row_p': float(row_p_anova),
        'col_p': float(col_p_anova),
        'plate_mean': float(plate_mean),
        'plate_std': float(plate_std),
        'plate_cv': float(plate_cv),
        'heatmap_path': output_path
    }
    
    json_path = os.path.join(output_dir, 'plate_results.json')
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=4)
    print(f"Saved JSON diagnostics results to: {json_path}")
    
    return results

if __name__ == '__main__':
    import argparse
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_output = os.path.join(script_dir, 'images')
    
    parser = argparse.ArgumentParser(description="Analyze plate readings for spatial bias.")
    parser.add_argument("file_path", type=str, help="Path to the Excel readings file.")
    parser.add_argument("--output_dir", type=str, default=default_output, help="Directory to save output heatmap.")
    parser.add_argument("--rows", type=int, default=16, help="Total number of plate rows.")
    parser.add_argument("--cols", type=int, default=24, help="Total number of plate columns.")
    args = parser.parse_args()
    
    try:
        analyze_plate(file_path=args.file_path, output_dir=args.output_dir, num_rows=args.rows, num_cols=args.cols)
    except Exception as e:
        print(f"Error running analysis: {e}")
