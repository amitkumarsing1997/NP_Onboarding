
import os
import sys
import pytz
import time
import math
import Stage
import pyodbc
import AddNewNP
import warnings
import DupNPName
import Dashboard
import subprocess
import UserList
import webbrowser
import pandas as pd
import tkinter as tk
import StagesSQLFunction
import ttkbootstrap as tb
from datetime import date
from threading import Thread
from datetime import datetime
from PIL import Image, ImageTk
from tkinter import messagebox
from tkinter import ttk, filedialog
start_time = None
dashboard_window = None
import NpDetails

warnings.filterwarnings("ignore")
my_user_name = sys.argv[1]  # str
my_job_role = sys.argv[2]   # str
my_rights = sys.argv[3].split('|')   # list
pythonw = os.path.join(sys.exec_prefix, 'pythonw.exe')

# STAGES WISE EXCEL SHEET NAME
s1_name = "Pre Onboarding"
s2_name = "Onboarding and Credentialing"
s3_name = "Training"
s4_name = "Procurement"
s5_name = "Support"
s6_name = "HRBP"
stages_ls = [s1_name, s2_name, s3_name, s4_name, s5_name, s6_name]

# ------------------------------------- GET NP ID AND NAME FOR SEARCH BOX -------------------------------------
def get_sql_data(query):
    conn = pyodbc.connect(
        "DRIVER={SQL Server};"
        "SERVER=P2.PHA.advantmed.com;"
        "DATABASE=PHAAnalytics;"
        "Trusted_Connection=yes;"
    )
    cursor = conn.cursor()
    cursor.execute(query)
    rows = cursor.fetchall()
    npid_list = [list(row) for row in rows]
    conn.close()
    return npid_list

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# ------------------------------------------- AUTO FILL SEARCH VALUE -------------------------------------------
class AutocompleteEntry(tk.Entry):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self._completion_list = []
        self._hits = []
        self._hit_index = 0
        self.bind('<KeyRelease>', self.handle_keyrelease)
        self.bind('<BackSpace>', self.handle_keyrelease)  # Bind backspace to trigger suggestions update

    def set_completion_list(self, completion_list):
        """Set the list of options."""
        self._completion_list = sorted(completion_list, key=str)  # Ensure list is sorted as strings

    def handle_keyrelease(self, event):
        """Handle key release events to show filtered suggestions."""
        value = self.get()

        # If the input is empty, reset the hits list
        if value == '':
            self._hits = []
            self.delete(0, tk.END)
            return

        # Filter the list based on user input by converting each item to a string
        self._hits = [item for item in self._completion_list if str(item).lower().startswith(value.lower())]

        # If there are matches, autofill with the first match
        if self._hits:
            self.delete(0, tk.END)
            self.insert(0, str(self._hits[0]))  # Auto-fill with the first match
            self.select_range(len(value), len(str(self._hits[0])))  # Select the part of the text that was auto-filled
        # else:
        #     self.delete(0, tk.END)  # Clear the entry if no match

    def clear(self):
        """Clear the text entry box."""
        self.delete(0, tk.END)

# ------------------------------------------- COMMENTS DISPLAY -------------------------------------------
def comments_update(search_val):
    comments_clear()
    comment_df = StagesSQLFunction.get_comment(search_val)
    comments_lbl.config(text=f'Comments {len(comment_df)}')
    for i in range(len(comment_df)):
        # Comments data from SQL
        comm_username = comment_df.iloc[i]['Username']
        comm_datetime = comment_df.iloc[i]['DateTime'].strftime('%m-%d-%Y %I:%M:%S %p')
        comm_by = comm_username + ' ~ ' + comm_datetime
        comment_txt = comment_df.iloc[i]['Comment']
        # Time comparison with 5 min
        comm_dt = datetime.strptime(comm_datetime, '%m-%d-%Y %I:%M:%S %p')
        # current_dt = datetime.now()
        current_dt = get_sql_data("SELECT GETDATE()")[0][0]
        time_diff = abs((current_dt - comm_dt).total_seconds())
        # Comments Frame (1 Row, 2 Columns)
        comment_frm = ttk.Frame(scrollable_frame)
        comment_frm.pack(fill="x", padx=10, pady=5, anchor="w")
        # Grid Layout for Left (com_by) & Right (com_del)
        comment_frm.columnconfigure(0, weight=1)
        comment_frm.columnconfigure(1, weight=0)
        # Comment Text Box (Below, Spanning 2 Columns)
        calculated_height = calculate_text_height(comment_txt, 50)
        comment = tk.Text(comment_frm, font=("Arial", 10), height=calculated_height, width=50, bg="#2A2A2A", fg="white", wrap="word", borderwidth=1)
        comment.insert("1.0", comment_txt)
        comment.config(state="disabled")  # Lock the text box
        comment.grid(row=1, column=0, columnspan=3, sticky="ew", padx=0, pady=0)
        # Comments By (Left)
        com_by = ttk.Label(comment_frm, text=comm_by, background='#393939', font=("Arial", 9, "bold"), bootstyle="light")
        com_by.grid(row=0, column=0, sticky="ew")
        if comm_username.lower() == my_user_name.lower() and time_diff <= 300:  # 300 = 60 x 5 Min
            # Edit Comment (Right)
            com_edit = ttk.Label(comment_frm, text='Edit   ', background='#393939', font=("Arial", 9), foreground="#00FFFF", cursor="hand2")
            com_edit.grid(row=0, column=1, sticky="e")
            com_edit.bind("<Button-1>", lambda event, text=comm_by, xcomment=comment, xcom_edit=com_edit: edit_comment(event, text, xcomment, xcom_edit))
            # Delete Comment (Right)
            com_del = ttk.Label(comment_frm, text=' ❌ ', background='#990000', font=("Arial", 9), foreground="#FFFFFF", cursor="hand2")
            com_del.grid(row=0, column=2, sticky="e")
            com_del.bind("<Button-1>", lambda event, text=comm_by: delete_comment(event, text))

