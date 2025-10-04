
import os
import pyodbc
import tkinter as tk
import pandas as pd
from datetime import datetime
from tkinter import messagebox

def export_to_excel_master(stages_ls):
    try:
        sql_cols = []
        for stages in stages_ls:
            df = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name=stages)
            df['SQL'] = 'a.' + df['sql_col_ls'] + ' AS [' + df['parameter_ls'] + ']'
            sql_col = df['SQL'].tolist()
            sql_cols.extend(sql_col)
        master_cols = ' ,'.join(sql_cols)
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""SELECT
                        (CASE WHEN b.New_Emp_Id IS NULL THEN b.Emp_id ELSE b.New_Emp_Id END) 
                        NP_Id, {master_cols}, b.[Created_By], b.[Created_DateTime]
                    FROM 
                        vNp_Onboarding_Master_Test a
                    LEFT JOIN
                        PHAAnalytics.dbo.Np_onboarding_NP_Detials b
                    ON 
                        a.[Emp_Id] = b.[Emp_Id]
                 """
        df = pd.read_sql(query, conn)
        del_cols = ['Cred Start Date (r)', 'Cred Completed Date (r)', 'Credentialing Status (r)']
        df = df.drop(columns=del_cols)
        cursor.close()
        conn.close()
        return df
    except Exception as e:
        messagebox.showerror("Download Error", f"Data not found!\n{e}")

# # STAGES WISE EXCEL SHEET NAME
# s1_name = "Pre Onboarding"
# s2_name = "Onboarding and Credentialing"
# s3_name = "Training"
# s4_name = "Procurement"
# s5_name = "Support"
# s6_name = "HRBP"
# stages_ls = [s1_name, s2_name, s3_name, s4_name, s5_name, s6_name]
# df = export_to_excel_master(stages_ls)
# print('')

# ------------------- DATA DOWNLOAD FROM SQL ------------------->

def data_download(sql_col_ls, rec_np_id):
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
                    SELECT Emp_id 
                    FROM Np_onboarding_NP_Detials 
                    WHERE NEW_Emp_ID = '{rec_np_id}' OR Emp_ID = '{rec_np_id}'
                """
        cursor.execute(query)
        rec_np_id = cursor.fetchone()[0]  # -> GET BASE ID [Emp_id]
        cursor.execute(f"""
                        SELECT
                            {sql_col_ls}
                        FROM
                            vNp_Onboarding_Master_Test
                        WHERE
                            Emp_id = '{rec_np_id}'
                        """)
        rows = cursor.fetchall()
        # sql_data = [list(row) for row in rows]
        sql_data = []
        for row in rows:
            formatted_row = []
            for item in row:
                if isinstance(item, (datetime,)):  # If item is a datetime object
                    formatted_row.append(item.strftime("%m/%d/%Y"))
                elif isinstance(item, str):
                    try:
                        # If it's a date string like '2020-10-10', try parsing
                        dt = datetime.strptime(item, "%Y-%m-%d")
                        formatted_row.append(dt.strftime("%m/%d/%Y"))
                    except ValueError:
                        formatted_row.append(item)  # Not a date, keep as-is
                else:
                    formatted_row.append(item)  # Other data types
            sql_data.append(formatted_row)
        conn.close()
        return sql_data[0]
    except Exception as e:
        messagebox.showerror("Download Error", f"Data not found!\n{e}")

