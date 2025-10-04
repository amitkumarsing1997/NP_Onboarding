
import sys
import re
import os
import pyodbc
import pandas as pd
import tkinter as tk
import StagesSQLFunction
import ttkbootstrap as tb
from datetime import datetime
from PIL import Image, ImageTk
from tkinter import messagebox
from tkinter import ttk, StringVar
from tkinter.messagebox import showinfo
from ttkbootstrap.constants import *
import calendar
import tkinter.font as tkfont
from tkinter import Button
from ttkbootstrap.style import Style

class SimpleCalendarPopup(tb.Toplevel):
    def __init__(self, parent, entry_widget):
        super().__init__(parent)
        self.entry_widget = entry_widget
        self.title("Select Date")

        # Ensure the entry is readonly from the start
        self.entry_widget.config(state="readonly")

        # Determine initial month and year from entry or default to today
        try:
            date_str = entry_widget.get().replace("/", "-")  # Normalize separators
            try:
                selected_date = datetime.strptime(date_str, "%m-%d-%Y")
            except ValueError:
                selected_date = datetime.strptime(date_str, "%Y-%m-%d")
            self.year = selected_date.year
            self.month = selected_date.month
        except Exception:
            now = datetime.now()
            self.year = now.year
            self.month = now.month

        # Header with dropdowns
        header_frame = tb.Frame(self)
        header_frame.grid(row=0, column=0, columnspan=7, pady=5)

        prev_btn = tb.Button(header_frame, text="<", width=3, bootstyle="secondary", command=self.prev_month)
        prev_btn.pack(side="left", padx=2)

        self.month_var = tb.StringVar(value=calendar.month_name[self.month])
        self.month_combo = tb.Combobox(
            header_frame, values=list(calendar.month_name)[1:],
            textvariable=self.month_var, width=10, state="readonly"
        )
        self.month_combo.pack(side="left", padx=2)
        self.month_combo.bind("<<ComboboxSelected>>", self.on_month_year_change)

        self.year_var = tb.IntVar(value=self.year)
        self.year_combo = tb.Combobox(
            header_frame, values=[y for y in range(1900, 2101)],
            textvariable=self.year_var, width=6, state="readonly"
        )
        self.year_combo.pack(side="left", padx=2)
        self.year_combo.bind("<<ComboboxSelected>>", self.on_month_year_change)

        next_btn = tb.Button(header_frame, text=">", width=3, bootstyle="secondary", command=self.next_month)
        next_btn.pack(side="left", padx=2)

        # Weekday labels
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for i, day in enumerate(days):
            tb.Label(self, text=day, bootstyle="secondary").grid(row=1, column=i, padx=5)

        self.days_frame = tb.Frame(self)
        self.days_frame.grid(row=2, column=0, columnspan=7, padx=10, pady=5)

        # "Select Today" button
        today_btn = tb.Button(self, text="Select Today", bootstyle="success", command=self.select_today)
        today_btn.grid(row=3, column=0, columnspan=7, pady=10)

        self.build_calendar()

    def build_calendar(self):
        self.month = list(calendar.month_name).index(self.month_var.get())
        self.year = self.year_var.get()
        today = datetime.today()
        is_current_month = (self.year == today.year and self.month == today.month)
        selected_day = None
        try:
            date_str = self.entry_widget.get().replace("/", "-")  # Normalize separators
            try:
                selected = datetime.strptime(date_str, "%m-%d-%Y")
            except ValueError:
                selected = datetime.strptime(date_str, "%Y-%m-%d")
            if selected.year == self.year and selected.month == self.month:
                selected_day = selected.day
        except Exception:
            pass

        for widget in self.days_frame.winfo_children():
            widget.destroy()

        cal = calendar.Calendar(firstweekday=0)
        month_days = list(cal.itermonthdays(self.year, self.month))
        row = 0
        col = 0
        for day in month_days:
            if day == 0:
                tb.Label(self.days_frame, text=" ").grid(row=row, column=col, padx=3, pady=3)
            else:
                if selected_day == day:
                    style = "warning"
                elif is_current_month and day == today.day:
                    style = "success"
                else:
                    style = "outline-primary"
                btn = tb.Button(self.days_frame, text=str(day), width=3, bootstyle=style)
                btn.grid(row=row, column=col, padx=2, pady=2)
                btn.configure(command=lambda d=day: self.select_date(d))
            col += 1
            if col > 6:
                col = 0
                row += 1

    def _update_entry_locked(self, text):
        """Temporarily unlock the entry, insert text, lock it again."""
        self.entry_widget.config(state="normal")
        self.entry_widget.delete(0, "end")
        self.entry_widget.insert(0, text)
        self.entry_widget.config(state="readonly")

    def select_date(self, day):
        date_str = f"{self.month:02d}/{day:02d}/{self.year}"  # MM/DD/YYYY format
        self._update_entry_locked(date_str)
        self.destroy()

    def select_today(self):
        today = datetime.today()
        date_str = today.strftime("%m/%d/%Y")  # MM/DD/YYYY format
        self._update_entry_locked(date_str)
        self.destroy()

    def prev_month(self):
        self.month -= 1
        if self.month < 1:
            self.month = 12
            self.year -= 1
        self.update_dropdowns()
        self.build_calendar()

    def next_month(self):
        self.month += 1
        if self.month > 12:
            self.month = 1
            self.year += 1
        self.update_dropdowns()
        self.build_calendar()

    def on_month_year_change(self, event):
        self.build_calendar()

    def update_dropdowns(self):
        self.month_var.set(calendar.month_name[self.month])
        self.year_var.set(self.year)