def calculate_text_height(text, width_chars):
    # Split the text into lines manually accounting for word wrapping
    lines = 0
    for line in text.split('\n'):
        wrapped_lines = math.ceil(len(line) / width_chars)
        lines += max(wrapped_lines, 1)
    return lines

def comments_clear():
    for widget in scrollable_frame.winfo_children():
        widget.destroy()

# --> EDIT COMMENT
def edit_comment(event, text, comment_box, com_edit):
    comm_datetime = text.split(' ~ ')[1]
    comm_dt = datetime.strptime(comm_datetime, '%m-%d-%Y %I:%M:%S %p')
    # current_dt = datetime.now()
    current_dt = get_sql_data("SELECT GETDATE()")[0][0]
    time_diff = abs((current_dt - comm_dt).total_seconds())
    if time_diff <= 300:
        if com_edit.cget('text').strip() == 'Edit':
            com_edit.config(text="Save    ", foreground="#00FF00")
            comment_box.config(state="normal", background='#003366')
        else:
            comment_text = comment_box.get("1.0", "end-1c")
            StagesSQLFunction.edit_comment(comment_text, comm_datetime)
            com_edit.config(text="Edit    ", foreground="#00FFFF")
            comment_box.config(state="disabled", background='#2A2A2A')
    else:
        messagebox.showerror("Comment Modification", "The 5-minute time window for comment modification has expired.")

# --> DELETE COMMENT
def delete_comment(event, text):
    comm_username = text.split(' ~ ')[0]
    comm_datetime = text.split(' ~ ')[1]
    comm_dt = datetime.strptime(comm_datetime, '%m-%d-%Y %I:%M:%S %p')
    # current_dt = datetime.now()
    current_dt = get_sql_data("SELECT GETDATE()")[0][0]
    time_diff = abs((current_dt - comm_dt).total_seconds())
    if time_diff <= 300:
        response = messagebox.askyesno("Comment Deletion", f"Are you sure you want to delete this comment?")
        if response:
            StagesSQLFunction.delete_comment(comm_username, comm_datetime)
            comments_update(np_id.cget("text"))
    else:
        messagebox.showerror("Comment Deletion", "The 5-minute time window for comment deletion has expired.")

# ------------------------------------------- SEARCH NP DETAILS -------------------------------------------
def search_function(event=None):
    if np_search_box.get().strip() == "":
        messagebox.showwarning('Invalid NPID', 'Kindly search for the NPID first.')
    else:
        try:
            Thread(target=run_loading(0)).start()
            search_val = np_search_box.get()
            if search_val != "":
                has_number = any(char.isdigit() for char in search_val)
                if has_number:

                    # UPDATE 18/08/2025
                    # xnp_name = get_sql_data(f"SELECT NP_Name FROM Np_onboarding_NP_Detials WHERE Emp_id = '{search_val}'")[0][0]
                    xnp_name = get_sql_data(f"SELECT NP_Name FROM Np_onboarding_NP_Detials WHERE (CASE WHEN New_Emp_Id IS NULL THEN Emp_id ELSE New_Emp_Id END) = '{search_val}'")[0][0]
                    xnp_status = get_sql_data(f"SELECT NP_Status_in_SF FROM vNp_Onboarding_Master_Test A LEFT JOIN Np_onboarding_NP_Detials B  ON A.Emp_id = B.Emp_id WHERE B.Emp_id = '{search_val}' or B.NEW_Emp_ID = '{search_val}'")[0][0]
                    if xnp_status == None: xnp_status = '--'
                    fg = "#00FF00" if xnp_status == "Active" else "#FF8C00"
                    np_id.config(text=search_val)
                    np_name.config(text=xnp_name)
                    np_status.config(text=xnp_status, foreground=fg)

                    # --> ALL STAGES LOOP:
                    counts = [s1_count, s2_count, s3_count, s4_count, s5_count, s6_count]
                    stages = [s1_name, s2_name, s3_name, s4_name, s5_name, s6_name]
                    percentages = [s1_percentage, s2_percentage, s3_percentage, s4_percentage, s5_percentage, s6_percentage]
                    progresss = [s1_progress, s2_progress, s3_progress, s4_progress, s5_progress, s6_progress]
                    last_updates = [s1_last_update, s2_last_update, s3_last_update, s4_last_update, s5_last_update, s6_last_update]

                    for (count, stage, percentage, progress, last_update) in zip(counts, stages, percentages, progresss, last_updates):
                        df = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name=stage)
                        sql_col_ls = df["sql_col_ls"].tolist()
                        sql_cols = ",".join(sql_col_ls)
                        sql_data = StagesSQLFunction.data_download(sql_cols, search_val)
                        if len(sql_data) > 0:
                            full_len = len(sql_data)
                            fill_len = len([item for item in sql_data if item != '' and item != None and item != 'Pending' and item != 'Onboarding in Progress'])
                            pr = round((fill_len / full_len) * 100)
                            count.config(text=f'[{full_len}/{fill_len}]')
                            update_percentage(0, pr, percentage, progress)  # <-- Function Call
                        last_update_ls = StagesSQLFunction.last_update(search_val, stage)
                        if last_update_ls == "-":
                            last_update.config(text=f'Last updated: -- | By: --')
                        else:
                            last_update.config(text=f'Last updated: {last_update_ls[0]} | By: {last_update_ls[1]}')
                    comments_update(search_val)  # <-- Function Call

                elif isinstance(search_val, str):
                    query = f"""SELECT
                                    (CASE WHEN New_Emp_Id IS NULL THEN Emp_id ELSE New_Emp_Id END) AS Emp_ID
                                FROM
                                    Np_onboarding_NP_Detials
                                WHERE
                                    NP_Name = '{search_val}'
                            """
                    npid = get_sql_data(query)
                    if len(npid) <= 1:
                        np_search_box.delete(0, tk.END)
                        np_search_box.insert(0, npid)
                        if len(npid) > 0:
                            search_function()
                        else:
                            messagebox.showinfo('NP not found!', f'NP not found!, Invalid NP Name')
                    else:
                        DupNPName.open_dup_npnames(search_val, npid, np_search_box, search_function)
        except Exception as e:
            messagebox.showinfo('NP not found!', f'NP not found!, Invalid NPID or NP Name\n{str(e)}')