def last_update(search_val, stage):
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
                    SELECT Emp_id 
                    FROM Np_onboarding_NP_Detials 
                    WHERE NEW_Emp_ID = '{search_val}' OR Emp_ID = '{search_val}'
                """
        cursor.execute(query)
        search_val = cursor.fetchone()[0]  # -> GET BASE ID [Emp_id]
        cursor.execute(f"""
                            SELECT TOP 1 
                                DateTime, Username
                            FROM
                                Np_Onboarding_History
                            WHERE
                                CAST(Emp_Id AS VARCHAR(20)) = '{search_val}'
                            AND
                                StageName = '{stage}'
                            ORDER BY DateTime DESC;
                        """)
        rows = cursor.fetchall()
        sql_data = []
        if not rows:
            sql_data = "--"
        else:
            for row in rows:
                formatted_row = []
                for value in row:
                    if isinstance(value, datetime):
                        formatted_value = value.strftime("%m-%d-%Y %I:%M %p")
                    else:
                        formatted_value = value
                    formatted_row.append(formatted_value)
                sql_data.append(formatted_row)
        conn.close()
        return sql_data[0]
    except Exception as e:
        messagebox.showerror("Last Update Error", f"Data not found!\n{e}")

def get_history(sql_col_lsx, rec_np_id, stage_name):
    sql_col_ls = "'" + "','".join(sql_col_lsx) + "'"
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
                    SELECT Emp_id 
                    FROM Np_onboarding_NP_Detials 
                    WHERE NEW_Emp_ID = '{rec_np_id}' OR Emp_ID = '{rec_np_id}'
                """
        cursor.execute(query)
        rec_np_id = cursor.fetchone()[0]  # -> GET BASE ID [Emp_id]
        query = f"""
                WITH RankedData AS (
                    SELECT
                        Emp_Id,
                        Username,
                        StageName,
                        ParameterName,
                        Information,
                        DateTime,
                        ROW_NUMBER() OVER (PARTITION BY Emp_Id, StageName, ParameterName ORDER BY DateTime DESC) AS RowNum
                    FROM
                        PHAAnalytics.dbo.Np_Onboarding_History
                    WHERE 
                        StageName = '{stage_name}' 
                        AND
                        ParameterName IN ({sql_col_ls}) and Emp_Id = '{rec_np_id}'
                )
                SELECT
                    ParameterName,    
                    Username,
                    DateTime
                FROM
                    RankedData
                WHERE 
                    RowNum = 1;
                """
        df = pd.read_sql(query, conn)
        cursor.close()
        conn.close()
        return df
    except Exception as e:
        messagebox.showerror("History Error", f"Data not found!\n{e}")

# ------------------- DATA UPLOAD TO SQL [MAIN TABLE] ------------------->
def data_upload_to_sql(table_name, parameter_name, update_value, emp_id):
    try:
        ans = False
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
                UPDATE
                    {table_name}
                SET
                    {parameter_name} = ?
                WHERE
                    Emp_Id IN (SELECT Emp_id 
                    FROM Np_onboarding_NP_Detials 
                    WHERE NEW_Emp_ID = '{emp_id}' OR Emp_ID = '{emp_id}')
                """
        cursor.execute(query, (update_value))
        conn.commit()
        cursor.close()
        conn.close()
        ans = True
        return ans
    except Exception as e:
        messagebox.showerror("Data Upload Error", f"Data not uploaded!\n{e}")

def data_upload_to_history(emp_id, username, stage_name, parameter_name, information):
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
            SELECT Emp_id 
            FROM Np_onboarding_NP_Detials 
            WHERE NEW_Emp_ID = '{emp_id}' OR Emp_ID = '{emp_id}'
        """
        cursor.execute(query)
        emp_id = cursor.fetchone()[0]  # -> GET BASE ID [Emp_id]
        query = f"""
                    INSERT INTO Np_Onboarding_History
                    (Emp_Id, Username, StageName, ParameterName, Information) 
                    VALUES (?, ?, ?, ?, ?)
                """
        cursor.execute(query, (emp_id, username, stage_name, parameter_name, information))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        messagebox.showerror("History Update Error", f"History not uploaded!\n{e}")

