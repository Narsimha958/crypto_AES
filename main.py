# app.py

import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from cryptography.fernet import Fernet, InvalidToken
from PIL import Image, ImageTk
from db import save_to_db, get_from_db, get_all_docs

# UI Colors
BG_COLOR = "#1e1e1e"
BTN_COLOR = "#0055aa"
FG_COLOR = "white"

def generate_key():
    return Fernet.generate_key()

def encrypt_file():
    filepath = filedialog.askopenfilename()
    if not filepath:
        return

    try:
        key = generate_key()
        f = Fernet(key)

        with open(filepath, 'rb') as file:
            data = file.read()
        encrypted = f.encrypt(data)

        enc_path = filepath + ".enc"
        with open(enc_path, 'wb') as file:
            file.write(encrypted)

        save_to_db(os.path.basename(filepath), key, encrypted)
        messagebox.showinfo("Success", f"Encrypted and saved to DB:\n{enc_path}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def decrypt_file():
    filepath = filedialog.askopenfilename(filetypes=[("Encrypted files", "*.enc")])
    if not filepath:
        return

    try:
        filename = os.path.basename(filepath).replace(".enc", "")
        doc = get_from_db(filename)

        if not doc:
            messagebox.showerror("Error", "No record found in DB.")
            return

        key = doc["key"].encode()
        encrypted_data = doc["encrypted_data"]
        f = Fernet(key)

        decrypted = f.decrypt(encrypted_data)

        ext = os.path.splitext(filename)[1]
        output_path = filepath.replace(".enc", f"_decrypted{ext or '.bin'}")

        with open(output_path, 'wb') as file:
            file.write(decrypted)

        save_to_db(filename, key, encrypted_data, decrypted)

        # Show image preview
        if ext.lower() in ['.png', '.jpg', '.jpeg', '.bmp']:
            preview = tk.Toplevel(root)
            preview.title("Image Preview")
            img = Image.open(output_path)
            img = img.resize((300, 300))
            img_tk = ImageTk.PhotoImage(img)
            lbl = tk.Label(preview, image=img_tk)
            lbl.image = img_tk
            lbl.pack()
        else:
            messagebox.showinfo("Success", f"File decrypted:\n{output_path}")

    except InvalidToken:
        messagebox.showerror("Error", "Invalid key or corrupted file.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def show_db_files():
    win = tk.Toplevel(root)
    win.title("Database Files")
    win.geometry("600x400")

    text = scrolledtext.ScrolledText(win, wrap=tk.WORD, font=("Consolas", 10))
    text.pack(expand=True, fill=tk.BOTH)

    docs = get_all_docs()
    for doc in docs:
        for k, v in doc.items():
            if isinstance(v, str) and len(v) > 100:
                v = v[:100] + "... (truncated)"
            text.insert(tk.END, f"{k}: {v}\n")
        text.insert(tk.END, "-" * 60 + "\n")

# GUI Setup
root = tk.Tk()
root.title("AES File Encryptor")
root.geometry("400x320")
root.config(bg=BG_COLOR)

tk.Label(root, text="Fernet File Encryptor", font=("Arial", 16), bg=BG_COLOR, fg=FG_COLOR).pack(pady=20)

tk.Button(root, text="🔒 Encrypt File", command=encrypt_file, width=30, bg=BTN_COLOR, fg=FG_COLOR, font=("Arial", 12)).pack(pady=10)
tk.Button(root, text="🔓 Decrypt File", command=decrypt_file, width=30, bg=BTN_COLOR, fg=FG_COLOR, font=("Arial", 12)).pack(pady=10)
tk.Button(root, text="📁 View Stored Files", command=show_db_files, width=30, bg=BTN_COLOR, fg=FG_COLOR, font=("Arial", 12)).pack(pady=10)

root.mainloop()