def update_percentage(p, pr, stage, progress):
    if p == 100:
        fg = "#00CC00"
    elif p == 0:
        fg = "#FF8000"
    else:
        fg = "#FFFFFF"
    if p <= pr:
        progress['value'] = p
        if p == 0:
            stage.config(text=f'   {p}%', foreground=fg)
        elif p == 100:
            stage.config(text=f'{p}%', foreground=fg)
        else:
            stage.config(text=f'  {p}%', foreground=fg)
        stage.after(10, update_percentage, p + 1, pr, stage, progress)

# --> CLEAR NP SEARCH BOX
def clear_search(event):
    np_search_box.clear()

# --> LOADING
def run_loading(p):
    if p <= 101:
        loading['value'] = p
        loading.after(25, run_loading, p + 1)
    else:
        loading['value'] = 0

def update_timer():
    elapsed = int(time.time() - start_time)   # elapsed seconds since form open
    hrs, rem = divmod(elapsed, 3600)
    mins, secs = divmod(rem, 60)
    date.config(text=f"{hrs:02}:{mins:02}:{secs:02}")  # HH:mm:ss
    root.after(1000, update_timer)  # update every second

# ------------------------------------------- MAIN WINDOW CODE -------------------------------------------
root = tb.Window(themename="darkly")
root.title("NP Onboarding - Home")
screen_width = root.winfo_screenwidth()-200
screen_height = root.winfo_screenheight()-200
root.geometry(f"{screen_width}x{screen_height}")
root.columnconfigure(0, weight=1)
root.configure(bg="#000000")  # <- Black
root.state("zoomed")

# ---------- LOGO ---------->
try:
    if hasattr(sys, '_MEIPASS'):
        icon_path = os.path.join(sys._MEIPASS, 'logo.ico')  # for PyInstaller
    else:
        icon_path = 'logo.ico'
    root.iconbitmap(icon_path)
except Exception as e:
    print(e)

# ---------- TOP MENU BAR ---------->
def user_list():
    try:
        UserList.open_user_list()
    except Exception as e:
        messagebox.showerror("Error", e)

def help_msg():
    try:
        pdf_path = resource_path("Images/NP Onboarding - User Manual.pdf")
        # pdf_path = os.path.abspath("example.pdf")  # Replace with your actual PDF file name
        webbrowser.open_new(f"file:///{pdf_path}")
    except:
        msg = f"Hello {my_user_name},\n\nIf you require any assistance with NP Onboarding, please contact PHA-Automations@advantmed.com"
        messagebox.showinfo('Help', msg)

def logout():
    try:
        root.destroy()
        # PY TO EXE:
        try:
            exe_path = os.path.join(os.path.dirname(sys.executable), "NP_Onboarding.exe")
            subprocess.Popen([exe_path])
        except:
            subprocess.Popen([pythonw, "NP_Onboarding.py"])
    except Exception as e:
        messagebox.showerror("Error", e)

def get_npid_npnames():
    # UPDATE 18/08/2025
    # query_getid = "SELECT DISTINCT Emp_ID FROM Np_onboarding_NP_Detials ORDER BY Emp_ID"
    query_getid = "SELECT DISTINCT (CASE WHEN New_Emp_Id IS NULL THEN Emp_id ELSE New_Emp_Id END) FROM Np_onboarding_NP_Detials ORDER BY (CASE WHEN New_Emp_Id IS NULL THEN Emp_id ELSE New_Emp_Id END)"
    query_getname = "SELECT DISTINCT NP_Name FROM Np_onboarding_NP_Detials ORDER BY NP_Name"
    np_id_ls = get_sql_data(query_getid)
    np_name_ls = get_sql_data(query_getname)
    np_search_box_data = [item for sublist in np_id_ls + np_name_ls for item in sublist]
    np_search_box.set_completion_list(np_search_box_data)

def export_to_excel_master():
    master_df = StagesSQLFunction.export_to_excel_master(stages_ls)
    current_dt = datetime.now().strftime("%d%m%y%H%M%S")
    downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    file_name = f'NP_Onboarding_Master_Report_{current_dt}.xlsx'
    file_path = os.path.join(downloads_folder, file_name)
    master_df.to_excel(file_path, index=False)
    messagebox.showinfo("NP Data successfully downloaded", f"NP Onboarding Master data successfully downloaded in the download folder.\n\nFile name: {file_name}")
    os.startfile(file_path)

menu_bar = tk.Menu(root)
root.config(menu=menu_bar)

menu = tk.Menu(root)
menu.add_cascade(label="Refresh", command=get_npid_npnames)
menu.add_cascade(label="User management", command=user_list)
menu.add_cascade(label="Export to excel master report", command=export_to_excel_master)
menu_bar.add_cascade(label="Menu", menu=menu)

more = tk.Menu(root)
more.add_cascade(label="Help", command=help_msg)
more.add_cascade(label="Logout", command=logout)
more.add_cascade(label="Exit", command=root.quit)
menu_bar.add_cascade(label="More", menu=more)

# ---------- HEADER ---------->
head = ttk.Label(root, text='NP Onboarding', background='#7F87F2', anchor="center", font=("Arial", 14))
head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=3)