# ------------------- COMMENTS SQL FUNCTION ------------------->
def get_comment(emp_id):
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
                            SELECT Emp_id 
                            FROM Np_onboarding_NP_Detials 
                            WHERE NEW_Emp_ID = '{emp_id}' OR Emp_ID = '{emp_id}'
                        """
        cursor.execute(query)
        emp_id = cursor.fetchone()[0]  # -> GET BASE ID [Emp_id]
        query = f"""
                SELECT
                    Username, Comment, DateTime
                FROM
                    Np_Onboarding_Comment
                WHERE
                    CAST(Emp_Id AS VARCHAR(20)) = '{emp_id}'
                ORDER BY DateTime DESC;
                """
        df = pd.read_sql(query, conn)
        cursor.close()
        conn.close()
        return df
    except Exception as e:
        messagebox.showerror("Comment Download Error", f"Data not found!\n{e}")

def comment_insert(emp_id, username, comment):
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
                    SELECT Emp_id 
                    FROM Np_onboarding_NP_Detials 
                    WHERE NEW_Emp_ID = '{emp_id}' OR Emp_ID = '{emp_id}'
                """
        cursor.execute(query)
        emp_id = cursor.fetchone()[0]  # -> GET BASE ID [Emp_id]
        query = f"""
                    INSERT INTO Np_Onboarding_Comment
                    (Emp_Id, Username, Comment)
                    VALUES (?, ?, ?)
                """
        cursor.execute(query, (emp_id, username, comment))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        messagebox.showerror("Comment Upload Error", f"Comment not uploaded!\n{e}")

def edit_comment(comment, datetime):
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
                    UPDATE 
                        Np_Onboarding_Comment
                    SET
                        Comment = ?
                    WHERE
                        CONVERT(DATETIME, CONVERT(VARCHAR(19), DateTime, 120))
                        =
                        CONVERT(DATETIME, ?, 101)
                """
        cursor.execute(query, (comment, datetime))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        messagebox.showerror("Comment Edit Error", f"Comment not edited!\n{e}")

def delete_comment(username, datetime):
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
                    DELETE FROM 
                        Np_Onboarding_Comment
                    WHERE
                        Username = ?
                        AND
                        CONVERT(DATETIME, CONVERT(VARCHAR(19), DateTime, 120))
                        =
                        CONVERT(DATETIME, ?, 101)
                """
        cursor.execute(query, (username, datetime))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        messagebox.showerror("Comment Delete Error", f"Comment not deleted!\n{e}")

# ------------------- DOWNLOAD NP DETAILS FUNCTION ------------------->
def download_np_details(np_id, np_name, stages_ls):
    try:
        sql_cols = []
        for stages in stages_ls:
            df = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name=stages)
            df['SQL'] = df['sql_col_ls'] + ' AS [' + df['parameter_ls'] + ']'
            sql_col = df['SQL'].tolist()
            sql_cols.extend(sql_col)
        master_cols = ' ,'.join(sql_cols)
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        crr_npid = np_id
        query = f"""
                    SELECT Emp_id 
                    FROM Np_onboarding_NP_Detials 
                    WHERE NEW_Emp_ID = '{np_id}' OR Emp_ID = '{np_id}'
                """
        cursor.execute(query)
        np_id = cursor.fetchone()[0]  # -> GET BASE ID [Emp_id]
        query = f"""
                SELECT
                    Emp_ID AS [NP ID], {master_cols}
                FROM 
                    vNp_Onboarding_Master_Test
                WHERE
                    Emp_Id = '{np_id}'
                """
        df = pd.read_sql(query, conn)
        df.iloc[0, 0] = crr_npid
        cursor.close()
        conn.close()
        df_transposed = df.T
        df_transposed = df_transposed.reset_index()
        df_transposed.columns = ['Header Name'] + ["Data" for i in range(df_transposed.shape[1] - 1)]
        current_dt = datetime.now().strftime("%d%m%y%H%M%S")
        downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
        file_name = f'NP_Onboarding_{np_name}_NPID{crr_npid}_{current_dt}.xlsx'
        file_path = os.path.join(downloads_folder, file_name)
        df_transposed.to_excel(file_path, index=False)
        messagebox.showinfo("NP Data successfully downloaded", f"NP {np_name} data successfully downloaded in the download folder.\n\nFile name: {file_name}")
        os.startfile(file_path)
    except Exception as e:
        messagebox.showerror("Download Error", f"Data not found!\n{e}")

