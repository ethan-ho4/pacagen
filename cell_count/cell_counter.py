import os
import argparse
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from cellpose import models, io

def count_cells_in_image(image_path, output_dir='output', save_annotated=True):
    """
    Counts cells in a single microscope image using Cellpose.
    Saves an annotated image with red bounding boxes and returns the cell count.
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")
        
    print(f"Loading image: {image_path}...")
    img = io.imread(image_path)
    
    # Initialize Cellpose model using the locally cached 'cpsam' model
    # This prevents downloading model weights from the internet
    print("Initializing Cellpose model (cpsam)...")
    model = models.CellposeModel(gpu=False, model_type='cpsam')
    
    print("Running segmentation...")
    masks, flows, styles = model.eval(img, diameter=None, channels=[3,0])
    
    cell_ids = np.unique(masks)[1:]
    cell_count = len(cell_ids)
    
    print(f"Completed! Found {cell_count} cells.")
    
    if save_annotated:
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"Created output directory: {output_dir}")
            
        fig, ax = plt.subplots(figsize=(15, 10))
        ax.imshow(img)
        
        print("Drawing bounding boxes...")
        for cell_id in cell_ids:
            y, x = np.where(masks == cell_id)
            rect = patches.Rectangle(
                (x.min(), y.min()), x.max()-x.min(), y.max()-y.min(), 
                linewidth=1, edgecolor='r', facecolor='none', alpha=0.5
            )
            ax.add_patch(rect)
            
        plt.title(f"Result: {cell_count} cells")
        
        # Determine output filename
        filename = os.path.basename(image_path)
        output_path = os.path.join(output_dir, f"annotated_{filename}")
        
        plt.savefig(output_path, bbox_inches='tight', dpi=150)
        plt.close(fig)
        print(f"Saved annotated image to: {output_path}")
        
        # Save count report to cell_counts.txt
        report_path = os.path.join(output_dir, "cell_counts.txt")
        with open(report_path, 'w') as f:
            f.write("image_id,cell_count\n")
            f.write(f"{filename},{cell_count}\n")
        print(f"Summary saved to: {report_path}")
        
    return cell_count

if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_output = os.path.join(script_dir, "output")
    
    parser = argparse.ArgumentParser(description="Count cells in a single microscope image using Cellpose.")
    parser.add_argument("image_path", type=str, help="Path to the input image file.")
    parser.add_argument("--output_dir", type=str, default=default_output, help="Directory to save output files.")
    args = parser.parse_args()
    
    try:
        count = count_cells_in_image(args.image_path, output_dir=args.output_dir)
        print(f"\nFinal Cell Count for {os.path.basename(args.image_path)}: {count}")
    except Exception as e:
        print(f"\nError running analysis: {e}")