# ---------- MAIN FRAME ---------->
main_frame = ttk.Frame(root)
main_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=0)
main_frame.columnconfigure(1, weight=1)

# # ---------- SEARCH LOGO ---------->
# img_path = fr"{os.getcwd()}\Images\Search.png"
img_path = resource_path("Images/Search.png")
image1 = Image.open(img_path)
image1 = image1.resize((25, 25))
photo1 = ImageTk.PhotoImage(image1)
search_logo = tk.Label(main_frame, image=photo1)
search_logo.grid(row=1, column=0, padx=20)

# --> NP SEARCH BOX
np_search_box = AutocompleteEntry(main_frame)
get_npid_npnames()
np_search_box.grid(row=1, column=1, padx=0, pady=10, sticky='ew')
np_search_box.bind("<Return>", search_function)

# --> CLEAR SEARCH BOX - BUTTON
clear_btn = ttk.Label(main_frame, text="❌", background="#990000", font=("Arial", 10), cursor="hand2")
clear_btn.bind("<Button-1>", clear_search)
clear_btn.grid(row=1, column=2, padx=0, pady=10)

# --> SEARCH - BUTTON
search = ttk.Button(main_frame, text='Search', command=search_function)
search.grid(row=1, column=3, padx=5, pady=10)

# --> NP DETAILS - BUTTON
def open_np_details(event=None):  # <-- Send data to Np Details
    try:
        # Thread(target=run_loading(0)).start()
        # PY TO EXE:
        NpDetails.open_np_details(np_id.cget("text"), np_name.cget("text"), np_status.cget("text"), get_npid_npnames, job_role.cget('text'))
        # try:
        #     exe_path = os.path.join(os.path.dirname(sys.executable), "NpDetails.exe")
        #     subprocess.Popen([exe_path, xnp_id, xnp_name])
        # except:
        #     subprocess.Popen([pythonw, "NpDetails.py", xnp_id, xnp_name])
    except Exception as e:
        messagebox.showerror("Error", e)
np_details = ttk.Button(main_frame, text='NP Details', command=open_np_details)
np_details.grid(row=1, column=4, padx=5, pady=10)

# --> DOWNLOAD NP DETAILS - BUTTON
def download_np_details():
    if np_id.cget("text") == "":
        messagebox.showwarning('Invalid NPID', 'Kindly search for the NPID first.')
    else:
        StagesSQLFunction.download_np_details(np_id.cget("text"), np_name.cget('text'), stages_ls)
download_np_details = ttk.Button(main_frame, text='Download NP Details', command=download_np_details)
download_np_details.grid(row=1, column=5, padx=5, pady=10)

# --> ADD NEW NP - BUTTON
def add_new_np():
    try:
        AddNewNP.open_add_new_np(my_user_name, get_npid_npnames)
    except Exception as e:
        messagebox.showerror("Error", e)
add_new = ttk.Button(main_frame, text='➕ Add New NP', command=add_new_np)
add_new.grid(row=1, column=6, padx=5, pady=10)

# --> JOB ROLE - LOGO
separator_jobrole = ttk.Separator(main_frame, orient="vertical")
separator_jobrole.grid(row=1, column=7, sticky="ns", padx=10, pady=5)

img_path = resource_path("Images/JobRole.png")
image2 = Image.open(img_path)
image2 = image2.resize((25, 30))
photo2 = ImageTk.PhotoImage(image2)
jobrole_logo = tk.Label(main_frame, image=photo2)
jobrole_logo.grid(row=1, column=8, padx=10)

fg = "#FF8C00" if my_job_role == "Read Only" else "#FFFFFF"
job_role = ttk.Label(main_frame, text=my_job_role, font=("Arial", 12), foreground='#00FFFF')
job_role.grid(row=1, column=9, padx=1, pady=10)
if my_job_role == "Read Only": add_new.config(state='disabled')

separator_user = ttk.Separator(main_frame, orient="vertical")
separator_user.grid(row=1, column=10, sticky="ns", padx=10, pady=5)

# --> USER NAME - LOGO
img_path = resource_path("Images/UserName.png")
image3 = Image.open(img_path)
image3 = image3.resize((25, 25))
photo3 = ImageTk.PhotoImage(image3)
username_logo = tk.Label(main_frame, image=photo3)
username_logo.grid(row=1, column=11, padx=10)

user_name = ttk.Label(main_frame, text=my_user_name, font=("Arial", 12), foreground='#00FFFF')
user_name.grid(row=1, column=12, padx=1, pady=10)

separator_date = ttk.Separator(main_frame, orient="vertical")
separator_date.grid(row=1, column=13, sticky="ns", padx=10, pady=5)

# --> TODAY DATE - LOGO
img_path = resource_path("Images/Timer.png")
image4 = Image.open(img_path)
image4 = image4.resize((25, 25))
photo4 = ImageTk.PhotoImage(image4)
calendar_logo = tk.Label(main_frame, image=photo4)
calendar_logo.grid(row=1, column=14)

today_date = str(date.today().strftime("%B-%d-%Y"))
date = ttk.Label(main_frame, text="00:00:00", font=("Arial", 12), foreground='#00FF00')
date.grid(row=1, column=15, padx=10, pady=10)

# separator0 = ttk.Separator(main_frame, orient="horizontal")
# separator0.grid(row=2, column=0, sticky="ew", pady=5, columnspan=16)

loading = ttk.Progressbar(main_frame)
loading.grid(row=2, column=0, sticky="ew", pady=5, columnspan=16)

# ---------- NAME AND COMMENTS LABELS ---------->
# --> ID NAME FRAME
id_name_frm = ttk.Frame(main_frame)
id_name_frm.grid(row=3, column=0, padx=5, pady=0, sticky="ew", columnspan=10)
id_name_frm.columnconfigure([1, 3, 5], weight=1)

