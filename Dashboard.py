
import sys
import re
import os
import pyodbc
import datetime
import pandas as pd
import tkinter as tk
import StagesSQLFunction
import ttkbootstrap as tb
from PIL import Image, ImageTk
from tkinter import messagebox
from tkinter import ttk, StringVar
from datetime import datetime, date
from tkinter.messagebox import showinfo
from datetime import datetime, timedelta

df = pd.DataFrame()
def open_dashboard(search_entry, search_callback, stages_ls, on_close_callback):

    global df
    stg_pr_ls = []
    stg_prog_ls = []
    def prog_loading(p, pr):
        if p <= pr:
            overall['value'] = p
            overall_pr.config(text=f'{p}%')
            overall.after(10, prog_loading, p+1, pr)

    # ------------------------------------------------ MAIN ------------------------------------------------>
    root = tk.Toplevel()
    root.title("NP Onboarding - Dashboard")
    screen_width = root.winfo_screenwidth() - 200
    screen_height = root.winfo_screenheight() - 200
    root.geometry(f"{screen_width}x{screen_height}")
    root.state("zoomed")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(3, weight=1)
    root.configure(bg="#000000")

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
    head = ttk.Label(root, text=f'NP Onboarding - Pending NPs Dashboard', background='#3E3B4F', anchor="center", font=("Arial", 16))
    head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=5)

    top_frm = ttk.Frame(root)
    top_frm.grid(row=1, column=0, sticky="ew", padx=12, pady=0, columnspan=5)
    top_frm.columnconfigure(0, weight=1)

    # ---------- ALL STAGES PROGRESS BAR ---------->
    all_stages_frm = ttk.Frame(top_frm)
    all_stages_frm.grid(row=1, column=0, sticky="ew", padx=12, pady=0, columnspan=5)
    all_stages_frm.columnconfigure([2, 6], weight=1)

    def go_back():
        root.destroy()
    back_btn = ttk.Button(all_stages_frm, text='< Go Back', command=go_back)
    back_btn.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

    sep_1 = ttk.Separator(all_stages_frm, orient="vertical")
    sep_1.grid(row=0, column=1, sticky="ew", padx=10, pady=10)

    np_id_lbl_db = ttk.Label(all_stages_frm, text='NP ID:', font=("Arial", 16), anchor='e')
    np_id_lbl_db.grid(row=0, column=2, sticky="ew", padx=10, pady=10)

    np_id_db = ttk.Label(all_stages_frm, text='--', font=("Arial", 16))
    np_id_db.grid(row=0, column=3, sticky="ew", padx=10, pady=10)

    sep_db1 = ttk.Separator(all_stages_frm, orient="vertical")
    sep_db1.grid(row=0, column=4, sticky="ew", padx=10, pady=10)

    np_name_lbl_db = ttk.Label(all_stages_frm, text='NP Name:', font=("Arial", 16), anchor='w')
    np_name_lbl_db.grid(row=0, column=5, sticky="ew", padx=10, pady=10)

    np_name_db = ttk.Label(all_stages_frm, text='--', font=("Arial", 16))
    np_name_db.grid(row=0, column=6, sticky="ew", padx=10, pady=10)

    separator = ttk.Separator(all_stages_frm, orient="horizontal")
    separator.grid(row=1, column=0, sticky="ew", pady=5, columnspan=9)

    dashboad_frm = ttk.Frame(top_frm)
    dashboad_frm.grid(row=2, column=0, sticky="ew", padx=12, pady=12, columnspan=9)
    dashboad_frm.columnconfigure([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17], weight=1)

    c = 0
    for stages in stages_ls:

        lbl = ttk.Label(dashboad_frm, text=f'{stages}:', font=("Arial", 12), anchor='w')
        lbl.grid(row=0, column=c, sticky="ew", padx=12, pady=12, columnspan=2)

        stg_prog = ttk.Progressbar(dashboad_frm)
        stg_prog.grid(row=1, column=c, sticky="ew", padx=12, pady=12)
        stg_prog_ls.append(stg_prog)

        c += 1
        stg_pr = ttk.Label(dashboad_frm, text='0%', font=("Arial", 12), anchor='w')
        stg_pr.grid(row=1, column=c, sticky="ew", padx=12, pady=12)
        stg_pr_ls.append(stg_pr)

        if stages != stages_ls[-1]:
            c += 1
            sep = ttk.Separator(dashboad_frm, orient="vertical")
            sep.grid(row=0, column=c, sticky="sn", padx=0, pady=5, rowspan=2)
            c += 1

    lbl = ttk.Label(dashboad_frm, text='Overall Progress:', font=("Arial", 12, "bold"), anchor='w').grid(row=2)
    overall = ttk.Progressbar(dashboad_frm)
    overall.grid(row=2, column=1, sticky="ew", padx=12, pady=12, columnspan=15)

    overall_pr = ttk.Label(dashboad_frm, text='0%', font=("Arial", 12))
    overall_pr.grid(row=2, column=16)

    # ---------- SEARCH BOX AND BUTTONS ---------->
    np_details_frm = ttk.Frame(root)
    np_details_frm.grid(row=2, column=0, padx=12, pady=12, sticky="ew")

    # def go_back():
    #     root.destroy()
    # back_btn = ttk.Button(np_details_frm, text='< Go Back', command=go_back)
    # back_btn.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
    #
    # sep_1 = ttk.Separator(np_details_frm, orient="vertical")
    # sep_1.grid(row=1, column=2, sticky="ew", padx=10, pady=10)

    pending_head = ttk.Label(np_details_frm, text='Total Pending NPs:', font=("Arial", 15))
    pending_head.grid(row=1, column=3, padx=10, pady=10, sticky="ew")

    pending_nps_c = ttk.Label(np_details_frm, text='12', font=("Arial", 15), foreground="#FF8000")
    pending_nps_c.grid(row=1, column=4, padx=2, pady=10, sticky="ew")

    sep_2 = ttk.Separator(np_details_frm, orient="vertical")
    sep_2.grid(row=1, column=5, sticky="ew", padx=10, pady=10)

    stages_lbl = ttk.Label(np_details_frm, text='Select Stage:', font=("Arial", 15))
    stages_lbl.grid(row=1, column=6, padx=2, pady=10, sticky="ew")



    # ---------- SCROLLABLE FRAME CONTAINER ---------->
    container = ttk.Frame(root)
    container.grid(row=3, column=0, sticky="nsew", padx=12, pady=0, columnspan=5)
    container.columnconfigure(0, weight=1)
    container.rowconfigure(0, weight=1)

    # ---------- ADD SCROLLBAR IN THE FRAME ---------->
    global canvas
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    canvas = tk.Canvas(container, bg="#000000", highlightthickness=0)
    canvas.grid(row=0, column=0, sticky="nsew")
    canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
    canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollbar.grid(row=0, column=1, sticky="ns")
    canvas.configure(yscrollcommand=scrollbar.set)

    # ---------- MAIN FRAME ---------->
    main_frame = ttk.Frame(canvas)
    frame_window = canvas.create_window((0, 0), window=main_frame, anchor="nw")
    main_frame.columnconfigure(3, weight=1)

    def search_stage(event):

        # ---------- CLEAR FRAME ---------->
        for widget in main_frame.winfo_children():
            widget.destroy()

        # ---------- HEADERS ---------->
        head_ls = ['Sr. #', 'NP ID', 'NP Name', 'Progress Bar', '  %', 'Parameters', 'Created Date', 'Days', 'Progress', 'Search NP']
        for n, head in enumerate(head_ls):
            xhead = ttk.Label(main_frame, text=head, font=("Arial", 12, 'bold'), foreground='#E0E0E0')
            xhead.grid(row=0, column=n, padx=5, pady=10, sticky="ew")

        # ---------- DATA SEPARATOR ---------->
        separator1 = ttk.Separator(main_frame, orient="horizontal")
        separator1.grid(row=1, column=0, sticky="ew", pady=5, columnspan=10)

        # ---------- DOWNLOAD PENDING DATA FROM SQL ---------->
        # STAGE FILTER
        if stage_name.get() == "All":
            column_ls = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name='All Columns')
            column_ls = column_ls.iloc[4:]
        else:
            column_ls = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name=stage_name.get())
            column_ls = column_ls.iloc[2:]
        sql_col_ls = column_ls["sql_col_ls"].tolist()
        stages_col = 'Emp_Id, ' + ",".join(sql_col_ls)
        where_conditions = 'Emp_Id IS NULL OR ' + " IS NULL OR ".join(sql_col_ls) + " IS NULL"

        # POC FILTER
        if poc_name.get() == "All":
            where_conditions2 = ""
        else:
            where_conditions2 = f"AND A.Onboarding_POC = '{poc_name.get()}'"
        df = StagesSQLFunction.get_dashboard(stages_col, where_conditions, where_conditions2)
        pending_nps_c.config(text=len(df))
        today = date.today()

        # ---------- PARAMETERS DESIGNING ---------->
        for r, data in enumerate(range(len(df))):

            # -> No.
            num_lbl = ttk.Label(main_frame, text=r+1, font=("Arial", 10))
            num_lbl.grid(row=r+2, column=0, padx=10, pady=10, sticky="w")

            # -> NP ID
            np_id = df.iloc[r]["master_emp_id"]
            np_id_lbl = ttk.Label(main_frame, text=np_id, font=("Arial", 10))
            np_id_lbl.grid(row=r+2, column=1, padx=10, pady=10, sticky="w")

            # -> NP NAME
            np_name = df.iloc[r]["np_name"]
            np_name_lbl = ttk.Label(main_frame, text=np_name, font=("Arial", 10))
            np_name_lbl.grid(row=r+2, column=2, padx=10, pady=10, sticky="w")

            # -> PROGRESSING GRAPH
            pr = round(int(df.iloc[r]['blank_count']) / (int(df.iloc[r]['total_columns']) ) * 100)
            pending_g = ttk.Progressbar(main_frame)
            pending_g['value'] = pr
            pending_g.grid(row=r+2, column=3, padx=10, pady=10, sticky="ew")

            # -> %
            fg = "#00CC00" if pr >= 80 else "#FF8000"
            pending_p = ttk.Label(main_frame, text=f'{pr}%', font=("Arial", 10), foreground=fg)
            pending_p.grid(row=r+2, column=4, padx=10, pady=10, sticky="w")

            # -> PARAMETERS
            pending = f"[{df.iloc[r]['total_columns']}/{df.iloc[r]['blank_count']}]"
            pending_c = ttk.Label(main_frame, text=pending, font=("Arial", 10)) #, foreground=fg)
            pending_c.grid(row=r+2, column=5, padx=10, pady=10, sticky="w")

            # -> HIRE DATE
            hire_date = df.iloc[r]["created_datetime"]  # .strftime("%m/%d/%Y")
            hire_date_lbl = ttk.Label(main_frame, text=hire_date, font=("Arial", 10))
            hire_date_lbl.grid(row=r+2, column=6, padx=10, pady=10, sticky="w")

            # -> DAYS
            days = df.iloc[r]["days"]  # (today - df.iloc[r]["hire_date"]).days
            fg = "#00CC00" if days <= 5 else "#FF8000"
            days = int(days) if days.is_integer() else days
            days_lbl = ttk.Label(main_frame, text=days, font=("Arial", 10), foreground=fg)
            days_lbl.grid(row=r+2, column=7, padx=10, pady=10, sticky="w")

            # -> PROGRESS
            def show_progress(xnp_id, xnp_name, xpr):
                np_id_db.config(text=xnp_id)
                np_name_db.config(text=xnp_name)
                db_stages_ls = stages_ls.copy()
                db_stages_ls.append('All Columns')
                db_stages_ls = list(dict.fromkeys(db_stages_ls))
                for n, s in enumerate(db_stages_ls):
                    column_ls = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name=s)
                    if s == 'All Columns':
                        column_ls = column_ls.iloc[4:]
                    elif s == 'Onboarding and Credentialing':
                        column_ls = column_ls.iloc[2:]
                    sql_col_ls = column_ls["sql_col_ls"].tolist()
                    stages_col = 'Emp_Id, ' + ",".join(sql_col_ls)
                    where_conditions = 'Emp_Id IS NULL OR ' + " IS NULL OR ".join(sql_col_ls) + " IS NULL"
                    pr_ls = StagesSQLFunction.get_np_dashboard(stages_col, where_conditions, xnp_id)
                    pr = round((pr_ls[1] / pr_ls[0]) * 100)
                    if pr == 100:
                        fg = "#00CC00"
                    elif pr == 0:
                        fg = "#FF8000"
                    else:
                        fg = "#FFFFFF"
                    # messagebox.showinfo(pr,pr)
                    if s != 'All Columns':
                        stg_prog_ls[n]['value'] = pr
                        stg_pr_ls[n].config(text=f'{pr}%', foreground=fg)
                    else:
                        prog_loading(0, pr)
                        break

            progress_btn = ttk.Button(main_frame, text=f"Show Progress", command=lambda xnp_id=np_id, xnp_name=np_name, xpr=pr: show_progress(xnp_id, xnp_name, xpr))
            progress_btn.grid(row=r+2, column=8, padx=10, pady=10, sticky="ew")

            # -> SEARCH
            def search_np_button(npid):
                search_entry.delete(0, tk.END)
                search_entry.insert(0, npid)
                search_callback()
                search_entry.master.lift()
                search_entry.master.focus_force()
            search_np = ttk.Button(main_frame, text=f"Search NP: {np_id}", command=lambda npid=np_id: search_np_button(npid))
            search_np.grid(row=r+2, column=9, padx=10, pady=10, sticky="ew")

        canvas.yview_moveto(0.0)
        return df


    # Function to update scroll region and frame width
    def update_scroll_region(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(frame_window, width=canvas.winfo_width())  # Ensure full-width expansion
    canvas.bind("<Configure>", update_scroll_region)


    xstages_ls = ["All"] + stages_ls.copy()
    xstages_ls = list(dict.fromkeys(xstages_ls))
    stage_name = ttk.Combobox(np_details_frm, values=xstages_ls, width=30, state='readonly', font=("Arial", 10))
    stage_name.grid(row=1, column=7, sticky="ew", padx=10, pady=10)
    stage_name.current(0)
    stage_name.bind("<<ComboboxSelected>>", search_stage)

    sep_3 = ttk.Separator(np_details_frm, orient="vertical")
    sep_3.grid(row=1, column=9, sticky="ew", padx=10, pady=10)

    poc_lbl = ttk.Label(np_details_frm, text='Select POC:', font=("Arial", 15))
    poc_lbl.grid(row=1, column=10, padx=2, pady=10, sticky="ew")

    poc_list = StagesSQLFunction.get_poc_names()
    poc_list.insert(0, "All")
    poc_name = ttk.Combobox(np_details_frm, values=poc_list, width=30, state='readonly', font=("Arial", 10))
    poc_name.grid(row=1, column=11, sticky="ew", padx=10, pady=10)
    poc_name.current(0)
    poc_name.bind("<<ComboboxSelected>>", search_stage)

    sep_4 = ttk.Separator(np_details_frm, orient="vertical")
    sep_4.grid(row=1, column=12, sticky="ew", padx=10, pady=10)

    def refresh_page():
        try:
            # REFRESH POC COMBOBOX
            poc_name.set("")
            poc_list = StagesSQLFunction.get_poc_names()
            poc_list.insert(0, "All")
            poc_name['values'] = poc_list
            poc_name.current(0)
            stage_name.current(0)
            # REFRESH ALL NP DATA
            search_stage(event=None)
            messagebox.showinfo("Dashboard refreshed", f"Dashboard has been successfully refreshed", parent=root)
        except Exception as e:
            messagebox.showinfo("ERROR!", e, parent=root)
    refresh_btn = ttk.Button(np_details_frm, text='Refresh', command=refresh_page)
    refresh_btn.grid(row=1, column=13, padx=5, pady=10, sticky="ew")

    def download_dashboard():
        try:
            # STAGE FILTER
            if stage_name.get() == "All":
                column_ls = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name='All Columns')
                column_ls = column_ls.iloc[4:]
                column_ls.to_excel('testssss.xlsx')
                sql_col_ls = column_ls["sql_col_ls"].tolist()
                stages_col = 'Emp_Id, ' + ",".join(sql_col_ls)
                # where_conditions = "*"
                where_conditions = 'Emp_Id IS NULL OR ' + " IS NULL OR ".join(sql_col_ls) + " IS NULL"
            else:
                column_ls = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name=stage_name.get())
                if stage_name.get() == 'Onboarding and Credentialing':
                    column_ls = column_ls.iloc[2:]
                sql_col_ls = column_ls["sql_col_ls"].tolist()
                stages_col = 'Emp_Id, ' + ",".join(sql_col_ls)
                where_conditions = 'Emp_Id IS NULL OR ' + " IS NULL OR ".join(sql_col_ls) + " IS NULL"

            # POC FILTER
            if poc_name.get() == "All":
                where_conditions2 = ""
            else:
                where_conditions2 = f"AND A.Onboarding_POC = '{poc_name.get()}'"

            df = StagesSQLFunction.get_dashboard(stages_col, where_conditions, where_conditions2)
            col_ls = ['master_emp_id', 'np_name', 'created_datetime']
            dashboard_df = df[col_ls]
            current_dt = datetime.now().strftime("%d%m%y%H%M%S")
            downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
            file_name = f'NP_Onboarding_Dashboard_{stage_name.get()}_{poc_name.get()}_{current_dt}.xlsx'
            file_path = os.path.join(downloads_folder, file_name)
            dashboard_df.to_excel(file_path, index=False)
            messagebox.showinfo("Pending NP's Dashboard", f"Successfully downloaded in the download folder.\n\nFile name: {file_name}", parent=root)
            os.startfile(file_path)
        except Exception as e:
            messagebox.showerror('Dashboard Download Error:', e)
    export_btn = ttk.Button(np_details_frm, text='Export to Excel', command=download_dashboard)
    export_btn.grid(row=1, column=14, padx=5, pady=10, sticky="ew")

    # ---------- FOOTER---------->
    separator1 = ttk.Separator(root, orient="horizontal")
    separator1.grid(row=4, column=0, sticky="ew", pady=5, columnspan=8)

    search_stage(event=None)
    def on_close():
        on_close_callback()  # Notify the main app
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    return root
