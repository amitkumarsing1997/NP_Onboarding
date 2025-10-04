
import os
import re
import sys
import pyodbc
import subprocess
import tkinter as tk
import ttkbootstrap as tb
from datetime import date
from tkinter import messagebox
from tkinter import ttk, filedialog
import tkinter.font as tkfont
from tkinter import Button
import calendar
from datetime import datetime

def open_add_new_np(rec_np_add_by, get_npid_npnames):

    # ---------- SQL SERVER FUNCTION ---------->
    def sql_execute():
        if np_id.get() == "" or np_name.get() == "":
            messagebox.showwarning("Empty Value", "Please enter the data to continue.", parent=root)
        elif bool(re.search(r"^(\d+)$", np_id.get())) == False:
            messagebox.showwarning("Data Type Error", "Please enter the NP ID in the numeric format", parent=root)
        else:
            try:
                conn = pyodbc.connect(
                    "DRIVER={SQL Server};"
                    "SERVER=P2.PHA.advantmed.com;"
                    "DATABASE=PHAAnalytics;"
                    "Trusted_Connection=yes;"
                )
                cursor = conn.cursor()
                cursor.execute(f"SELECT * FROM Np_onboarding_NP_Detials WHERE Emp_Id = '{np_id.get()}' OR New_Emp_Id = '{np_id.get()}'")
                rows = cursor.fetchall()
                if len(rows) > 0:
                    failed_msg = f"NP ID '{np_id.get()}' already exists in the database with NP name '{rows[0][1]}'"
                    messagebox.showwarning('NP already exists', failed_msg, parent=root)
                else:
                    query = """
                            INSERT INTO Np_onboarding_NP_Detials 
                                (Created_By, Emp_Id, NP_Name)
                            VALUES
                                (?, ?, ?)"""
                    cursor.execute(query, (username.get(), np_id.get(), np_name.get()))
                    conn.commit()
                    cursor.close()
                    conn.close()
                    get_npid_npnames()  # <- Update home page search box
                    messagebox.showinfo("New NP Added", "New NP Created successfully")
                    root.destroy()
            except Exception as e:
                messagebox.showerror('ERROR!', str(e))


    # ---------- SYSTEM USER NAME ---------->
    entry_vars = []

    # ---------- MAIN ---------->
    root = tk.Toplevel()
    root.title("NP Onboarding - Add New NP")
    root.geometry(f"400x212")
    root.columnconfigure(0, weight=1)
    root.configure(bg="#000000")  # <- Black
    root.minsize(400, 212)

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
    head = ttk.Label(root, text='Add New NP', background='#3E3B4F', anchor="center", font=("Arial", 14))
    head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=3)

    # ---------- MAIN FRAME ---------->
    main_frame = ttk.Frame(root)
    main_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=0)
    main_frame.columnconfigure(1, weight=1)

    # ---------- NP ADD BY ---------->
    username_lbl = ttk.Label(main_frame, text='NP add by:', font=("Arial", 10), bootstyle="light")
    username_lbl.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

    var = tk.StringVar(value=rec_np_add_by)
    entry_vars.append(var)
    username = ttk.Entry(main_frame, textvariable=var, state='readonly')
    username.grid(row=0, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- NP ID ---------->
    np_id_lbl = ttk.Label(main_frame, text='NP ID:', font=("Arial", 10), bootstyle="light")
    np_id_lbl.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

    np_id = ttk.Entry(main_frame)
    np_id.grid(row=1, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- NP NAME ---------->
    np_name_lbl = ttk.Label(main_frame, text='NP name:', font=("Arial", 10), bootstyle="light")
    np_name_lbl.grid(row=2, column=0, padx=5, pady=5, sticky="ew")

    np_name = ttk.Entry(main_frame)
    np_name.grid(row=2, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- SUBMIT ---------->
    submit = ttk.Button(main_frame, text='Submit', command=sql_execute)
    submit.grid(row=4, column=1, padx=5, pady=5, columnspan=2, sticky='ew')


    root.mainloop()