# --> NP ID
np_id_lbl = ttk.Label(id_name_frm, text='  NP ID:', background='#3E3B4F', anchor="center", font=("Arial", 12))
np_id_lbl.grid(row=0, column=0, padx=0, pady=5, sticky="ew")

np_id = ttk.Label(id_name_frm, text='', background='#3E3B4F', font=("Arial", 12))
np_id.grid(row=0, column=1, padx=0, pady=0, sticky="ew")

# --> NP NAME
np_name_lbl = ttk.Label(id_name_frm, text='NP Name:', background='#3E3B4F', anchor="center", font=("Arial", 12))
np_name_lbl.grid(row=0, column=2, padx=0, pady=0, sticky="ew")

np_name = ttk.Label(id_name_frm, text='', background='#3E3B4F', font=("Arial", 12))
np_name.grid(row=0, column=3, padx=0, pady=5, sticky="ew")

# --> NP STATUS - text='NP Status:'
np_status_lbl = ttk.Label(id_name_frm, text='NP status in SF:', background='#3E3B4F', anchor="center", font=("Arial", 12))
np_status_lbl.grid(row=0, column=4, padx=0, pady=0, sticky="ew")

status = ""  # Active
fg = "#FF8000" if status == "Active" else "#00CC00"
np_status = ttk.Label(id_name_frm, text=status, background='#3E3B4F', font=("Arial", 12), foreground=fg)
np_status.grid(row=0, column=5, padx=0, pady=5, sticky="ew")

# --> COMMENTS HEADER
comments_lbl = ttk.Label(main_frame, text='Comments', background='#3E3B4F', anchor="center", font=("Arial", 12))
comments_lbl.grid(row=3, column=10, padx=5, pady=5, sticky="ew", columnspan=6)

def ref_comm(event):
    if np_id.cget("text") != "":
        comments_update(np_id.cget("text"))
img_path = resource_path("Images/Refresh_Comm.png")
ref_comm_img = Image.open(img_path)
ref_comm_img = ref_comm_img.resize((22, 22))
ref_comm_pht = ImageTk.PhotoImage(ref_comm_img)
ref_comm_logo = tk.Label(main_frame, image=ref_comm_pht, cursor="hand2")
ref_comm_logo.bind("<Button-1>", ref_comm)
ref_comm_logo.grid(row=3, column=10)

# --------------------------------------- STAGES FRAMES --------------------------------------->
stages_bg = '#2A2A2A'
rights_e_fg = "#00CC00"
rights_r_fg = "#FF8000"

# ---------- SCROLLABLE FRAME CONTAINER ---------->
container = ttk.Frame(main_frame)
container.grid(row=4, column=0, sticky="nsew", padx=5, pady=5, columnspan=10)
container.columnconfigure(0, weight=1)
container.rowconfigure(0, weight=1)

# ---------- ADD SCROLLBAR IN THE FRAME ---------->
def _on_mousewheel1(event):
    canvas1.yview_scroll(int(-1 * (event.delta / 120)), "units")
canvas1 = tk.Canvas(container, bg="#000000", highlightthickness=0)
canvas1.grid(row=0, column=0, sticky="nsew")
canvas1.bind("<Enter>", lambda e: canvas1.bind_all("<MouseWheel>", _on_mousewheel1))
canvas1.bind("<Leave>", lambda e: canvas1.unbind_all("<MouseWheel>"))
scrollbar1 = ttk.Scrollbar(container, orient="vertical", command=canvas1.yview)
scrollbar1.grid(row=0, column=1, sticky="ns")
canvas1.configure(yscrollcommand=scrollbar1.set)

# ---------- MAIN FRAME ---------->
stage_frm = ttk.Frame(canvas1)
frame_window = canvas1.create_window((0, 0), window=stage_frm, anchor="nw")
stage_frm.columnconfigure(0, weight=1)

# -----------> STAGE1
stage1 = ttk.Frame(stage_frm, cursor="hand2")
stage1.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
stage1.columnconfigure(0, weight=1)

if "All Rights" in my_rights or s1_name in my_rights:
    rights = "Edit"
    img_path = fr"{os.getcwd()}\Images\Edit.png"
else:
    rights = "Read Only"
    img_path = fr"{os.getcwd()}\Images\ReadOnly.png"
s1image = Image.open(img_path)
s1image = s1image.resize((20, 20))
s1photo = ImageTk.PhotoImage(s1image)
s1_title = ttk.Label(stage1, text=f'Stage1: {s1_name}  ', image=s1photo, compound='right',  background=stages_bg, font=("Arial", 16))
s1_title.grid(row=0, column=0, sticky="ew")

s1_rights = ttk.Label(stage1, text=rights, background=stages_bg, font=("Arial", 16), foreground='#2A2A2A')
s1_rights.grid(row=0, column=2, sticky="ew")

s1_percentage = ttk.Label(stage1, text='0%', background=stages_bg, font=("Arial", 16))
s1_percentage.grid(row=0, column=3, sticky="e")

s1_last_update = ttk.Label(stage1, text='Last updated: -- | By: --', background=stages_bg, font=("Arial", 10), bootstyle="light")
s1_last_update.grid(row=1, column=0, columnspan=4, sticky="ew")

s1_count = ttk.Label(stage1, text='[0/0]', background=stages_bg, font=("Arial", 10))
s1_count.grid(row=1, column=3, sticky="e")

s1_progress = ttk.Progressbar(stage1)
s1_progress.grid(row=2, column=0, columnspan=5, sticky="ew")

def stage1_open(event):
    xnp_id = np_id.cget('text')
    if xnp_id != "":
        try:
            xnp_name = np_name.cget('text')
            xrights = s1_rights.cget('text').strip()
            Thread(target=run_loading(0)).start()
            Stage.open_stage(xnp_id, xnp_name, my_user_name, my_job_role, xrights, s1_name, search_function, '0')
        except Exception as e:
            messagebox.showerror("Error", e)
