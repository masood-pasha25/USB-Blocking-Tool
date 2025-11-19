from tkinter import simpledialog, messagebox, Tk, Label, Button
import tkinter as tk
import json
import os
import platform
import subprocess

USER_DATA_FILE = "user_credentials.json"

# Load user data from a JSON file
def load_user_data():
    if not os.path.exists(USER_DATA_FILE):
        return {}
    with open(USER_DATA_FILE, "r") as file:
        return json.load(file)

# Save user data to a JSON file
def save_user_data(data):
    with open(USER_DATA_FILE, "w") as file:
        json.dump(data, file)

# Authenticate user credentials
def authenticate_user(username, password):
    user_data = load_user_data()
    return username in user_data and user_data[username]['password'] == password

# Register a new user
def register_user(username, password, security_question, security_answer):
    user_data = load_user_data()
    if username in user_data:
        return False  # Username already exists
    user_data[username] = {
        "password": password,
        "security_question": security_question,
        "security_answer": security_answer
    }
    save_user_data(user_data)
    return True

# Recover password using the security question
def recover_password(username, answer):
    user_data = load_user_data()
    if username in user_data and user_data[username]['security_answer'] == answer:
        return user_data[username]['password']
    return None

# Functions to block USB storage on Windows
def block_usb_windows():
    try:
        import winreg as reg
        usb_stor_key = r"SYSTEM\CurrentControlSet\Services\USBSTOR"
        key = reg.OpenKey(reg.HKEY_LOCAL_MACHINE, usb_stor_key, 0, reg.KEY_SET_VALUE)
        reg.SetValueEx(key, "Start", 0, reg.REG_DWORD, 4)
        reg.CloseKey(key)
        messagebox.showinfo("Action", "USB storage access has been blocked on Windows.")
    except PermissionError:
        messagebox.showerror("Permission Denied", "Please run the script as administrator.")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")

def unblock_usb_windows():
    try:
        import winreg as reg
        usb_stor_key = r"SYSTEM\CurrentControlSet\Services\USBSTOR"
        key = reg.OpenKey(reg.HKEY_LOCAL_MACHINE, usb_stor_key, 0, reg.KEY_SET_VALUE)
        reg.SetValueEx(key, "Start", 0, reg.REG_DWORD, 3)
        reg.CloseKey(key)
        messagebox.showinfo("Action", "USB storage access has been unblocked on Windows.")
    except PermissionError:
        messagebox.showerror("Permission Denied", "Please run the script as administrator.")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")

# Functions to block USB storage on Linux
def block_usb_linux():
    try:
        subprocess.run(['sudo', 'modprobe', '-r', 'usb_storage'], check=True)
        messagebox.showinfo("Action", "USB storage access has been blocked on Linux.")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Linux Error", f"An error occurred: {str(e)}")
    except FileNotFoundError:
        messagebox.showerror("Linux Error", "'modprobe' command not found.")

def unblock_usb_linux():
    try:
        subprocess.run(['sudo', 'modprobe', 'usb_storage'], check=True)
        messagebox.showinfo("Action", "USB storage access has been unblocked on Linux.")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Linux Error", f"An error occurred: {str(e)}")
    except FileNotFoundError:
        messagebox.showerror("Linux Error", "'modprobe' command not found.")

# Functions to block USB storage on macOS
def block_usb_macos():
    try:
        subprocess.run(['sudo', 'kextunload', '-b', 'com.apple.iokit.IOUSBMassStorageClass'], check=True)
        messagebox.showinfo("Action", "USB storage access has been blocked on macOS.")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("macOS Error", f"An error occurred: {str(e)}")

def unblock_usb_macos():
    try:
        subprocess.run(['sudo', 'kextload', '-b', 'com.apple.iokit.IOUSBMassStorageClass'], check=True)
        messagebox.showinfo("Action", "USB storage access has been unblocked on macOS.")
    except subprocess.CalledProcessError as e:
        messagebox.showerror("macOS Error", f"An error occurred: {str(e)}")


class USBApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("USB Storage Blocking App")
        self.root.geometry("400x350")
        self.current_user = None

        # Check if registration is needed
        if not load_user_data():
            self.show_registration_screen1()  # Show registration first if no users exist
        else:
            self.show_login_screen()

        self.root.mainloop()

    def show_login_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="Login", font=("Helvetica", 20)).pack(pady=20)

        tk.Label(self.root, text="Username:").pack()
        self.username_entry = tk.Entry(self.root)
        self.username_entry.pack()

        tk.Label(self.root, text="Password:").pack()
        self.password_entry = tk.Entry(self.root, show="*")
        self.password_entry.pack()

        tk.Button(self.root, text="Login", command=self.login).pack(pady=10)
        tk.Button(self.root, text="Forgot Password", command=self.show_forgot_password_screen).pack(pady=10)

    def show_main_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text=f"Welcome, {self.current_user}!", font=("Helvetica", 20)).pack(pady=20)

        tk.Button(self.root, text="Enable USB Storage Blocking", command=self.enable_usb).pack(pady=10)
        tk.Button(self.root, text="Disable USB Storage Blocking", command=self.disable_usb).pack(pady=10)

        # Add Register button if JSON already exists
        if os.path.exists(USER_DATA_FILE):
            tk.Button(self.root, text="Register", command=self.show_registration_screen2).pack(pady=10)

    def enable_usb(self):
        system = platform.system()
        if system == "Windows":
            block_usb_windows()
        elif system == "Linux":
            block_usb_linux()
        elif system == "Darwin":
            block_usb_macos()

    def disable_usb(self):
        system = platform.system()
        if system == "Windows":
            unblock_usb_windows()
        elif system == "Linux":
            unblock_usb_linux()
        elif system == "Darwin":
            unblock_usb_macos()

    def register(self):
        username = self.reg_username.get()
        password = self.reg_password.get()
        question = self.security_question.get()
        answer = self.security_answer.get()

        if register_user(username, password, question, answer):
            messagebox.showinfo("Success", "User registered successfully")
            self.show_login_screen()
        else:
            messagebox.showerror("Error", "Username already exists")


    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if authenticate_user(username, password):
            self.current_user = username
            self.show_main_screen()
        else:
            messagebox.showerror("Authentication Failed", "Invalid username or password")
    # Forgot Password UI method

    def show_registration_screen1(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="Register", font=("Helvetica", 20)).pack(pady=20)

        tk.Label(self.root, text="Username:").pack()
        self.reg_username = tk.Entry(self.root)
        self.reg_username.pack()

        tk.Label(self.root, text="Password:").pack()
        self.reg_password = tk.Entry(self.root, show="*")
        self.reg_password.pack()

        tk.Label(self.root, text="Security Question:").pack()
        self.security_question = tk.Entry(self.root)
        self.security_question.pack()

        tk.Label(self.root, text="Security Answer:").pack()
        self.security_answer = tk.Entry(self.root)
        self.security_answer.pack()

        tk.Button(self.root, text="Register", command=self.register).pack(pady=10)

    def show_registration_screen2(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="Register", font=("Helvetica", 20)).pack(pady=20)

        tk.Label(self.root, text="Username:").pack()
        self.reg_username = tk.Entry(self.root)
        self.reg_username.pack()

        tk.Label(self.root, text="Password:").pack()
        self.reg_password = tk.Entry(self.root, show="*")
        self.reg_password.pack()

        tk.Label(self.root, text="Security Question:").pack()
        self.security_question = tk.Entry(self.root)
        self.security_question.pack()

        tk.Label(self.root, text="Security Answer:").pack()
        self.security_answer = tk.Entry(self.root)
        self.security_answer.pack()

        tk.Button(self.root, text="Register", command=self.register).pack(pady=10)
        tk.Button(self.root, text="Back", command=self.show_login_screen).pack(pady=10)


    def register(self):
        username = self.reg_username.get()
        password = self.reg_password.get()
        question = self.security_question.get()
        answer = self.security_answer.get()

        if register_user(username, password, question, answer):
            messagebox.showinfo("Success", "User registered successfully")
            self.show_login_screen()
        else:
            messagebox.showerror("Error", "Username already exists")


    def show_forgot_password_screen(self):
        username = tk.simpledialog.askstring("Forgot Password", "Enter your Username:")

        if not username:
            return

        user_data = load_user_data()

        if username in user_data:
            answer = tk.simpledialog.askstring("Security Question", f"{user_data[username]['security_question']}")
            if answer == user_data[username]['security_answer']:
                password = user_data[username]['password']
                messagebox.showinfo("Password Recovery", f"Your password is: {password}")
            else:
                messagebox.showerror("Failed", "Incorrect Answer to Security Question")
        else:
            messagebox.showerror("Not Found", "Username does not exist")
            



# Run the application
app = USBApp()