# ------------------- DOWNLOAD DASHBOARD DATA ------------------->
def get_dashboard(column_ls, where_conditions, where_conditions2):
    try:
        conn_str = (
            "Driver={SQL Server};"
            "Server=P2.PHA.advantmed.com;"
            "Database=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )

        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()

        # Table name
        schema_name = 'dbo'
        db_name = 'PHAAnalytics'
        table_name = 'vNp_Onboarding_Master_Test'

        if where_conditions == "*":
            # Step 1: Dynamically fetch column names
            cursor.execute(f"""
                SELECT COLUMN_NAME
                FROM {db_name}.INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
            """, (schema_name, table_name))
            columns = [row[0] for row in cursor.fetchall()]
            # Step 2: Build WHERE clause
            where_conditions = ' OR '.join(f"[{col}] IS NULL" for col in columns)

        main_table_full = f"{db_name}.{schema_name}.{table_name}"
        np_details_table = f"{db_name}.{schema_name}.Np_onboarding_NP_Detials"

        sql_query = f"""
                        SELECT 
                            A.{column_ls}, 
                            (CASE WHEN B.New_Emp_Id IS NULL THEN B.Emp_id ELSE B.New_Emp_Id END) AS [MASTER_Emp_Id], 
                            B.[NP_Name], 
                            CONVERT(VARCHAR(10), B.Created_DateTime, 110) AS Created_DateTime, 
                            DATEDIFF(day, CAST(B.Created_DateTime AS DATE), 
                            GETDATE()) AS DAYS
                        FROM
                            {main_table_full} AS A
                        LEFT JOIN
                            {np_details_table} AS B
                        ON
                            A.[Emp_Id] = B.[Emp_Id]
                        WHERE
                            (NP_Status_in_SF = 'Active' OR NP_Status_in_SF IS NULL) AND 
                            Overall_Status != 'Withdrawn / Revoked' AND                            
                            (A.{where_conditions}) {where_conditions2};
                    """

        # Step 3: Execute the SQL
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]

        df = pd.DataFrame.from_records(rows, columns=columns)
        # print(df)

        # Total number of columns in the DataFrame (before adding new columns)
        num_columns = df.shape[1]-5  # Excluding - Emp_Id, NP_Name, Hire_Date
        # Count total columns
        df['Total_Columns'] = num_columns

        # Count blanks or nulls in each row
        df['Blank_Count'] = df.apply(lambda row: num_columns - sum(pd.isnull(row) | (row == '') | (row == 'Pending') | (row == 'Onboarding in Progress')), axis=1)
        # df.to_excel('test123.xlsx')
        df.columns = df.columns.str.lower()
        df = df[['master_emp_id', 'np_name', 'total_columns', 'blank_count', 'created_datetime', 'days']]
        df = df.sort_values(
            by=['created_datetime', 'blank_count'],
            ascending=[True, False]  # True = oldest first, False = highest first
        )
        return df

    except Exception as e:
        messagebox.showerror("Dashboard Download Error", f"Data not found!\n{e}")

# column_ls = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name='All Columns')
# column_ls = column_ls.iloc[2:]
# sql_col_ls = column_ls["sql_col_ls"].tolist()
# stages_col = 'Emp_Id, ' + ",".join(sql_col_ls)
# where_conditions = 'Emp_Id IS NULL OR ' + " IS NULL OR ".join(sql_col_ls) + " IS NULL"
# df = get_dashboard(stages_col, where_conditions, "")
# print('')