for widget in stage1.winfo_children():
    widget.bind("<Button-1>", stage1_open)  # <- Click Event

# -----------> STAGE2
stage2 = ttk.Frame(stage_frm, cursor="hand2")
stage2.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
stage2.columnconfigure(0, weight=1)

if "All Rights" in my_rights or s2_name in my_rights:
    rights = "Edit"
    img_path = fr"{os.getcwd()}\Images\Edit.png"
else:
    rights = "Read Only"
    img_path = fr"{os.getcwd()}\Images\ReadOnly.png"
s2image = Image.open(img_path)
s2image = s2image.resize((20, 20))
s2photo = ImageTk.PhotoImage(s2image)
s2_title = ttk.Label(stage2, text=f'Stage2: {s2_name}  ', image=s2photo, compound='right', background=stages_bg, font=("Arial", 16))
s2_title.grid(row=0, column=0, sticky="ew")

s2_rights = ttk.Label(stage2, text=rights, background=stages_bg, font=("Arial", 16), foreground='#2A2A2A')
s2_rights.grid(row=0, column=2, sticky="ew")

s2_percentage = ttk.Label(stage2, text='0%', background=stages_bg, font=("Arial", 16))
s2_percentage.grid(row=0, column=3, sticky="e")

s2_last_update = ttk.Label(stage2, text='Last updated: -- | By: --', background=stages_bg, font=("Arial", 10), bootstyle="light")
s2_last_update.grid(row=1, column=0, columnspan=4, sticky="ew")

s2_count = ttk.Label(stage2, text='[0/0]', background=stages_bg, font=("Arial", 10))
s2_count.grid(row=1, column=3, sticky="e")

s2_progress = ttk.Progressbar(stage2)
s2_progress.grid(row=2, column=0, columnspan=5, sticky="ew")

def stage2_open(event):
    xnp_id = np_id.cget('text')
    if xnp_id != "":
        try:
            xnp_name = np_name.cget('text')
            xrights = s2_rights.cget('text').strip()
            Thread(target=run_loading(0)).start()
            Stage.open_stage(xnp_id, xnp_name, my_user_name, my_job_role, xrights, s2_name, search_function, '0')
        except Exception as e:
            messagebox.showerror("Error", e)
for widget in stage2.winfo_children():
    widget.bind("<Button-1>", stage2_open)  # <- Click Event

# -----------> STAGE3
stage3 = ttk.Frame(stage_frm, cursor="hand2")
stage3.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
stage3.columnconfigure(0, weight=1)

if "All Rights" in my_rights or s3_name in my_rights:
    rights = "Edit"
    img_path = fr"{os.getcwd()}\Images\Edit.png"
else:
    rights = "Read Only"
    img_path = fr"{os.getcwd()}\Images\ReadOnly.png"
s3image = Image.open(img_path)
s3image = s3image.resize((20, 20))
s3photo = ImageTk.PhotoImage(s3image)
s3_title = ttk.Label(stage3, text=f'Stage3: {s3_name}  ', image=s3photo, compound='right', background=stages_bg, font=("Arial", 16))
s3_title.grid(row=0, column=0, sticky="ew")

s3_rights = ttk.Label(stage3, text=rights, background=stages_bg, font=("Arial", 16), foreground='#2A2A2A')
s3_rights.grid(row=0, column=2, sticky="ew")

s3_percentage = ttk.Label(stage3, text='0%', background=stages_bg, font=("Arial", 16))
s3_percentage.grid(row=0, column=3, sticky="e")

s3_last_update = ttk.Label(stage3, text='Last updated: -- | By: --', background=stages_bg, font=("Arial", 10), bootstyle="light")
s3_last_update.grid(row=1, column=0, columnspan=4, sticky="ew")

s3_count = ttk.Label(stage3, text='[0/0]', background=stages_bg, font=("Arial", 10))
s3_count.grid(row=1, column=3, sticky="e")

s3_progress = ttk.Progressbar(stage3)
s3_progress.grid(row=2, column=0, columnspan=5, sticky="ew")

def stage3_open(event):
    xnp_id = np_id.cget('text')
    if xnp_id != "":
        try:
            xnp_name = np_name.cget('text')
            xrights = s3_rights.cget('text').strip()
            Thread(target=run_loading(0)).start()
            Stage.open_stage(xnp_id, xnp_name, my_user_name, my_job_role, xrights, s3_name, search_function, '0')
        except Exception as e:
            messagebox.showerror("Error", e)
for widget in stage3.winfo_children():
    widget.bind("<Button-1>", stage3_open)  # <- Click Event

# -----------> STAGE4
stage4 = ttk.Frame(stage_frm, cursor="hand2")
stage4.grid(row=3, column=0, sticky="ew", padx=10, pady=10)
stage4.columnconfigure(0, weight=1)

if "All Rights" in my_rights or s4_name in my_rights:
    rights = "Edit"
    img_path = fr"{os.getcwd()}\Images\Edit.png"
else:
    rights = "Read Only"
    img_path = fr"{os.getcwd()}\Images\ReadOnly.png"
s4image = Image.open(img_path)
s4image = s4image.resize((20, 20))
s4photo = ImageTk.PhotoImage(s4image)
s4_title = ttk.Label(stage4, text=f'Stage4: {s4_name}  ', image=s4photo, compound='right', background=stages_bg, font=("Arial", 16))
s4_title.grid(row=0, column=0, sticky="ew")

s4_rights = ttk.Label(stage4, text=rights, background=stages_bg, font=("Arial", 16), foreground='#2A2A2A')
s4_rights.grid(row=0, column=2, sticky="ew")