def open_stage(rec_np_id, rec_np_name, rec_user_name, rec_job_role, rec_rights, stage_name, search_function, last_update):

    # STAGES WISE EXCEL SHEET NAME: SQL TABLE NAME
    global image_refs
    stages_dictionary = {
        'Pre Onboarding': 'Np_onboarding_Pre_Onboarding',
        'Onboarding and Credentialing': 'Np_Onboarding_and_Credentialing',
        'Training': 'Np_onboarding_Training',
        'Procurement': 'Np_onboarding_Procurement',
        'Support': 'Np_Onboarding_Support',
        'HRBP': 'HRBP'
    }

    # ------------------------------------------------ MAIN ------------------------------------------------>

    # stage_page = tb.Window(themename="darkly")
    stage_page = tk.Toplevel()
    stage_page.title(f"NP Onboarding - Stage: {stage_name}")
    screen_width = stage_page.winfo_screenwidth()-200
    screen_height = stage_page.winfo_screenheight()-200
    stage_page.geometry(f"{screen_width}x{screen_height}")
    stage_page.state("zoomed")
    stage_page.columnconfigure(0, weight=1)
    stage_page.rowconfigure(2, weight=1)
    stage_page.configure(bg="#000000")  # Black background

    # ---------- LOGO ---------->
    try:
        if hasattr(sys, '_MEIPASS'):
            icon_path = os.path.join(sys._MEIPASS, 'logo.ico')  # for PyInstaller
        else:
            icon_path = 'logo.ico'
        stage_page.iconbitmap(icon_path)
    except Exception as e:
        print(e)

    # ---------- HEADER ---------->
    sn = list(stages_dictionary.keys()).index(stage_name)+1
    head = ttk.Label(stage_page, text=f'Stage{sn}: {stage_name}', background='#3E3B4F', anchor="center", font=("Arial", 16))
    head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=5)

    # ---------- NP DETAILS ---------->
    np_details_frm = ttk.Frame(stage_page)
    np_details_frm.grid(row=1, column=0, padx=12, pady=0, sticky="ew")

    def go_back():
        if home_update.cget('text') == '1':
            search_function()
        stage_page.destroy()
    back_btn = ttk.Button(np_details_frm, text='< Go Back', command=go_back)
    back_btn.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

    def reload():
        last_update = home_update.cget('text')
        stage_page.destroy()
        open_stage(rec_np_id, rec_np_name, rec_user_name, rec_job_role, rec_rights, stage_name, search_function, last_update)
    refresh_btn = ttk.Button(np_details_frm, text='Refresh', command=reload)
    refresh_btn.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

    sep_1 = ttk.Separator(np_details_frm, orient="vertical")
    sep_1.grid(row=1, column=2, sticky="ew", padx=5, pady=10)

    np_id_lbl = ttk.Label(np_details_frm, text=' NP ID:', font=("Arial", 11, "bold"))
    np_id_lbl.grid(row=1, column=3, padx=2, pady=10, sticky="ew")

    np_id = ttk.Label(np_details_frm, text=rec_np_id, font=("Arial", 11))
    np_id.grid(row=1, column=4, padx=2, pady=10, sticky="ew")

    sep_2 = ttk.Separator(np_details_frm, orient="vertical")
    sep_2.grid(row=1, column=5, sticky="ew", padx=5, pady=10)

    np_name_lbl = ttk.Label(np_details_frm, text='NP Name:', font=("Arial", 11, "bold"))
    np_name_lbl.grid(row=1, column=6, padx=2, pady=10, sticky="ew")

    np_name = ttk.Label(np_details_frm, text=rec_np_name, font=("Arial", 11))
    np_name.grid(row=1, column=7, padx=2, pady=10, sticky="ew")

    sep_3 = ttk.Separator(np_details_frm, orient="vertical")
    sep_3.grid(row=1, column=8, sticky="ew", padx=5, pady=10)

    user_name_lbl = ttk.Label(np_details_frm, text='User Name:', font=("Arial", 11, "bold"))
    user_name_lbl.grid(row=1, column=9, padx=2, pady=10, sticky="ew")

    user_name = ttk.Label(np_details_frm, text=rec_user_name, font=("Arial", 11))
    user_name.grid(row=1, column=10, padx=2, pady=10, sticky="ew")

    sep_4 = ttk.Separator(np_details_frm, orient="vertical")
    sep_4.grid(row=1, column=11, sticky="ew", padx=5, pady=10)

    job_role_lbl = ttk.Label(np_details_frm, text='Job Role:', font=("Arial", 11, "bold"))
    job_role_lbl.grid(row=1, column=12, padx=2, pady=10, sticky="ew")

    job_role = ttk.Label(np_details_frm, text=rec_job_role, font=("Arial", 11))
    job_role.grid(row=1, column=13, padx=2, pady=10, sticky="ew")

    sep_5 = ttk.Separator(np_details_frm, orient="vertical")
    sep_5.grid(row=1, column=14, sticky="ew", padx=5, pady=10)

    progress = ttk.Label(np_details_frm, text="", font=("Arial", 11, "bold"), foreground="#00FF00")
    progress.grid(row=1, column=15, padx=2, pady=10, sticky="ew")

    sep_6 = ttk.Separator(np_details_frm, orient="vertical")
    sep_6.grid(row=1, column=16, sticky="ew", padx=5, pady=10)

    # -> State [Read Only]
    if rec_rights == "Read Only":

        read_only = ttk.Label(np_details_frm, text="Read Only", font=("Arial", 11, "bold"), foreground="#FF8C00")
        read_only.grid(row=1, column=17, padx=2, pady=10, sticky="ew")

        sep_7 = ttk.Separator(np_details_frm, orient="vertical")
        sep_7.grid(row=1, column=18, sticky="ew", padx=5, pady=10)

    # -> HOME PAGE UPDATE REFERENCE
    home_update = ttk.Label(np_details_frm, text=last_update, font=("Arial", 11, "bold"), foreground="#222222")
    home_update.grid(row=1, column=19, padx=2, pady=10, sticky="ew")

    # ---------- SCROLLABLE FRAME CONTAINER ---------->
    container = ttk.Frame(stage_page)
    container.grid(row=2, column=0, sticky="nsew", padx=12, pady=12, columnspan=5)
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

    # ---------- MAIN FRAME ---------->
    main_frame = ttk.Frame(canvas)
    frame_window = canvas.create_window((0, 0), window=main_frame, anchor="nw")
    main_frame.columnconfigure(3, weight=1)

    # ---------- HEADERS ---------->
    head_ls = ['No.', 'Parameter', 'Type', 'Information', 'Date', 'Save', 'Saved by', 'Saved date-time']
    for n, head in enumerate(head_ls):
        xhead = ttk.Label(main_frame, text=head, font=("Arial", 12, 'bold'), foreground='#E0E0E0')
        xhead.grid(row=0, column=n, padx=5, pady=10, sticky="ew")

    # ---------- DATA SEPARATOR ---------->
    separator1 = ttk.Separator(main_frame, orient="horizontal")
    separator1.grid(row=1, column=0, sticky="ew", pady=5, columnspan=8)

    # ---------- STAGE PARAMETERS READ FROM EXCEL ---------->
    df = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name=stage_name)
    # -> SQL Wise Parameters List
    sql_col_ls = df["sql_col_ls"].tolist()
    sql_cols = ",".join(sql_col_ls)
    # -> Just Read Parameters List
    parameter_ls = df["parameter_ls"].tolist()
    # -> SQL Data-types List
    data_typs = df["data_typs"].tolist()
    # -> Get History
    his_data = StagesSQLFunction.get_history(parameter_ls, rec_np_id, stage_name)
    history_ls = his_data.set_index(his_data.columns[0]).apply(lambda row: row.tolist(), axis=1).to_dict()

    entry_vars = []
    image_refs = []
    entry_by_labels = []
    entry_dt_labels = []
    try:
        sql_data_ls = StagesSQLFunction.data_download(sql_cols, rec_np_id)  # <-- FETCHING THE SQL DATA
        full_len = len(sql_data_ls)
        fill_len = len([item for item in sql_data_ls if item != '' and item != None and item != 'Pending' and item != 'Onboarding in Progress'])
        pr = round((fill_len / full_len) * 100)
        progress.config(text=f'{pr}% [{full_len}/{fill_len}]')
    except Exception as e:
        messagebox.showwarning("SQL Data Download Error", e, parent=stage_page)

    # ---------- PARAMETERS DESIGNING ---------->
    for n, (parameter, sql_data, data_typ) in enumerate(zip(parameter_ls, sql_data_ls, data_typs), start=2):

        # -> No.
        num_lbl = ttk.Label(main_frame, text=n - 1, font=("Arial", 10))
        num_lbl.grid(row=n, column=0, padx=5, pady=10, sticky="w")

        # -> Caption
        xparameter = ttk.Label(main_frame, text=parameter + ":", font=("Arial", 10))
        xparameter.grid(row=n, column=1, padx=5, pady=10, sticky="w")

        # Type - Images
        if data_typ == "t":
            img_path = os.path.join(os.getcwd(), "Images", "Text.png")
        elif data_typ == "n":
            img_path = os.path.join(os.getcwd(), "Images", "Num.png")
        elif data_typ == "f":
            img_path = os.path.join(os.getcwd(), "Images", "Formulated.png")
        elif data_typ == "d":
            img_path = os.path.join(os.getcwd(), "Images", "Date.png")
        image = Image.open(img_path)
        image = image.resize((25, 25))
        photo = ImageTk.PhotoImage(image)  # Convert to PhotoImage
        image_refs.append(photo)
        dt_logo = tk.Label(main_frame, image=photo)
        dt_logo.grid(row=n, column=2)

        # Information
        var = tk.StringVar(value=sql_data)  # Create StringVar and set value
        entry_vars.append(var)
        xtb = ttk.Entry(main_frame, textvariable=var)
        xtb.grid(row=n, column=3, padx=5, pady=10, sticky="ew")
        if data_typ == "f" or data_typ == 'd':
            xtb.config(state="readonly")

        # Select Date
        if data_typ == "d":
            custom_font = tkfont.Font(family="Segoe UI", size=10)
            date_btn = Button(main_frame, text="📆", font=custom_font, command=lambda e=xtb: SimpleCalendarPopup(main_frame, e))
            date_btn.grid(row=n, column=4, padx=5, pady=10)

        # -> Save
        btn = ttk.Button(main_frame, text="Save", command=lambda row=n-1, v=var: save_button_clicked(row, v))
        btn.grid(row=n, column=5, padx=5, pady=10)
        if rec_rights == "Read Only" or data_typ == "f":
            btn.config(state="disabled")

        # -> Saved by
        entry_by = history_ls.get(parameter, '--')[0]
        entry_by_lbl = ttk.Label(main_frame, text=entry_by)
        entry_by_lbl.grid(row=n, column=6, padx=5, pady=10)
        entry_by_labels.append(entry_by_lbl)   # Store reference in list

        # -> Saved date-time
        entry_dt = history_ls.get(parameter, '--')[1]
        if entry_dt != '-':
            try:
                entry_dt = datetime.strptime(str(entry_dt), '%Y-%m-%d %H:%M:%S.%f').strftime('%m-%d-%Y %I:%M %p')
            except:
                entry_dt = datetime.strptime(str(entry_dt), '%Y-%m-%d %H:%M:%S').strftime('%m-%d-%Y %I:%M %p')
        entry_dt_lbl = ttk.Label(main_frame, text=entry_dt)
        entry_dt_lbl.grid(row=n, column=7, padx=5, pady=10)
        entry_dt_labels.append(entry_dt_lbl)  # Store reference in list

    # Function to update scroll region and frame width
    def update_scroll_region(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(frame_window, width=canvas.winfo_width())  # Ensure full-width expansion
    canvas.bind("<Configure>", update_scroll_region)

    # ---------- FUNCTION ---------->
    def save_button_clicked(row, var):
        text_value = var.get().strip()  # Get text from the corresponding entry box
        if text_value == "":
            messagebox.showwarning("Empty Value", "Please enter the data to continue.", parent=stage_page)
        else:
            data_typ = data_typs[row-1]
            if check_data_type(text_value, data_typ) == True:
                stage_page.lift()
                stage_page.focus_force()
                response = messagebox.askyesno("Save Confirmation", f"Are you sure you want to save?\n\nCaption: {parameter_ls[row-1]}\nInformation: {text_value}", parent=stage_page)
                if response:
                    try:  # Data upload to SQL
                        table_name = stages_dictionary[stage_name]
                        ans = StagesSQLFunction.data_upload_to_sql(table_name, sql_col_ls[row-1], text_value, rec_np_id)
                        if ans == True:
                            StagesSQLFunction.data_upload_to_history(rec_np_id, rec_user_name, stage_name, parameter_ls[row-1], text_value)
                            entry_by_labels[row-1].config(text=rec_user_name, foreground="#00FF00")
                            entry_dt_labels[row-1].config(text=datetime.now().strftime("%m-%d-%Y %I:%M %p"), foreground="#00FF00")
                            home_update.config(text='1')
                    except Exception as e:
                        messagebox.showwarning("Saving Error", e, parent=stage_page)

    # --> CHECK DATA TYPE
    def check_data_type(text_value, data_typ):
        if data_typ == 'n':    # <-- Check number
            result = bool(re.search(r"^(\d+)$", text_value))
            if result == False:
                messagebox.showwarning("Data Type Error", "Please enter the data in the numeric format", parent=stage_page)
        elif data_typ == 'd':  # <-- Check Date format
            result = bool(re.search(r"^(0[1-9]|1[0-2])[-/](0[1-9]|[12][0-9]|3[01])[-/](\d{4})$", text_value))
            if result == False:
                messagebox.showwarning("Data Type Error", "Please enter the data in the date format [MM/DD/YYYY]", parent=stage_page)
        else:
            result = True
        return result

    # ---------- FOOTER---------->
    separator1 = ttk.Separator(stage_page, orient="horizontal")
    separator1.grid(row=3, column=0, sticky="ew", pady=5, columnspan=8)

    data_typ_frm = ttk.Frame(stage_page)
    data_typ_frm.grid(row=4, column=0, padx=12, sticky="ew")

    data_typ_lbl = ttk.Label(data_typ_frm, text="\tData types:\t", font=("Arial", 10, "bold"))
    data_typ_lbl.grid(row=0, column=0, padx=2, pady=10, sticky="w")

    try:
        c = 1
        img_ls = ['Text', 'Num', 'Date', 'Formulated']  # Image names
        img_dtls = [
            "Text: Alpha-Numeric like 'Abc123'",
            "Number: Numeric value like '12345'",
            "Date: Format like 'MM/DD/YYYY'",
            "Formulated: Auto change as per the formulas"
        ]
        for (img_nm, img_dtl) in zip(img_ls, img_dtls):
            img_path = os.path.join(os.getcwd(), "Images", f"{img_nm}.png")
            image = Image.open(img_path).resize((25, 25))
            photo = ImageTk.PhotoImage(image)
            adv_logo = tk.Label(data_typ_frm, image=photo)
            adv_logo.image = photo  # <-- Keep image reference alive
            adv_logo.grid(row=0, column=c)
            c += 1
            ttk.Label(data_typ_frm, text=img_dtl).grid(row=0, column=c, padx=5, sticky="ew")
            c += 1
            ttk.Label(data_typ_frm, text="  ").grid(row=0, column=c, sticky="ew")
            c += 1
    except Exception as e:
        messagebox.showwarning("Image Error", str(e), parent=stage_page)

    separator2 = ttk.Separator(stage_page, orient="horizontal")
    separator2.grid(row=5, column=0, sticky="ew", pady=5, columnspan=8)

