import tkinter as tk
from tkinter import filedialog, messagebox
from pypdf import PdfWriter
import os
from pdf2image import convert_from_path
from PIL import Image

class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Merger")
        self.root.geometry("600x400")

        self.pdf_files = []

        frame = tk.Frame(root)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.listbox = tk.Listbox(frame, selectmode=tk.SINGLE)
        self.listbox.pack(fill="both", expand=True)

        btn_frame = tk.Frame(root)
        btn_frame.pack(fill="x", padx=10, pady=5)

        tk.Button(
            btn_frame,
            text="Add PDFs",
            command=self.add_pdfs
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Remove Selected",
            command=self.remove_selected
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Move Up",
            command=self.move_up
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Move Down",
            command=self.move_down
        ).pack(side="left", padx=5)

        tk.Button(
            root,
            text="Merge PDFs",
            command=self.merge_pdfs,
            height=2
        ).pack(fill="x", padx=10, pady=10)

        # spacer
        tk.Label(btn_frame, text="     ").pack(side="left")

        tk.Button(
            btn_frame,
            text="PDF → JPG",
            command=self.pdf_to_jpg
        ).pack(side="right", padx=5)

        tk.Button(
            btn_frame,
            text="JPG → PDF",
            command=self.jpg_to_pdf
        ).pack(side="right", padx=5)

    def add_pdfs(self):
        files = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF Files", "*.pdf")]
        )

        for file in files:
            if file not in self.pdf_files:
                self.pdf_files.append(file)
                self.listbox.insert(tk.END, file)

    def remove_selected(self):
        selection = self.listbox.curselection()
        if not selection:
            return

        index = selection[0]
        self.listbox.delete(index)
        self.pdf_files.pop(index)

    def move_up(self):
        selection = self.listbox.curselection()
        if not selection:
            return

        index = selection[0]
        if index == 0:
            return

        self.pdf_files[index], self.pdf_files[index - 1] = (
            self.pdf_files[index - 1],
            self.pdf_files[index],
        )

        self.refresh_listbox()
        self.listbox.selection_set(index - 1)

    def move_down(self):
        selection = self.listbox.curselection()
        if not selection:
            return

        index = selection[0]
        if index >= len(self.pdf_files) - 1:
            return

        self.pdf_files[index], self.pdf_files[index + 1] = (
            self.pdf_files[index + 1],
            self.pdf_files[index],
        )

        self.refresh_listbox()
        self.listbox.selection_set(index + 1)

    def refresh_listbox(self):
        self.listbox.delete(0, tk.END)

        for file in self.pdf_files:
            self.listbox.insert(tk.END, file)

    def merge_pdfs(self):
        if not self.pdf_files:
            messagebox.showwarning(
                "Warning",
                "Please add at least one PDF."
            )
            return

        output_file = filedialog.asksaveasfilename(
            title="Save merged PDF",
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if not output_file:
            return

        try:
            merger = PdfWriter()

            for pdf in self.pdf_files:
                merger.append(pdf)

            with open(output_file, "wb") as f:
                merger.write(f)

            merger.close()

            messagebox.showinfo(
                "Success",
                f"Merged PDF saved:\n{output_file}"
            )

        except Exception as e:
            messagebox.showerror(
                "Error",
                str(e)
            )

    def pdf_to_jpg(self):
        pdf_files = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if not pdf_files:
            return

        try:
            for pdf_file in pdf_files:

                pdf_name = os.path.splitext(
                    os.path.basename(pdf_file)
                )[0]

                output_folder = os.path.join(
                    os.path.dirname(pdf_file),
                    pdf_name + "_images"
                )

                os.makedirs(output_folder, exist_ok=True)

                pages = convert_from_path(pdf_file)

                for page_num, page in enumerate(pages, start=1):
                    output_path = os.path.join(
                        output_folder,
                        f"page_{page_num}.jpg"
                    )

                    page.save(output_path, "JPEG")

            messagebox.showinfo(
                "Success",
                "PDF(s) converted to JPG successfully."
            )

        except Exception as e:
            messagebox.showerror(
                "Error",
                str(e)
            )

    def jpg_to_pdf(self):
        image_files = filedialog.askopenfilenames(
            title="Select JPG files",
            filetypes=[
                ("JPEG Files", "*.jpg *.jpeg")
            ]
        )

        if not image_files:
            return

        output_file = filedialog.asksaveasfilename(
            title="Save PDF",
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if not output_file:
            return

        try:
            images = []

            for image_file in image_files:
                img = Image.open(image_file)

                if img.mode != "RGB":
                    img = img.convert("RGB")

                images.append(img)

            images[0].save(
                output_file,
                save_all=True,
                append_images=images[1:]
            )

            messagebox.showinfo(
                "Success",
                f"PDF saved:\n{output_file}"
            )

        except Exception as e:
            messagebox.showerror(
                "Error",
                str(e)
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = PDFMergerApp(root)
    root.mainloop()