s4_percentage = ttk.Label(stage4, text='0%', background=stages_bg, font=("Arial", 16))
s4_percentage.grid(row=0, column=3, sticky="e")

s4_last_update = ttk.Label(stage4, text='Last updated: -- | By: --', background=stages_bg, font=("Arial", 10), bootstyle="light")
s4_last_update.grid(row=1, column=0, columnspan=4, sticky="ew")

s4_count = ttk.Label(stage4, text='[0/0]', background=stages_bg, font=("Arial", 10))
s4_count.grid(row=1, column=3, sticky="e")

s4_progress = ttk.Progressbar(stage4)
s4_progress.grid(row=2, column=0, columnspan=5, sticky="ew")

def stage4_open(event):
    xnp_id = np_id.cget('text')
    if xnp_id != "":
        try:
            xnp_name = np_name.cget('text')
            xrights = s4_rights.cget('text').strip()
            Thread(target=run_loading(0)).start()
            Stage.open_stage(xnp_id, xnp_name, my_user_name, my_job_role, xrights, s4_name, search_function, '0')
        except Exception as e:
            messagebox.showerror("Error", e)
for widget in stage4.winfo_children():
    widget.bind("<Button-1>", stage4_open)  # <- Click Event

# -----------> STAGE5
stage5 = ttk.Frame(stage_frm, cursor="hand2")
stage5.grid(row=4, column=0, sticky="ew", padx=10, pady=10)
stage5.columnconfigure(0, weight=1)

if "All Rights" in my_rights or s5_name in my_rights:
    rights = "Edit"
    img_path = fr"{os.getcwd()}\Images\Edit.png"
else:
    rights = "Read Only"
    img_path = fr"{os.getcwd()}\Images\ReadOnly.png"
s5image = Image.open(img_path)
s5image = s5image.resize((20, 20))
s5photo = ImageTk.PhotoImage(s5image)
s5_title = ttk.Label(stage5, text=f'Stage5: {s5_name}  ', image=s5photo, compound='right', background=stages_bg, font=("Arial", 16))
s5_title.grid(row=0, column=0, sticky="ew")

s5_rights = ttk.Label(stage5, text=rights, background=stages_bg, font=("Arial", 16), foreground='#2A2A2A')
s5_rights.grid(row=0, column=2, sticky="ew")

s5_percentage = ttk.Label(stage5, text='0%', background=stages_bg, font=("Arial", 16))
s5_percentage.grid(row=0, column=3, sticky="e")

s5_last_update = ttk.Label(stage5, text='Last updated: -- | By: --', background=stages_bg, font=("Arial", 10), bootstyle="light")
s5_last_update.grid(row=1, column=0, columnspan=4, sticky="ew")

s5_count = ttk.Label(stage5, text='[0/0]', background=stages_bg, font=("Arial", 10))
s5_count.grid(row=1, column=3, sticky="e")

s5_progress = ttk.Progressbar(stage5)
s5_progress.grid(row=2, column=0, columnspan=5, sticky="ew")

def stage5_open(event):
    xnp_id = np_id.cget('text')
    if xnp_id != "":
        try:
            xnp_name = np_name.cget('text')
            xrights = s5_rights.cget('text').strip()
            Thread(target=run_loading(0)).start()
            Stage.open_stage(xnp_id, xnp_name, my_user_name, my_job_role, xrights, s5_name, search_function, '0')
        except Exception as e:
            messagebox.showerror("Error", e)
for widget in stage5.winfo_children():
    widget.bind("<Button-1>", stage5_open)  # <- Click Event

# -----------> STAGE6
stage6 = ttk.Frame(stage_frm, cursor="hand2")
stage6.grid(row=5, column=0, sticky="ew", padx=10, pady=10)
stage6.columnconfigure(0, weight=1)

if "All Rights" in my_rights or s6_name in my_rights:
    rights = "Edit"
    img_path = fr"{os.getcwd()}\Images\Edit.png"
else:
    rights = "Read Only"
    img_path = fr"{os.getcwd()}\Images\ReadOnly.png"
s6image = Image.open(img_path)
s6image = s6image.resize((20, 20))
s6photo = ImageTk.PhotoImage(s6image)
s6_title = ttk.Label(stage6, text=f'Stage6: {s6_name}  ', image=s6photo, compound='right', background=stages_bg, font=("Arial", 16))
s6_title.grid(row=0, column=0, sticky="ew")

s6_rights = ttk.Label(stage6, text=rights, background=stages_bg, font=("Arial", 16), foreground='#2A2A2A')
s6_rights.grid(row=0, column=2, sticky="ew")

s6_percentage = ttk.Label(stage6, text='0%', background=stages_bg, font=("Arial", 16))
s6_percentage.grid(row=0, column=3, sticky="e")

s6_last_update = ttk.Label(stage6, text='Last updated: -- | By: --', background=stages_bg, font=("Arial", 10), bootstyle="light")
s6_last_update.grid(row=1, column=0, columnspan=4, sticky="ew")

s6_count = ttk.Label(stage6, text='[0/0]', background=stages_bg, font=("Arial", 10))
s6_count.grid(row=1, column=3, sticky="e")

s6_progress = ttk.Progressbar(stage6)
s6_progress.grid(row=2, column=0, columnspan=5, sticky="ew")

def stage6_open(event):
    xnp_id = np_id.cget('text')
    if xnp_id != "":
        try:
            xnp_name = np_name.cget('text')
            xrights = s6_rights.cget('text').strip()
            Thread(target=run_loading(0)).start()
            Stage.open_stage(xnp_id, xnp_name, my_user_name, my_job_role, xrights, s6_name, search_function, '0')
        except Exception as e:
            messagebox.showerror("Error", e)
for widget in stage6.winfo_children():
    widget.bind("<Button-1>", stage6_open)  # <- Click Event

