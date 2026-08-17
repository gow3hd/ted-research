import fitz  # PyMuPDF
import os

# --- CONFIGURATION (Adjust these numbers) ---
# 1. HEADER (Top Left Box)
HEADER_WIDTH_CM = 7.36     # How wide is the box?
HEADER_HEIGHT_CM = 4    # How tall is the box?

# 2. FOOTER (Bottom Middle Box)
FOOTER_WIDTH_CM = 9     # Width of the box in the middle
FOOTER_HEIGHT_CM = 1.7   # Height of the box from the bottom edge
# --------------------------------------------

def mask_specific_areas():
    # SETUP: Find file in the same folder as this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(script_dir, "input.pdf")
    output_path = os.path.join(script_dir, "output.pdf")

    # ERROR CHECK: Does input exist?
    if not os.path.exists(input_path):
        print(f"Error: Could not find 'input.pdf' in: {script_dir}")
        return

    try:
        doc = fitz.open(input_path)
        print(f"Processing {len(doc)} pages...")

        # CONSTANT: Convert cm to points (1 cm = ~28.35 pts)
        CM_TO_PTS = 28.3465

        # Calculate dimensions in points
        h_width = HEADER_WIDTH_CM * CM_TO_PTS
        h_height = HEADER_HEIGHT_CM * CM_TO_PTS
        
        f_width = FOOTER_WIDTH_CM * CM_TO_PTS
        f_height = FOOTER_HEIGHT_CM * CM_TO_PTS

        for page in doc:
            page_w = page.rect.width
            page_h = page.rect.height

            # --- 1. DRAW HEADER BOX (Top Left) ---
            # Rect(x0, y0, x1, y1) -> Top-Left corner is (0,0)
            header_rect = fitz.Rect(0, 0, h_width, h_height)
            
            shape = page.new_shape()
            shape.draw_rect(header_rect)
            shape.finish(color=None, fill=(1, 1, 1), fill_opacity=1)
            shape.commit()

            # --- 2. DRAW FOOTER BOX (Centered at Bottom) ---
            # Calculate X to center the box: (Page Width - Box Width) / 2
            x_centered = (page_w - f_width) / 2
            
            # Y starts at: Page Height - Box Height
            y_start = page_h - f_height
            
            # Rect(x0, y0, x1, y1)
            footer_rect = fitz.Rect(x_centered, y_start, x_centered + f_width, page_h)

            shape = page.new_shape()
            shape.draw_rect(footer_rect)
            shape.finish(color=None, fill=(1, 1, 1), fill_opacity=1)
            shape.commit()

        doc.save(output_path)
        print(f"Done! Saved to: {output_path}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    mask_specific_areas()