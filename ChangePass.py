
import os
import sys
import pyodbc
import tkinter as tk
from datetime import date
from tkinter import ttk, filedialog
from tkinter import messagebox
import ttkbootstrap as tb
import subprocess

def open_change_pass():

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
                sql_data = [list(row) for row in rows]
                return sql_data
            elif state == 'update':
                cursor.execute(query, (new_pass.get().encode().hex(), username.get()))
                conn.commit()
            conn.close()
            cursor.close()
        except Exception as e:
            print(e)

    # ---------- CHECK OLD PASSWORD ---------->
    def old_login_check():
        failed_msg = "Invalid Old Password\n\nDouble-check your old password for typos, ensure Caps Lock isn't on!"
        try:
            query = f"SELECT * FROM Np_Onboarding_User_Data WHERE User_ID = '{username.get()}'"
            xpass = sql_execute(query, 'check')[0][1]
            if xpass == old_pass.get().encode().hex():
                return True
            else:
                messagebox.showerror("Invalid Old Password", failed_msg, parent=root)
                return False
        except Exception as e:
            messagebox.showerror("Invalid Old Password", failed_msg, parent=root)
            return False

    # ---------- CHECK OLD PASSWORD ---------->
    def reset_pass(event=None):
        if old_login_check() == True:
            if new_pass.get() == conf_pass.get():
                if len(new_pass.get()) < 5:
                    messagebox.showwarning("Short password", "Minimum 5 characters required", parent=root)
                else:
                    query = "UPDATE Np_Onboarding_User_Data SET Password = ? WHERE User_ID = ?;"
                    sql_execute(query, 'update')
                    messagebox.showinfo("Success", "Password changed successfully!", parent=root)
                    root.destroy()
            else:
                messagebox.showerror("Error", "New Password and Confirm Password do not match!", parent=root)


    # ---------- SYSTEM USER NAME ---------->
    entry_vars = []
    user_name = os.getlogin()

    # ---------- MAIN ---------->
    root = tk.Toplevel()
    root.title("NP Onboarding - Change Password")
    root.geometry(f"400x252")
    root.minsize(400, 252)
    root.columnconfigure(0, weight=1)
    root.configure(bg="#000000")  # <- Black
    # root.resizable(False, False)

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
    head = ttk.Label(root, text='Change Password 🛠', background='#3E3B4F', anchor="center", font=("Arial", 14))
    head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=3)

    # ---------- MAIN FRAME ---------->
    main_frame = ttk.Frame(root)
    main_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=0)
    main_frame.columnconfigure([1, 2], weight=1)

    # ---------- USER NAME ---------->
    username_lbl = ttk.Label(main_frame, text='User name:', font=("Arial", 10), bootstyle="light")
    username_lbl.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

    var = tk.StringVar(value=user_name)
    entry_vars.append(var)
    username = ttk.Entry(main_frame, textvariable=var, state='readonly')
    username.grid(row=0, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- OLD PASSWORD ---------->
    old_pass_lbl = ttk.Label(main_frame, text='Old Password:', font=("Arial", 10), bootstyle="light")
    old_pass_lbl.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

    password_var = tk.StringVar()
    old_pass = ttk.Entry(main_frame, textvariable=password_var, show="●")
    old_pass.grid(row=1, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- NEW PASSWORD ---------->
    new_pass_lbl = ttk.Label(main_frame, text='New Password:', font=("Arial", 10), bootstyle="light")
    new_pass_lbl.grid(row=2, column=0, padx=5, pady=5, sticky="ew")

    password_var = tk.StringVar()
    new_pass = ttk.Entry(main_frame, textvariable=password_var, show="●")
    new_pass.grid(row=2, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- CONFIRM PASSWORD ---------->
    conf_pass_lbl = ttk.Label(main_frame, text='Confirm Password:', font=("Arial", 10), bootstyle="light")
    conf_pass_lbl.grid(row=3, column=0, padx=5, pady=5, sticky="ew")

    password_var = tk.StringVar()
    conf_pass = ttk.Entry(main_frame, textvariable=password_var, show="●")
    conf_pass.grid(row=3, column=1, padx=5, pady=5, columnspan=2, sticky='ew')
    conf_pass.bind("<Return>", reset_pass)

    # ---------- SUBMIT ---------->
    login = ttk.Button(main_frame, text='Change Password', command=reset_pass)
    login.grid(row=4, column=1, padx=5, pady=5, columnspan=3, sticky='ew')

    root.mainloop()
