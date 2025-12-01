import os
import glob
import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image
# Import and register the HEIF opener
from pillow_heif import register_heif_opener

# This line integrates pillow-heif with Pillow's Image.open()
register_heif_opener()

class ImageConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Converter and Resizer (with HEIC support)")
        self.root.geometry("400x300")

        self.input_dir = ""
        self.output_dir = ""

        # Input Directory Selection
        ttk.Label(root, text="Input Directory:").pack(pady=5)
        self.input_dir_label = ttk.Label(root, text="None selected", wraplength=380)
        self.input_dir_label.pack(pady=5)
        ttk.Button(root, text="Select Input Folder", command=self.select_input_folder).pack(pady=5)

        # Output Directory Selection
        ttk.Label(root, text="Output Directory:").pack(pady=5)
        self.output_dir_label = ttk.Label(root, text="None selected", wraplength=380)
        self.output_dir_label.pack(pady=5)
        ttk.Button(root, text="Select Output Folder", command=self.select_output_folder).pack(pady=5)

        # Conversion Format Choice
        ttk.Label(root, text="Output Format:").pack(pady=5)
        self.format_var = tk.StringVar(value="jpeg")
        ttk.Radiobutton(root, text="JPEG", variable=self.format_var, value="jpeg").pack()
        ttk.Radiobutton(root, text="PNG", variable=self.format_var, value="png").pack()

        # Scaling Option
        ttk.Label(root, text="Resize Width (px, optional):").pack(pady=5)
        self.width_entry = ttk.Entry(root)
        self.width_entry.pack(pady=5)

        # Convert Button
        ttk.Button(root, text="Convert Images", command=self.convert_images).pack(pady=20)

        # Status Label
        self.status_label = ttk.Label(root, text="")
        self.status_label.pack(pady=5)

    def select_input_folder(self):
        self.input_dir = filedialog.askdirectory(title="Select Input Folder")
        if self.input_dir:
            self.input_dir_label.config(text=self.input_dir)
            self.status_label.config(text="")

    def select_output_folder(self):
        self.output_dir = filedialog.askdirectory(title="Select Output Folder")
        if self.output_dir:
            self.output_dir_label.config(text=self.output_dir)
            self.status_label.config(text="")

    def convert_images(self):
        if not self.input_dir or not self.output_dir:
            self.status_label.config(text="Please select both input and output directories.", foreground="red")
            return

        output_format = self.format_var.get().upper()
        target_width_str = self.width_entry.get().strip()
        target_width = int(target_width_str) if target_width_str.isdigit() else None
        
        os.makedirs(self.output_dir, exist_ok=True)

        count = 0
        # Search for common image formats including HEIC/HEIF
        extensions = ('*.png', '*.jpg', '*.jpeg', '*.heic', '*.heif')
        files = []
        for ext in extensions:
            files.extend(glob.glob(os.path.join(self.input_dir, ext)))

        for file_path in files:
            try:
                # Image.open can now handle HEIC/HEIF due to register_heif_opener()
                img = Image.open(file_path)
                
                if target_width:
                    wpercent = (target_width / float(img.size[0]))
                    hsize = int((float(img.size[1]) * float(wpercent)))
                    img = img.resize((target_width, hsize), Image.Resampling.LANCZOS)

                if output_format == 'JPEG' and img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB') #

                base_name = os.path.splitext(os.path.basename(file_path))[0]
                output_filename = f"{base_name}_converted.{output_format.lower()}"
                output_path = os.path.join(self.output_dir, output_filename)

                img.save(output_path, output_format, quality=95)
                img.close()
                count += 1
            except Exception as e:
                print(f"Error processing file {file_path}: {e}")
                continue

        self.status_label.config(text=f"Conversion complete. Processed {count} images.", foreground="green")

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageConverterApp(root)
    root.mainloop()