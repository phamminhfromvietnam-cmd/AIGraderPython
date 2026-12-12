import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, scrolledtext
from PIL import Image, ImageTk
from google import genai

MODEL_ID = "gemini-3.5-flash-lite"
PROMPT_FILE = Path("config/math.txt")

selected_file_path: Path | None = None
selected_image: Image.Image | None = None


def get_client() -> genai.Client:
    key = api_entry.get().strip() or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise ValueError("Enter a Gemini API key or set GEMINI_API_KEY.")
    return genai.Client(api_key=key)


def open_file() -> None:
    global selected_file_path, selected_image

    file_path = filedialog.askopenfilename(
        title="Select a file",
        filetypes=(("Image files", "*.jpg;*.jpeg;*.png"), ("All files", "*.*")),
    )
    if not file_path:
        return

    path = Path(file_path)
    if path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        result_box.delete("1.0", tk.END)
        result_box.insert(tk.END, f"Unsupported file type: {path.suffix}")
        return

    img = Image.open(path)
    selected_file_path = path
    selected_image = img
    file_label.config(text=str(path))

    preview = img.copy()
    preview.thumbnail((220, 140))
    photo = ImageTk.PhotoImage(preview)
    preview_label.config(image=photo, text="")
    preview_label.image = photo


def submit_response() -> None:
    if selected_image is None:
        result_box.delete("1.0", tk.END)
        result_box.insert(tk.END, "Please select an image file first.")
        return

    try:
        prompt_text = PROMPT_FILE.read_text(encoding="utf-8")
        client = get_client()
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=[prompt_text, selected_image],
        )
        output = response.text or "No text returned."
    except Exception as exc:
        output = f"Error: {exc}"

    result_box.delete("1.0", tk.END)
    result_box.insert(tk.END, output)


def process_file() -> None:
    if selected_file_path is not None:
        print(f"Grading file: {selected_file_path}")
        submit_response()
    else:
        print("Please select a file first.")
        result_box.delete("1.0", tk.END)
        result_box.insert(tk.END, "Please select a file first.")


root = tk.Tk()
root.title("Automatic Grader")
root.geometry("800x520")

tk.Label(root, text="AIzaSyDEmddY5ockaC5wRnvoQB7dNXBlucwzGj0").pack(pady=(8, 0))
api_entry = tk.Entry(root, width=55, show="*")
api_entry.pack(pady=(2, 8))

tk.Button(root, text="Choose a File", command=open_file).pack()
file_label = tk.Label(root, text="No file selected")
file_label.pack(pady=4)

preview_label = tk.Label(root)
preview_label.pack(pady=4)

tk.Button(root, text="Grade Submission", command=process_file).pack(pady=6)

result_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=90, height=14)
result_box.pack(padx=12, pady=(4, 12), fill=tk.BOTH, expand=True)

root.mainloop()
