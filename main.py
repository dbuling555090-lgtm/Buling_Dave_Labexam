
import tkinter as tk
from tkinter import messagebox
import mysql.connector
import hashlib
import re

# DATABASE CONNECTION
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="login"
    )


# MAIN WINDOW
root = tk.Tk()
root.title("Login System")
root.geometry("500x550")
root.configure(bg="#0B1020")
root.resizable(False, False)

# COLORS
BG = "#0B1020"
CARD = "#151D32"
PURPLE = "#8065F6"
WHITE = "#FFFFFF"
GRAY = "#98A5BD"


def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


def create_title(title):
    tk.Label(
        root,
        text="Login",
        font=("Arial", 25, "bold"),
        bg=BG,
        fg=PURPLE
    ).pack(pady=(35, 10))

    tk.Label(
        root,
        text=title,
        font=("Arial", 20, "bold"),
        bg=BG,
        fg=WHITE
    ).pack(pady=10)


# PASSWORD HASHING
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# REGISTRATION
def register_user():
    name = name_entry.get().strip()
    email = email_entry.get().strip()
    password = password_entry.get()
    confirm = confirm_entry.get()

    if not name or not email or not password or not confirm:
        messagebox.showerror("Error", "All fields are required!")
        return

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        messagebox.showerror("Error", "Invalid email address!")
        return

    if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        messagebox.showerror(
            "Error",
            "Password must have at least 8 characters, a letter and a number!"
        )
        return

    if password != confirm:
        messagebox.showerror("Error", "Passwords do not match!")
        return

    try:
        db = connect_db()
        cursor = db.cursor()

        sql = "INSERT INTO users (fullname, email, password) VALUES (%s, %s, %s)"
        values = (name, email, hash_password(password))

        cursor.execute(sql, values)
        db.commit()

        cursor.close()
        db.close()

        messagebox.showinfo("Success", "Account created successfully!")
        login_page()

    except mysql.connector.IntegrityError:
        messagebox.showerror("Error", "Email already exists!")

    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", str(error))


# LOGIN
def login_user():
    email = email_entry.get().strip()
    password = password_entry.get()

    if not email or not password:
        messagebox.showerror("Error", "Please fill in all fields!")
        return

    try:
        db = connect_db()
        cursor = db.cursor()

        sql = "SELECT fullname, password FROM users WHERE email = %s"
        cursor.execute(sql, (email,))
        user = cursor.fetchone()

        cursor.close()
        db.close()

        if user and user[1] == hash_password(password):
            dashboard(user[0])
        else:
            messagebox.showerror("Error", "Incorrect email or password!")

    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", str(error))


# REGISTRATION PAGE
def register_page():
    global name_entry, email_entry
    global password_entry, confirm_entry

    clear_screen()
    create_title("Create Account")

    card = tk.Frame(root, bg=CARD, padx=35, pady=20)
    card.pack(padx=35, fill="both")

    def add_field(label):
        tk.Label(
            card, text=label, bg=CARD,
            fg=WHITE, font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(8, 3))

        entry = tk.Entry(
            card, font=("Arial", 12),
            bg="#10182B", fg=WHITE,
            insertbackground=WHITE,
            relief="flat"
        )
        entry.pack(fill="x", ipady=9)
        return entry

    name_entry = add_field("Full Name")
    email_entry = add_field("Email Address")
    password_entry = add_field("Password")
    confirm_entry = add_field("Confirm Password")

    tk.Button(
        card, text="CREATE ACCOUNT",
        bg=PURPLE, fg=WHITE,
        font=("Arial", 11, "bold"),
        relief="flat", command=register_user
    ).pack(fill="x", pady=20, ipady=8)

    tk.Button(
        root, text="Already have an account? Login",
        bg=BG, fg=PURPLE,
        relief="flat", command=login_page
    ).pack(pady=15)


# LOGIN PAGE
def login_page():
    global email_entry, password_entry

    clear_screen()
    create_title("Welcome Back")

    card = tk.Frame(root, bg=CARD, padx=35, pady=30)
    card.pack(padx=35, pady=15, fill="both")

    tk.Label(
        card, text="Email Address",
        bg=CARD, fg=WHITE
    ).pack(anchor="w", pady=5)

    email_entry = tk.Entry(
        card, font=("Arial", 12),
        bg="#10182B", fg=WHITE,
        insertbackground=WHITE, relief="flat"
    )
    email_entry.pack(fill="x", ipady=10, pady=5)

    tk.Label(
        card, text="Password",
        bg=CARD, fg=WHITE
    ).pack(anchor="w", pady=5)

    password_entry = tk.Entry(
        card, show="*",
        font=("Arial", 12),
        bg="#10182B", fg=WHITE,
        insertbackground=WHITE, relief="flat"
    )
    password_entry.pack(fill="x", ipady=10, pady=5)

    tk.Button(
        card, text="LOGIN",
        bg=PURPLE, fg=WHITE,
        font=("Arial", 11, "bold"),
        relief="flat", command=login_user
    ).pack(fill="x", pady=25, ipady=8)

    tk.Button(
        root, text="Don't have an account? Register",
        bg=BG, fg=PURPLE,
        relief="flat", command=register_page
    ).pack(pady=15)


# DASHBOARD
def dashboard(name):
    clear_screen()

    create_title("Dashboard")

    tk.Label(
        root,
        text=f"Welcome, {name}!",
        bg=BG, fg=WHITE,
        font=("Arial", 20, "bold")
    ).pack(pady=50)

    tk.Label(
        root,
        text="You have successfully logged in.",
        bg=BG, fg=GRAY,
        font=("Arial", 12)
    ).pack(pady=10)

    tk.Button(
        root, text="LOGOUT",
        bg=PURPLE, fg=WHITE,
        font=("Arial", 11, "bold"),
        relief="flat", command=login_page
    ).pack(pady=40, ipadx=40, ipady=10)


# START PROGRAM
login_page()
root.mainloop()