# Function to update scroll region and frame width
def update_scroll_region(event=None):
    canvas1.configure(scrollregion=canvas1.bbox("all"))
    canvas1.itemconfig(frame_window, width=canvas1.winfo_width())  # Ensure full-width expansion
canvas1.bind("<Configure>", update_scroll_region)


# ------------------------------------------- COMMENTS FRAME -------------------------------------------
comments_frm = ttk.Frame(main_frame)
comments_frm.grid(row=4, column=10, sticky="news", padx=0, pady=5, columnspan=6)
comments_frm.columnconfigure(0, weight=1)
comments_frm.rowconfigure(0, weight=1)

# --> Canvas to allow scrolling
def _on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
canvas = tk.Canvas(comments_frm, bg='#2A2A2A', highlightthickness=0)
scrollbar = ttk.Scrollbar(comments_frm, orient="vertical", command=canvas.yview)
scrollable_frame = ttk.Frame(canvas)
scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
window_id = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)
canvas.grid(row=0, column=0, sticky="news")
scrollbar.grid(row=0, column=1, sticky="ns")
comments_frm.columnconfigure(0, weight=1)
comments_frm.rowconfigure(0, weight=1)

def update_frame_size(event=None):
    root.after(500, adjust_frame_size)  # Delay update to prevent flickering
def adjust_frame_size():
    window_height = root.winfo_height() - 330  # Adjust as needed
    comments_frm.config(height=window_height)  # Set frame height
    canvas.config(height=window_height)  # Adjust canvas height
    canvas.itemconfig(window_id, width=canvas.winfo_width())
root.bind("<Configure>", update_frame_size)  # Bind window resize

# ------------------------------------------- ADD NEW COMMENTS TEXTBOX -------------------------------------------
separator1 = ttk.Separator(main_frame, orient="horizontal")
separator1.grid(row=5, column=0, sticky="ew", pady=5, columnspan=16)

def open_dashboard():
    global dashboard_window
    if dashboard_window is not None and dashboard_window.winfo_exists():
        dashboard_window.deiconify()
        dashboard_window.lift()
        dashboard_window.focus_force()
        return
    dashboard_window = Dashboard.open_dashboard(np_search_box, search_function, stages_ls, on_dashboard_close)
    Thread(target=run_loading(0)).start()
def on_dashboard_close():
    global dashboard_window
    dashboard_window = None
img_path = resource_path("Images/DashboardLogo.png")
image5 = Image.open(img_path)
image5 = image5.resize((30, 32))
photo5 = ImageTk.PhotoImage(image5)
# adv_logo = tk.Label(main_frame, image=photo5)
# adv_logo.grid(row=9, column=13, columnspan=3)
style = tb.Style()
style.configure("Action.TButton", font=("Helvetica", 12, "bold"))
open_dashboard_btn = ttk.Button(main_frame, text='\nPending NPs Dashboard  \n', image=photo5, compound='right', style="Action.TButton", command=open_dashboard)
open_dashboard_btn.grid(row=6, column=0, sticky="ew", padx=10, pady=10, columnspan=2, rowspan=2)

separator_dwnld = ttk.Separator(main_frame, orient="vertical")
separator_dwnld.grid(row=6, column=2, sticky="ns", padx=10, pady=5, rowspan=2)

new_comm_lbl = ttk.Label(main_frame, text='Add Comment:', font=("Arial", 10))
new_comm_lbl.grid(row=6, column=3, sticky="ew", padx=10, pady=0, columnspan=2)

note = ttk.Label(main_frame, text='You have 5 minutes to modify or delete the comment after submission.', font=("Arial", 10), foreground=rights_r_fg)
note.grid(row=6, column=5, sticky="ew", padx=10, pady=0, columnspan=10)

new_comment = tk.Text(main_frame, height=3, width=50, wrap="word", font=("Arial", 10), bg="#F0F0F0", fg="black", borderwidth=1, relief="solid")
new_comment.grid(row=7, column=3, sticky="ew", padx=10, pady=0, columnspan=12)
new_comment.columnconfigure(0, weight=1)

def add_comemnt():
    if np_id.cget("text") != "":
        comment_text = new_comment.get("1.0", "end-1c").strip()
        if comment_text == "":
            messagebox.showwarning("Empty Value", "Please enter the comment to continue.")
        else:
            StagesSQLFunction.comment_insert(np_id.cget("text"), my_user_name, comment_text)
            comments_update(np_id.cget("text"))
            new_comment.delete("1.0", "end")
img_path = fr"{os.getcwd()}\Images\SendComm.png"
commimage = Image.open(img_path)
commimage = commimage.resize((30, 30))
Commphoto = ImageTk.PhotoImage(commimage)
add_new_comm = ttk.Button(main_frame, text='\nSend \n', image=Commphoto, compound='right', style="Action.TButton",  command=add_comemnt)
add_new_comm.grid(row=7, column=15, sticky="ew", padx=10, pady=10, columnspan=2)
if my_job_role == "Read Only": add_new_comm.config(state='disabled')

# ------------------------------------------- FOOTER -------------------------------------------
separator2 = ttk.Separator(main_frame, orient="horizontal")
separator2.grid(row=8, column=0, sticky="ew", pady=5, columnspan=16)

footer = ttk.Label(main_frame, text='version 3.0.09.25.25 - Created by: PHA Automation Team', font=("Arial", 9), bootstyle="light")
footer.grid(row=9, column=0, sticky="ew", padx=10, pady=10, columnspan=8)

img_path = resource_path("Images/AdvantmedLogo.png")
image6 = Image.open(img_path)
image6 = image6.resize((200, 32))
photo6 = ImageTk.PhotoImage(image6)
adv_logo = tk.Label(main_frame, image=photo6)
adv_logo.grid(row=9, column=13, columnspan=3)

start_time = time.time()
update_timer()
root.mainloop()
