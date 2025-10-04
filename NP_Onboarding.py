
def main():

    import os
    import sys
    import pyodbc
    import SignUp
    import tkinter as tk
    from tzlocal import get_localzone
    from datetime import date
    from PIL import Image, ImageTk
    from tkinter import ttk, filedialog
    from tkinter import messagebox
    import ttkbootstrap as tb
    import subprocess
    import smtplib
    from email.message import EmailMessage
    from email.utils import make_msgid
    import ChangePass
    pythonw = os.path.join(sys.exec_prefix, 'pythonw.exe')

    # ---------- SQL SERVER FUNCTION ---------->
    def get_sql_data(search_user_id):
        try:
            conn = pyodbc.connect(
                "DRIVER={SQL Server};"
                "SERVER=P2.PHA.advantmed.com;"
                "DATABASE=PHAAnalytics;"
                "Trusted_Connection=yes;"
            )
            cursor = conn.cursor()
            query = f"""
                        SELECT
                            a.User_Id, a.Password, a.Job_Role, a.Approved_By, b.User_Rights
                        FROM
                            Np_Onboarding_User_Data a
                        INNER JOIN
                            Np_onboarding_User_Rights b
                        ON
                            a.Job_Role = b.Job_Role
                        WHERE
                            a.User_ID = '{search_user_id}'
                    """
            cursor.execute(query)
            rows = cursor.fetchall()
            sql_data = [list(row) for row in rows]
            conn.close()
            return sql_data
        except Exception as e:
            sql_status.config(text="❌ SQL Server Connection Failed!", foreground="#FF3333")
            password.config(state='readonly')
            login_btn.config(state='disabled')
            reset_pass_btn.config(state='disabled')
            sign_up_btn.config(state='disabled')
            forgot_btn.config(state='disabled')
            messagebox.showerror('SQL ERROR!', str(e))

    def check_sql_conn():
        try:
            conn = pyodbc.connect(
                "DRIVER={SQL Server};"
                "SERVER=P2.PHA.advantmed.com;"
                "DATABASE=PHAAnalytics;"
                "Trusted_Connection=yes;"
            )
            cursor = conn.cursor()
            cursor.execute("SELECT User_Id FROM Np_Onboarding_User_Data")
            rows = cursor.fetchall()
            if not rows:
                sql_status.config(text="❌ SQL Server Connection Failed!", foreground="#FF3333")
                password.config(state='readonly')
                login_btn.config(state='disabled')
                reset_pass_btn.config(state='disabled')
                sign_up_btn.config(state='disabled')
                forgot_btn.config(state='disabled')
        except Exception as e:
            sql_status.config(text="❌ SQL Server Connection Failed!", foreground="#FF3333")
            password.config(state='readonly')
            login_btn.config(state='disabled')
            reset_pass_btn.config(state='disabled')
            sign_up_btn.config(state='disabled')
            forgot_btn.config(state='disabled')
            messagebox.showerror('SQL ERROR!', str(e))

    def check_pst():
        system_tz = get_localzone()
        if str(system_tz) != 'America/Los_Angeles':
            sql_status.config(text="Please select the PST time zone", foreground="#FF3333")
            password.config(state='readonly')
            login_btn.config(state='disabled')
            reset_pass_btn.config(state='disabled')
            sign_up_btn.config(state='disabled')
            forgot_btn.config(state='disabled')
            messagebox.showwarning('Please select the PST time zone',
                                   "This application is based on the PST time zone, and your system is not currently set to PST. Please update your system to the PST time zone.")

    def check_version(v):
        try:
            conn = pyodbc.connect(
                "DRIVER={SQL Server};"
                "SERVER=P2.PHA.advantmed.com;"
                "DATABASE=PHAAnalytics;"
                "Trusted_Connection=yes;"
            )
            cursor = conn.cursor()
            cursor.execute("SELECT User_Rights FROM Np_onboarding_User_Rights WHERE Job_Role = 'Version'")
            version = cursor.fetchall()[0][0]
            if version != str(v):
                sql_status.config(text=f"Your current version is {v}.0. Please update to version {v+1}.0.", foreground="#FF3333")
                password.config(state='readonly')
                login_btn.config(state='disabled')
                reset_pass_btn.config(state='disabled')
                sign_up_btn.config(state='disabled')
                forgot_btn.config(state='disabled')
        except Exception as e:
            sql_status.config(text="❌ SQL Server Connection Failed!", foreground="#FF3333")
            login_btn.config(state='disabled')
            reset_pass_btn.config(state='disabled')
            sign_up_btn.config(state='disabled')
            forgot_btn.config(state='disabled')
            messagebox.showerror('SQL ERROR!', str(e))

    # ---------- LOGIN FUNCTION ---------->
    def login(event=None):
        failed_msg = "Invalid ID or Password\n\nDouble-check your username and password for typos, ensure Caps Lock isn't on!"
        user_data = get_sql_data(username.get())
        if len(user_data) > 0:
            sqlpass = user_data[0][1]
            approve = user_data[0][3]
            user_rights = user_data[0][4]

            if approve == "Approval Pending":
                messagebox.showwarning("Approval Pending", "Please contact your manager for approval, as your login request is still pending.")
            elif sqlpass == password.get().encode().hex():
                root.destroy()
                my_username = var.get()
                job_role = user_data[0][2]
                try:
                    # PY TO EXE:
                    try:
                        exe_path = os.path.join(os.path.dirname(sys.executable), "Home.exe")
                        subprocess.Popen([exe_path, my_username, job_role, user_rights])
                    except:
                        subprocess.Popen([pythonw, "Home.py", my_username, job_role, user_rights])
                except Exception as e:
                    messagebox.showerror("Error", e)
            else:
                messagebox.showerror("Invalid ID or Password", failed_msg)
        else:
            messagebox.showerror("Invalid ID or Password", failed_msg)

    # ---------- OPEN USER LIST - BUTTON ---------->
    def open_user_list(event=None):
        try:
            # PY TO EXE:
            try:
                exe_path = os.path.join(os.path.dirname(sys.executable), "UserList.exe")
                subprocess.Popen([exe_path])
            except:
                subprocess.Popen([pythonw, "UserList.py"])
        except Exception as e:
            messagebox.showerror("Error", e)

    # ---------- RESET PASSWORD - BUTTON ---------->
    def reset_password(event=None):
        try:
            ChangePass.open_change_pass()
        except Exception as e:
            messagebox.showerror("Error", e)

    # ---------- SIGN UP - BUTTON ---------->
    def sign_up(event=None):
        try:
            SignUp.open_signup()
        except Exception as e:
            messagebox.showerror("Error", e)

    def send_email(email_id, sys_password, fp_root, user_id_val):
        try:
            user_data = get_sql_data(user_id_val)
            if len(user_data) > 0:
                np_pass = bytes.fromhex(user_data[0][1]).decode()
                msg = EmailMessage()
                msg['Subject'] = "NP ONBOARDING PASSWORD!!!"
                msg['From'] = email_id
                msg['To'] = email_id
                mail_body = f"""Hi {user_id_val},<BR><BR>Your NP Onboarding password is 🔐 <strong>{np_pass}</strong>,
                                <BR><BR>Please do not share it with anyone.
                                <BR><BR><BR>Regards,<BR>NP Onboarding Application"""
                msg.add_alternative(mail_body, subtype='html')
                with smtplib.SMTP("mail.advantmed.com", 25) as smtp:
                    smtp.ehlo()
                    smtp.starttls()
                    smtp.login(email_id, sys_password)
                    smtp.send_message(msg)
                    messagebox.showinfo('Forgot Password', "Your password has been successfully sent to your email ID.\nPlease check your inbox.", parent=fp_root)
                    fp_root.destroy()
            else:
                messagebox.showwarning('User Not Available', f'{os.getlogin()} not found in the system. Please sign up first.')
        except Exception as e:
            failed_msg = "Invalid ID or Password\n\nDouble-check your username and password for typos, ensure Caps Lock isn't on!"
            messagebox.showerror("ERROR!", f'{failed_msg}\n\n{e}', parent=fp_root)

    # ---------- FORGOT PASSWORD - BUTTON ---------->
    def forgot_password_page():
        fp_root = tk.Toplevel()
        fp_root.title("NP Onboarding - Forgot password")
        fp_root.geometry(f"600x250")
        fp_root.minsize(600, 250)
        fp_root.columnconfigure(0, weight=1)
        fp_root.configure(bg="#000000")

        # ---------- LOGO ---------->
        try:
            if hasattr(sys, '_MEIPASS'):
                icon_path = os.path.join(sys._MEIPASS, 'logo.ico')  # for PyInstaller
            else:
                icon_path = 'logo.ico'
            fp_root.iconbitmap(icon_path)
        except Exception as e:
            print(e)

        # HEADER
        head = ttk.Label(fp_root, text=f'Forgot Password', background='#3E3B4F', anchor="center", font=("Arial", 16))
        head.grid(row=0, column=0, padx=12, pady=10, sticky="ew", columnspan=5)

        fp_root_frm = ttk.Frame(fp_root)
        fp_root_frm.grid(row=1, column=0, padx=12, pady=0, sticky="ew")
        fp_root_frm.columnconfigure(1, weight=1)

        # USER ID
        user_lbl = ttk.Label(fp_root_frm, text=f'User Name:', font=("Arial", 10), bootstyle="light")
        user_lbl.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        user_id = os.getlogin()
        var = tk.StringVar(value=user_id)
        entry_vars.append(var)
        user_id_tb = ttk.Entry(fp_root_frm, textvariable=var, state='readonly')
        user_id_tb.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # EMAIL ID
        email_id_lbl = ttk.Label(fp_root_frm, text=f'Email ID:', font=("Arial", 10), bootstyle="light")
        email_id_lbl.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

        my_email_id = os.getlogin() + "@advantmed.com"
        var = tk.StringVar(value=my_email_id)
        entry_vars.append(var)
        email_id = ttk.Entry(fp_root_frm, textvariable=var)
        email_id.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        # SYSTEM PASSWORD
        pass_lbl = ttk.Label(fp_root_frm, text=f"Enter Your System's Password:", font=("Arial", 10), bootstyle="light")
        pass_lbl.grid(row=2, column=0, padx=10, pady=10, sticky="ew")

        def submit(event=None):
            send_email(email_id.get(), sys_password.get(), fp_root, user_id_tb.get())
        sys_password_var = tk.StringVar()
        sys_password = ttk.Entry(fp_root_frm, textvariable=sys_password_var, show="●")
        sys_password.grid(row=2, column=1, padx=10, pady=5, sticky='ew')
        sys_password.bind("<Return>", submit)

        # SUBMIT BUTTON
        submit_btn = ttk.Button(fp_root_frm, text='Send Email', command=submit)
        submit_btn.grid(row=3, column=0, padx=10, pady=10, columnspan=2, sticky='ew')

    # ---------- SYSTEM USER NAME ---------->
    entry_vars = []
    user_name = os.getlogin()

    # ---------- MAIN ---------->
    root = tb.Window(themename="darkly")
    root.title("NP Onboarding - Login")
    root.geometry(f"380x270")
    root.minsize(380, 270)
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
    head = ttk.Label(root, text='Welcome to NP Onboarding', background='#7F87F2', anchor="center", font=("Arial", 14))
    head.grid(row=1, column=0, padx=12, pady=10, sticky="ew", columnspan=3)

    # ---------- MAIN FRAME ---------->
    main_frame = ttk.Frame(root, width=400, height=300)
    main_frame.grid(row=2, column=0, sticky="ew", padx=12, pady=0)
    main_frame.columnconfigure([1, 2], weight=1)

    # ---------- USER NAME ---------->
    username_lbl = ttk.Label(main_frame, text='User Name:', font=("Arial", 10), bootstyle="light")
    username_lbl.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

    var = tk.StringVar(value=user_name)
    entry_vars.append(var)
    username = ttk.Entry(main_frame, textvariable=var)
    username.grid(row=0, column=1, padx=5, pady=5, columnspan=2, sticky='ew')

    # ---------- PASSWORD ---------->
    username_lbl = ttk.Label(main_frame, text='Password:', font=("Arial", 10), bootstyle="light")
    username_lbl.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

    password_var = tk.StringVar()
    password = ttk.Entry(main_frame, textvariable=password_var, show="●")
    password.grid(row=1, column=1, padx=5, pady=5, columnspan=2, sticky='ew')
    password.bind("<Return>", login)
    password.focus_set()

    # ---------- LOGIN ---------->
    login_btn = ttk.Button(main_frame, text='Login', command=login)
    login_btn.grid(row=2, column=0, padx=5, pady=5, columnspan=3, sticky='ew')

    # ---------- FOOTER1 ---------->
    separator1 = ttk.Separator(main_frame, orient="horizontal")
    separator1.grid(row=3, column=0, sticky="ew", pady=5, columnspan=8)

    # ---------- SIGN UP ---------->
    sign_up_btn = ttk.Button(main_frame, text='Sign-Up', command=sign_up)
    sign_up_btn.grid(row=4, column=0, padx=5, pady=5, sticky='ew')

    # ---------- CHANGE PASSWORD ---------->
    reset_pass_btn = ttk.Button(main_frame, text='Change Password', command=reset_password)
    reset_pass_btn.grid(row=4, column=1, padx=5, pady=5, sticky='ew')

    # ---------- FORGOT PASSWORD ---------->
    def forgot_password():
        forgot_password_page()
        # messagebox.showinfo('Forgot Password', 'Please contact the PHA Automation Team to reset your password.\n\nEmail Id: PHA-Automations@advantmed.com')
    forgot_btn = ttk.Button(main_frame, text='Forgot Password', command=forgot_password)
    forgot_btn.grid(row=4, column=2, padx=5, pady=5, sticky='ew')

    # ---------- FOOTER2 ---------->
    separator1 = ttk.Separator(main_frame, orient="horizontal")
    separator1.grid(row=5, column=0, sticky="ew", pady=5, columnspan=8)

    # ---------- SQL STATUS ---------->
    sql_status = ttk.Label(main_frame, text="✅ SQL Server Connection Successful!", anchor="center", foreground="#00CC00")
    sql_status.grid(row=6, column=0, padx=5, pady=8, sticky='ew', columnspan=3)

    # check_pst()
    check_sql_conn()
    check_version(3)
    root.mainloop()

if __name__ == "__main__":
    import sys
    try:
        print('Python path:', sys.executable)
        main()
    except Exception as e:
        input(f'Error: {e}')


