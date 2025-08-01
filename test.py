import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from fpdf import FPDF


def fetch_info(event=None):
    url = entry_url.get().strip()
    if not url:
        messagebox.showwarning("Input Required", "Please enter a URL.")
        return

    parsed_url = urlparse(url)
    if not parsed_url.scheme:
        url = "http://" + url

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        output_text.configure(state="normal")
        output_text.delete(1.0, tk.END)

        content_lines.clear()

        # Title
        title = soup.title.string.strip() if soup.title and soup.title.string else "No title found"
        output_text.insert(tk.END, f"[+] Title:\n", "header")
        output_text.insert(tk.END, f"{title}\n\n")
        content_lines.append(f"[+] Title:\n{title}\n")

        # Headers
        output_text.insert(tk.END, "[+] HTTP Headers:\n", "header")
        content_lines.append("[+] HTTP Headers:\n")
        for key, value in response.headers.items():
            line = f"{key}: {value}"
            output_text.insert(tk.END, line + "\n")
            content_lines.append(line + "\n")
        output_text.insert(tk.END, "\n")
        content_lines.append("\n")

        # Links
        output_text.insert(tk.END, "[+] Links Found:\n", "header")
        content_lines.append("[+] Links Found:\n")
        for link in soup.find_all('a', href=True):
            full_link = urljoin(url, link['href'])
            output_text.insert(tk.END, f"{full_link}\n")
            content_lines.append(f"{full_link}\n")
        output_text.insert(tk.END, "\n")
        content_lines.append("\n")

        # Images
        output_text.insert(tk.END, "[+] Images Found:\n", "header")
        content_lines.append("[+] Images Found:\n")
        for img in soup.find_all('img', src=True):
            full_img = urljoin(url, img['src'])
            output_text.insert(tk.END, f"{full_img}\n")
            content_lines.append(f"{full_img}\n")

        output_text.configure(state="disabled")
        status_var.set("Fetch completed successfully.")

    except requests.RequestException as e:
        messagebox.showerror("Error", f"Failed to fetch info:\n{str(e)}")
        status_var.set("Failed to fetch.")


def clear_output():
    output_text.configure(state="normal")
    output_text.delete(1.0, tk.END)
    output_text.configure(state="disabled")
    status_var.set("Output cleared.")
    content_lines.clear()


def save_as_pdf():
    if not content_lines:
        messagebox.showinfo("No Content", "There is nothing to save.")
        return

    file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
    if not file_path:
        return

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for line in content_lines:
        pdf.multi_cell(0, 10, line)
    pdf.output(file_path)
    status_var.set(f"Saved to {file_path}")


# GUI Setup
window = tk.Tk()
window.title("Enhanced Web Info Tool")
window.geometry("800x700")
window.resizable(False, False)
window.configure(bg="#f0f4fc")

style = ttk.Style()
style.theme_use("default")
style.configure("TButton", font=("Arial", 11), padding=6)
style.configure("TLabel", font=("Arial", 12), background="#f0f4fc")

content_lines = []

# Input Frame
input_frame = ttk.Frame(window, padding="10")
input_frame.pack(fill="x")

label_url = ttk.Label(input_frame, text="Enter URL:")
label_url.pack(side="left", padx=(0, 10))

entry_url = ttk.Entry(input_frame, width=60)
entry_url.pack(side="left", fill="x", expand=True)
entry_url.bind("<Return>", fetch_info)

btn_fetch = ttk.Button(input_frame, text="Fetch Info", command=fetch_info)
btn_fetch.pack(side="left", padx=5)

btn_clear = ttk.Button(input_frame, text="Clear", command=clear_output)
btn_clear.pack(side="left", padx=5)

btn_save = ttk.Button(input_frame, text="Save as PDF", command=save_as_pdf)
btn_save.pack(side="left")

# Output Area
output_text = scrolledtext.ScrolledText(window, wrap=tk.WORD, width=95, height=30, font=("Courier", 10), borderwidth=2, relief="sunken", bg="#eaf2fb")
output_text.tag_config("header", foreground="#0a58ca", font=("Courier", 10, "bold"))
output_text.configure(state="disabled")
output_text.pack(padx=10, pady=5, fill="both", expand=True)

# Status Bar
status_var = tk.StringVar(value="Ready.")
status_bar = ttk.Label(window, textvariable=status_var, relief="sunken", anchor="w", padding="5")
status_bar.pack(side="bottom", fill="x")

window.mainloop()