def get_np_dashboard(column_ls, where_conditions, npid):
    try:
        conn_str = (
            "Driver={SQL Server};"
            "Server=P2.PHA.advantmed.com;"
            "Database=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )

        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()

        query = f"""
                    SELECT Emp_id 
                    FROM Np_onboarding_NP_Detials 
                    WHERE NEW_Emp_ID = '{npid}' OR Emp_ID = '{npid}'
                """
        cursor.execute(query)
        npid = cursor.fetchone()[0]  # -> GET BASE ID [Emp_id]

        # Table name
        schema_name = 'dbo'
        db_name = 'PHAAnalytics'
        table_name = 'vNp_Onboarding_Master_Test'

        if where_conditions == "*":
            # Step 1: Dynamically fetch column names
            cursor.execute(f"""
                SELECT COLUMN_NAME
                FROM {db_name}.INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
            """, (schema_name, table_name))
            columns = [row[0] for row in cursor.fetchall()]
            # Step 2: Build WHERE clause
            where_conditions = ' OR '.join(f"[{col}] IS NULL" for col in columns)

        main_table_full = f"{db_name}.{schema_name}.{table_name}"
        np_details_table = f"{db_name}.{schema_name}.Np_onboarding_NP_Detials"

        sql_query = f"""
                        SELECT 
                            A.{column_ls}, B.[NP_Name]                            
                        FROM
                            {main_table_full} AS A
                        LEFT JOIN
                            {np_details_table} AS B
                        ON
                            A.[Emp_Id] = B.[Emp_Id]
                        WHERE                            
                            A.[Emp_Id] = '{npid}';
                     """

        # Step 3: Execute the SQL
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]

        df = pd.DataFrame.from_records(rows, columns=columns)
        # Total number of columns in the DataFrame (before adding new columns)
        num_columns = df.shape[1]-2  # 2 = Excluding - Emp_Id & NP_Name & Hire_Date
        # Count total columns
        df['Total_Columns'] = num_columns

        # Count blanks or nulls in each row
        df['Blank_Count'] = df.apply(lambda row: num_columns - sum(pd.isnull(row) | (row == '') | (row == 'Pending') | (row == 'Onboarding in Progress')), axis=1)
        df.columns = df.columns.str.lower()
        df = df[['total_columns', 'blank_count', 'emp_id']].values.tolist()[0]

        return df

    except Exception as e:
        messagebox.showerror("Dashboard Download Error2", f"Data not found!\n{e}")

# s1_name = "Pre Onboarding"
# s2_name = "Onboarding and Credentialing"
# s3_name = "Training"
# s4_name = "Procurement"
# s5_name = "Support"
# s6_name = "HRBP"
# stages_ls = [s1_name, s2_name, s3_name, s4_name, s5_name, s6_name]
# stages_ls.append('All Columns')
# for n, s in enumerate(stages_ls):
#     column_ls = pd.read_excel('Stage_Wise_Parameters.xlsx', sheet_name=s)
#     if s == 'All Columns':
#         column_ls = column_ls.iloc[2:]
#     sql_col_ls = column_ls["sql_col_ls"].tolist()
#     stages_col = 'Emp_Id, ' + ",".join(sql_col_ls)
#     where_conditions = 'Emp_Id IS NULL OR ' + " IS NULL OR ".join(sql_col_ls) + " IS NULL"
#     df = get_np_dashboard(stages_col, where_conditions, '5555')
#     print(df)

def get_poc_names():
    try:
        conn = pyodbc.connect(
            "DRIVER={SQL Server};"
            "SERVER=P2.PHA.advantmed.com;"
            "DATABASE=PHAAnalytics;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        query = f"""
                    SELECT DISTINCT Onboarding_POC
                    FROM vNp_Onboarding_Master_Test
                    WHERE Onboarding_POC IS NOT NULL
                    ORDER BY Onboarding_POC ASC;
                """
        df = pd.read_sql(query, conn)
        cursor.close()
        conn.close()
        poc_list = df['Onboarding_POC'].tolist()
        return poc_list
    except Exception as e:
        messagebox.showerror("POC name error!", f"POC Data not found!\n{e}")
