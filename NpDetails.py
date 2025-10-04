
import re
import os
import sys
import pyodbc
import tkinter as tk
from datetime import datetime
from tkinter import ttk, StringVar
import ttkbootstrap as tb
from tkinter import messagebox
import tkinter.font as tkfont
from tkinter import Button
import calendar

def get_base_id(received_np_id):
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        cursor.execute(f"SELECT Emp_id FROM Np_onboarding_NP_Detials WHERE NEW_Emp_ID = '{received_np_id}' OR Emp_ID = '{received_np_id}'")
        rows = cursor.fetchall()
        base_id = rows[0][0]
        cursor.close()
        conn.close()
        return base_id
    except Exception as e:
        messagebox.showerror("Temp NP ID Error!", f"{e}")

def save_new_np_details(new_emp_id, old_emp_id, get_npid_npnames, root1):
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        crr_npid = old_emp_id
        cursor.execute(f"SELECT * FROM Np_onboarding_NP_Detials WHERE Emp_Id = '{new_emp_id}' OR New_Emp_Id = '{new_emp_id}'")
        rows = cursor.fetchall()
        if len(rows) > 0:
            failed_msg = f"NP ID '{new_emp_id}' already exists in the database with NP name '{rows[0][1]}'"
            messagebox.showwarning('NP already exists', failed_msg, parent=root1)
        else:
            query = f"""
                        SELECT Emp_id 
                        FROM Np_onboarding_NP_Detials 
                        WHERE NEW_Emp_ID = '{old_emp_id}' OR Emp_ID = '{old_emp_id}'
                    """
            cursor.execute(query)
            old_emp_id = cursor.fetchone()[0]  # -> GET BASE ID [Emp_id]
            query = """
                UPDATE Np_onboarding_NP_Detials
                SET New_Emp_Id = ?
                WHERE Emp_Id = ?
            """
            cursor.execute(query, (new_emp_id, old_emp_id))
            conn.commit()
            cursor.close()
            conn.close()
            messagebox.showinfo('NP changed', f"The NP ID has been successfully updated from\n{crr_npid} to {new_emp_id}.", parent=root1)
            get_npid_npnames()  # <- Update home page search box
            root1.destroy()
    except Exception as e:
        messagebox.showerror("NP ID update Error", f"{e}")

def edit_function(received_np_id, received_np_name, get_npid_npnames):
    # ---------- MAIN ---------->
    global root1
    root1 = tk.Toplevel()
    root1.title("NP Onboarding - Edit NP Details")
    root1.geometry(f"555x160")
    root1.minsize(555, 160)
    root1.columnconfigure(0, weight=1)
    root1.configure(bg="#000000")  # Black background

    # ---------- LOGO ---------->
    try:
        if hasattr(sys, '_MEIPASS'):
            icon_path = os.path.join(sys._MEIPASS, 'logo.ico')  # for PyInstaller
        else:
            icon_path = 'logo.ico'
        root1.iconbitmap(icon_path)
    except Exception as e:
        print(e)

    # ---------- HEADER ---------->
    head = ttk.Label(root1, text=f'Edit NP ID: {received_np_id} - {received_np_name}', background='#3E3B4F', anchor="center", font=("Arial", 14))
    head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=5)

    # ---------- MAIN FRAME ---------->
    edit_root = ttk.Frame(root1)
    edit_root.grid(row=1, column=0, padx=12, pady=4, sticky="ew")
    edit_root.columnconfigure(3, weight=1)

    # ---------- NP ID ---------->
    lbl1 = ttk.Label(edit_root, text='Current NP ID:', font=("Arial", 12, 'bold'))
    lbl1.grid(row=1, column=0, padx=12, pady=10, sticky="ew")

    lbl2 = ttk.Label(edit_root, text=received_np_id, font=("Arial", 12))
    lbl2.grid(row=1, column=1, padx=12, pady=10, sticky="ew")

    lbl3 = ttk.Label(edit_root, text='New:', font=("Arial", 12, 'bold'))
    lbl3.grid(row=1, column=2, padx=12, pady=10, sticky="ew")

    new_np_id = ttk.Entry(edit_root)
    new_np_id.grid(row=1, column=3, padx=12, pady=10, sticky="ew")

    # ---------- BASE NP ID ---------->
    lbl4 = ttk.Label(edit_root, text='Temp NP ID:', font=("Arial", 12, 'bold'))
    lbl4.grid(row=2, column=0, padx=12, pady=10, sticky="ew")

    base_id = get_base_id(received_np_id)
    lbl5 = ttk.Label(edit_root, text=base_id, font=("Arial", 12))
    lbl5.grid(row=2, column=1, padx=12, pady=10, sticky="ew")

    # ---------- SAVE BUTTON ---------->
    def save_function_run():
        if new_np_id.get().strip() == "":
            messagebox.showwarning("Empty Value", "Please enter the data to continue.", parent=root1)
        elif bool(re.search(r"^(\d+)$", new_np_id.get())) == False:
            messagebox.showwarning("Data Type Error", "Please enter the NP ID in the numeric format", parent=root1)
        else:
            response = messagebox.askyesno("Save Confirmation", f"Are you sure you want to change the NP ID?", parent=root1)
            if response:
                save_new_np_details(new_np_id.get().strip(), received_np_id, get_npid_npnames, root1)
    save_btn = ttk.Button(edit_root, text='Save new NP ID', command=save_function_run)
    save_btn.grid(row=2, column=3, padx=12, pady=10, columnspan=5, sticky="ew")

    edit_root.mainloop()

