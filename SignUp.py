
import os
import sys
import pyodbc
import tkinter as tk
from datetime import date
from tkinter import ttk, filedialog
from tkinter import messagebox
import ttkbootstrap as tb
import subprocess

def open_signup():

    # ---------- SQL SERVER FUNCTION ---------->
    def sql_execute(query, state):
        try:
            conn = pyodbc.connect(
                "DRIVER={SQL Server};"
                "SERVER=P2.PHA.advantmed.com;"
                "DATABASE=PHAAnalytics;"
                "Trusted_Connection=yes;"
            )
            cursor = conn.cursor()
            if state == 'check':
                cursor.execute(query)
                rows = cursor.fetchall()
                if len(rows) > 0:
                    failed_msg = f"User '{username.get()}' already exists"
                    messagebox.showwarning("User already exists", failed_msg, parent=root)
                    return False
                else:
                    return True
            elif state == 'add':
                crypt_pass = new_pass.get().encode().hex()
                cursor.execute(query, (username.get(), crypt_pass, job_role.get()))
                conn.commit()
            cursor.close()
            conn.close()
        except Exception as e:
            messagebox.showinfo("Error:", e, parent=root)

    # ---------- SIGNUP FUNCTION ---------->
    def signup():
        if new_pass.get() == conf_pass.get():
            if len(new_pass.get()) < 5:
                messagebox.showwarning("Minimum of 5 characters is required",  "A minimum of 5 characters is required for the password.", parent=root)
                signup_user = False
            elif job_role.get() == "":
                messagebox.showwarning("Select Job Role",  "Kindly select the Job Role first.", parent=root)
                signup_user = False
            else:
                signup_user = True
        else:
            messagebox.showerror("Password Error", "Password and Confirm Password do not match!", parent=root)
            signup_user = False
        if signup_user == True:
            query = f"SELECT * FROM Np_Onboarding_User_Data WHERE User_ID = '{username.get()}'"
            if sql_execute(query, 'check') == True:  # <-- User already exists or not
                query = "INSERT INTO Np_Onboarding_User_Data (User_ID, Password, Job_Role) VALUES (?, ?, ?)"
                sql_execute(query, 'add')  # <-- New user data upload in SQL
                submit_msg = "Your signup request has been successfully submitted. Please contact your manager for approval."
                messagebox.showinfo('Signup request submitted', submit_msg, parent=root)
                root.destroy()


    # ---------- SYSTEM USER NAME ---------->
    entry_vars = []
    user_name = os.getlogin()

    # ---------- MAIN ---------->
    root = tk.Toplevel()
    root.title("NP Onboarding - Signup")
    root.geometry(f"400x255")
    root.minsize(400, 255)
    root.columnconfigure(0, weight=1)
    root.configure(bg="#000000")  # <- Black
    #root.resizable(False, False)

    # ---------- LOGO ---------->
    try:
        if hasattr(sys, '_MEIPASS'):
            icon_path = os.path.join(sys._MEIPASS, 'logo.ico')  # for PyInstaller
        else:
            icon_path = 'logo.ico'
        root.iconbitmap(icon_path)
    except Exception as e:
        print(e)

    # ---------- HEADER ---------->
    head = ttk.Label(root, text='Signup - Create new user', background='#3E3B4F', anchor="center", font=("Arial", 14))
    head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=3)

    # ---------- MAIN FRAME ---------->
    main_frame = ttk.Frame(root)
    main_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=0)
    main_frame.columnconfigure(1, weight=1)

    # ---------- USER NAME ---------->
    username_lbl = ttk.Label(main_frame, text='User Name:', font=("Arial", 10), bootstyle="light")
    username_lbl.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

    var = tk.StringVar(value=user_name)
    entry_vars.append(var)
    username = ttk.Entry(main_frame, textvariable=var, state='readonly')
    username.grid(row=0, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- PASSWORD ---------->
    new_pass_lbl = ttk.Label(main_frame, text='Password:', font=("Arial", 10), bootstyle="light")
    new_pass_lbl.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

    new_pass = ttk.Entry(main_frame, show="●")
    new_pass.grid(row=1, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- CONFIRM PASSWORD ---------->
    conf_pass_lbl = ttk.Label(main_frame, text='Confirm Password:', font=("Arial", 10), bootstyle="light")
    conf_pass_lbl.grid(row=2, column=0, padx=5, pady=5, sticky="ew")

    conf_pass = ttk.Entry(main_frame, show="●")
    conf_pass.grid(row=2, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- JOB ROLE ---------->
    job_role_lbl = ttk.Label(main_frame, text='Select Your Job Role:', font=("Arial", 10), bootstyle="light")
    job_role_lbl.grid(row=3, column=0, padx=5, pady=5, sticky="ew")

    job_role_ls = ['HRBP', 'Onboarding', 'Credentialing', 'Procurement', 'Provider Support', 'Trainer', 'Admin', 'Read Only']
    job_role = ttk.Combobox(main_frame, values=job_role_ls, state='readonly')
    job_role.grid(row=3, column=1, padx=5, pady=5, sticky='ew')

    # ---------- SUBMIT ---------->
    login = ttk.Button(main_frame, text='Submit', command=signup)
    login.grid(row=4, column=1, padx=5, pady=5, columnspan=3, sticky='ew')

    root.mainloop()
