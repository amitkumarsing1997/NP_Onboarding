
import sys
from datetime import datetime
import tkinter as tk
from tkinter import ttk
import pyodbc
import pandas as pd
import warnings
import ttkbootstrap as tb
from tkinter import simpledialog, messagebox

def open_user_list():

    warnings.filterwarnings("ignore")
    rec_approve_by = sys.argv[1]
    rec_job_role = sys.argv[2]

    def approve_button_click(row, user_id):
        if mngr_pass.get().encode().hex() == "416476616e74404e5032303235":
            response = messagebox.askyesno("Approval Confirm", f"User ID: {user_id}\n\nDo you confirm the approval?", parent=root)
            if response:
                state = ['Approve', user_id, rec_approve_by]
                get_sql_data(state)
                app_pen_ls[row].config(text=rec_approve_by, foreground="#00FF00")
                app_dt_tm[row].config(text=datetime.now().strftime("%m-%d-%Y %I:%M %p"), foreground="#00FF00")
                approve_button_ls[row].config(state="disabled")
                decline_button_ls[row].config(state="disabled")
                messagebox.showinfo("Approval", f"User ID: {user_id} approved!", parent=root)
        else:
            failed_msg = "Invalid Manager Password\n\nDouble-check your password for typos, ensure Caps Lock isn't on!"
            messagebox.showwarning("Invalid Manager Password", failed_msg, parent=root)

    def decline_button_click(row, user_id):
        if mngr_pass.get().encode().hex() == "416476616e74404e5032303235":
            response = messagebox.askyesno("Decline Confirm", f"User ID: {user_id}\n\nDo you confirm the decline?", parent=root)
            if response:
                state = ['Decline', user_id]
                get_sql_data(state)
                app_pen_ls[row].config(text='Decline', foreground="#FF3333")
                approve_button_ls[row].config(state="disabled")
                decline_button_ls[row].config(state="disabled")
                messagebox.showinfo("Decline", f"User ID: {user_id} decline!", parent=root)
        else:
            failed_msg = "Invalid Manager Password\n\nDouble-check your password for typos, ensure Caps Lock isn't on!"
            messagebox.showwarning("Invalid Manager Password", failed_msg, parent=root)


    # Function to Fetch Data from SQL Server
    def get_sql_data(state):

        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        if state[0] == 'Download':
            query = """SELECT 
                            User_ID, Job_Role, FORMAT(Created_Date_Time, 'MM-dd-yyyy hh:mm tt') AS Created_Date_Time, Approved_By, FORMAT(Approved_Date_Time, 'MM-dd-yyyy hh:mm tt') AS Approved_Date_Time
                        FROM
                            Np_Onboarding_User_Data 
                        ORDER BY
                            Approved_Date_Time, Created_Date_Time DESC
                    """
            df = pd.read_sql(query, conn)
            return df

        elif state[0] == "Decline":
            user_id = state[1]
            query = "DELETE FROM Np_Onboarding_User_Data WHERE USER_ID = ?;"
            cursor.execute(query, (user_id))
            conn.commit()

        elif state[0] == "Approve":
            user_id = state[1]
            approve_by = state[2]
            query = "UPDATE Np_Onboarding_User_Data SET Approved_By = ? WHERE USER_ID = ?;"
            cursor.execute(query, (approve_by, user_id))
            conn.commit()

        cursor.close()
        conn.close()

    # ---------- MAIN ---------->
    root = tk.Toplevel()
    root.title("NP Onboarding - User management")
    screen_width = root.winfo_screenwidth()-200
    screen_height = root.winfo_screenheight()-200
    root.geometry(f"{screen_width}x{screen_height}")
    root.state("zoomed")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(2, weight=1)
    root.configure(bg="#000000")  # Black background

    # ---------- LOGO ---------->
    try:
        if hasattr(sys, '_MEIPASS'):
            icon_path = os.path.join(sys._MEIPASS, 'logo.ico')  # for PyInstaller
        else:
            icon_path = 'logo.ico'
        root.iconbitmap(icon_path)
    except Exception as e:
        print(e)

    # ---------- MAIN HEADER ---------->
    head = ttk.Label(root, text='NP Onboarding - User Data Management', background='#3E3B4F', anchor="center", font=("Arial", 14))
    head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=5)

    # ---------- APPROVE BY USER DETAILS ---------->
    approve_by_frm = ttk.Frame(root)
    approve_by_frm.grid(row=1, column=0, padx=12, pady=2, sticky="news")

    def go_back(): root.destroy()
    back_btb = ttk.Button(approve_by_frm, text="< Go Back", command=go_back)
    back_btb.grid(row=0, column=0, padx=12, pady=10, sticky="e")

    separator0 = ttk.Separator(approve_by_frm, orient="vertical")
    separator0.grid(row=0, column=1, pady=5)

    approve_by_lbl = ttk.Label(approve_by_frm, text='User name / Approve by:', anchor="center", font=("Arial", 12, 'bold'))
    approve_by_lbl.grid(row=0, column=2, padx=12, pady=10, sticky="e")

    approve_by = ttk.Label(approve_by_frm, text=rec_approve_by, font=("Arial", 12))
    approve_by.grid(row=0, column=3, padx=12, pady=10, sticky="ew")

    separator1 = ttk.Separator(approve_by_frm, orient="vertical")
    separator1.grid(row=0, column=4, pady=5)

    job_role_lbl = ttk.Label(approve_by_frm, text='Job Role:', anchor="center", font=("Arial", 12, 'bold'))
    job_role_lbl.grid(row=0, column=5, padx=12, pady=10, sticky="w")

    job_role = ttk.Label(approve_by_frm, text=rec_job_role, font=("Arial", 12))
    job_role.grid(row=0, column=6, padx=12, pady=10, sticky="w")

    separator2 = ttk.Separator(approve_by_frm, orient="vertical")
    separator2.grid(row=0, column=7, pady=5)

    mngr_lbl = ttk.Label(approve_by_frm, text="Manager password required to approve or decline the request:", font=("Arial", 12), foreground='#FF8000')
    mngr_lbl.grid(row=2, column=0, padx=12, pady=10, sticky="e", columnspan=5)

    mngr_pass_var = tk.StringVar()
    mngr_pass = ttk.Entry(approve_by_frm, textvariable=mngr_pass_var, show="●")
    mngr_pass.grid(row=2, column=5, padx=12, pady=5, sticky='ew', columnspan=2)

    # ---------- SCROLLABLE FRAME CONTAINER ---------->
    container = ttk.Frame(root)
    container.grid(row=2, column=0, sticky="nsew", padx=12, pady=10, columnspan=5)
    container.columnconfigure(0, weight=1)
    container.rowconfigure(0, weight=1)

    # ---------- ADD SCROLLBAR IN THE FRAME ---------->
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    canvas = tk.Canvas(container, bg="#000000", highlightthickness=0)
    canvas.grid(row=0, column=0, sticky="nsew")
    canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
    canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollbar.grid(row=0, column=1, sticky="ns")
    canvas.configure(yscrollcommand=scrollbar.set)

    # ---------- USER DETAILS ---------->
    user_data_frm = ttk.Frame(canvas)
    frame_window = canvas.create_window((0, 0), window=user_data_frm, anchor="nw")
    user_data_frm.columnconfigure([0, 1, 2, 3, 4], weight=1)

    # ---------- HEADER ---------->
    head_ls = ["User ID", "Job Role", "Created Date-Time", "Approved By", "Approved Date-Time", "Approve", "Decline"]
    for n, head in enumerate(head_ls):
        ttk.Label(user_data_frm, text=head, font=("Arial", 12, "bold")).grid(row=0, column=n, padx=12, pady=10, sticky="ew")

    separator3 = ttk.Separator(user_data_frm, orient="horizontal")
    separator3.grid(row=1, column=0, sticky="ew", pady=5, columnspan=8)

    # ---------- DATA LOAD ---------->
    app_pen_ls = []
    app_dt_tm = []
    approve_button_ls = []
    decline_button_ls = []
    df = get_sql_data(['Download'])
    head_ls = ["User_ID", "Job_Role", "Created_Date_Time", "Approved_By", "Approved_Date_Time", "Approve", "Decline"]
    for r in range(1, len(df) + 1):
        if rec_job_role == "Admin" or df.iloc[r - 1]['Job_Role'] == rec_job_role:
            for c, head in enumerate(head_ls[:-2]):  # Exclude "Approve" and "Decline" columns for now
                data = df.iloc[r - 1][head]  # Adjust for row index (1-based)
                if data == "Approval Pending":
                    data_lbl = ttk.Label(user_data_frm, text=data, font=("Arial", 10), foreground="#FF8C00")  # <-- Red foreground [Approval Pending]
                    app_pen_ls.append(data_lbl)
                elif pd.isna(data):
                    data = '--'
                    data_lbl = ttk.Label(user_data_frm, text=data, font=("Arial", 10))
                    app_dt_tm.append(data_lbl)
                else:
                    data_lbl = ttk.Label(user_data_frm, text=data, font=("Arial", 10))
                data_lbl.grid(row=r + 1, column=c, padx=12, pady=10, sticky="ew")

            # Add the "Approve" and "Decline" buttons in the last columns if "Approved_By" is blank
            if df.iloc[r - 1]["Approved_By"] == "Approval Pending" and (df.iloc[r - 1]["Job_Role"] == rec_job_role or rec_job_role == 'Admin'):
                # -> Approve button
                approve_button = ttk.Button(user_data_frm, text="Approve ✅", bootstyle='success', command=lambda row=r-1, user_id=df.iloc[r - 1]["User_ID"]: approve_button_click(row, user_id))
                approve_button.grid(row=r + 1, column=len(head_ls) - 2, padx=12, pady=10)
                approve_button_ls.append(approve_button)
                # -> Decline button
                decline_button = ttk.Button(user_data_frm, text="Decline ❌", bootstyle='danger', command=lambda row=r-1, user_id=df.iloc[r - 1]["User_ID"]: decline_button_click(row, user_id))
                decline_button.grid(row=r + 1, column=len(head_ls) - 1, padx=12, pady=10)
                decline_button_ls.append(decline_button)

    # ---------- FOOTER ---------->
    separator4 = ttk.Separator(root, orient="horizontal")
    separator4.grid(row=3, column=0, sticky="ew", pady=5, columnspan=8)

    # Function to update scroll region and frame width
    def update_scroll_region(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(frame_window, width=canvas.winfo_width())  # Ensure full-width expansion

    canvas.bind("<Configure>", update_scroll_region)

    # update_user_frm()
    root.mainloop()