def open_np_details(received_np_id, received_np_name, received_np_status, get_npid_npnames, my_job_role):

    if received_np_id == "" or received_np_id == "":
        messagebox.showwarning('Invalid NPID', 'Kindly search for the NPID first.')
        return

    def get_np_details(np_id):
        try:
            conn = pyodbc.connect(
                "DRIVER={SQL Server};"
                "SERVER=P2.PHA.advantmed.com;"
                "DATABASE=PHAAnalytics;"
                "Trusted_Connection=yes;"
            )
            cursor = conn.cursor()
            cursor.execute(f"""
                            SELECT 
                                A.Created_By, B.Job_Role, A.Created_DateTime
                            FROM
                                Np_onboarding_NP_Detials A
                            LEFT JOIN
                                Np_Onboarding_User_Data B
                            ON
                                A.Created_By = B.User_ID
                            WHERE
                                (CASE WHEN New_Emp_Id IS NULL THEN Emp_id ELSE New_Emp_Id END) = '{np_id}'
                            """)
            rows = cursor.fetchall()
            sql_data = [list(row) for row in rows]
            conn.close()
            return sql_data[0]
        except Exception as e:
            messagebox.showerror("NP Details Error", f"Data not found!\n{e}")

    # ---------- MAIN ---------->
    root = tk.Toplevel()
    root.title("NP Onboarding - NP Details")
    root.geometry(f"500x370")
    root.minsize(500, 370)
    root.columnconfigure(0, weight=1)
    root.rowconfigure(2, weight=1)
    root.configure(bg="#000000")  # Black background
    np_details = get_np_details(received_np_id)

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
    head = ttk.Label(root, text='NP Details', background='#3E3B4F', anchor="center", font=("Arial", 14))
    head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=2)

    # ---------- MAIN FRAME ---------->
    main_frm = ttk.Frame(root)
    main_frm.grid(row=1, column=0, padx=12, pady=4, sticky="ew")
    main_frm.columnconfigure(1, weight=1)

    # ---------- NP ID ---------->
    lbl1 = ttk.Label(main_frm, text='NP Id:', font=("Arial", 12, 'bold'))
    lbl1.grid(row=0, column=0, padx=12, pady=10, sticky="ew")

    np_id = ttk.Label(main_frm, text=received_np_id, font=("Arial", 12))
    np_id.grid(row=0, column=1, padx=12, pady=10, sticky="ew")

    # ---------- NP NAME ---------->
    lbl2 = ttk.Label(main_frm, text='NP Name:', font=("Arial", 12, 'bold'))
    lbl2.grid(row=1, column=0, padx=12, pady=10, sticky="ew")

    np_name = ttk.Label(main_frm, text=received_np_name, font=("Arial", 12))
    np_name.grid(row=1, column=1, padx=12, pady=10, sticky="ew")

    # # ---------- HIRE DATE ---------->
    # lbl3 = ttk.Label(main_frm, text='Hire Date:', font=("Arial", 12, 'bold'))
    # lbl3.grid(row=2, column=0, padx=12, pady=10, sticky="ew")
    #
    # date_obj = datetime.strptime(np_details[0], "%Y-%m-%d")
    # hire_date = date_obj.strftime("%m-%d-%Y")
    # hire_date_lbl = ttk.Label(main_frm, text=hire_date, font=("Arial", 12))
    # hire_date_lbl.grid(row=2, column=1, padx=12, pady=10, sticky="ew")

    # ---------- NP STATUS ---------->
    lbl4 = ttk.Label(main_frm, text='NP Status:', font=("Arial", 12, 'bold'))
    lbl4.grid(row=3, column=0, padx=12, pady=10, sticky="ew")

    fg = "#00FF00" if received_np_status == "Active" else "#FF8C00"
    np_status = ttk.Label(main_frm, text=received_np_status, font=("Arial", 12), foreground=fg)
    np_status.grid(row=3, column=1, padx=12, pady=10, sticky="ew")

    # ---------- CREATED BY ---------->
    lbl5 = ttk.Label(main_frm, text='Created By:', font=("Arial", 12, 'bold'))
    lbl5.grid(row=4, column=0, padx=12, pady=10, sticky="ew")

    created_by = ttk.Label(main_frm, text=np_details[0], font=("Arial", 12))
    created_by.grid(row=4, column=1, padx=12, pady=10, sticky="ew")

    # ---------- ROLE ---------->
    lbl6 = ttk.Label(main_frm, text='Job Role:', font=("Arial", 12, 'bold'))
    lbl6.grid(row=5, column=0, padx=12, pady=10, sticky="ew")

    job_role = ttk.Label(main_frm, text=np_details[1], font=("Arial", 12))
    job_role.grid(row=5, column=1, padx=12, pady=10, sticky="ew")

    # ---------- CREATED DATE TIME ---------->
    lbl7 = ttk.Label(main_frm, text='Created Date-time:', font=("Arial", 12, 'bold'))
    lbl7.grid(row=6, column=0, padx=12, pady=10, sticky="ew")

    cr_datetime = np_details[2].strftime("%m-%d-%Y %I:%M %p")
    created_date = ttk.Label(main_frm, text=cr_datetime, font=("Arial", 12))
    created_date.grid(row=6, column=1, padx=12, pady=10, sticky="ew")

    # ---------- EDIT BUTTON ---------->
    def edit_function_run():
        root.destroy()
        edit_function(received_np_id, received_np_name, get_npid_npnames)
    edit_btn = ttk.Button(main_frm, text='Edit NP Details', command=edit_function_run)
    edit_btn.grid(row=7, column=0, padx=20, pady=10, sticky="ew", columnspan=2)
    if my_job_role == "Read Only":
        edit_btn.config(state='disabled')

    root.mainloop()
