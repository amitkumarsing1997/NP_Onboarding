import tkinter as tk
from tkinter import ttk
import ttkbootstrap as tb

def open_dup_npnames(np_name, np_id_ls, search_box, search_function):

    def click_search(npid):
        search_box.delete(0, tk.END)
        search_box.insert(0, npid)
        search_function()
        root.destroy()

    root = tk.Toplevel()
    root.title("Duplicate NP Names")
    root.geometry("450x320")
    root.columnconfigure(0, weight=1)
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

    # ---------- SCROLLABLE FRAME CONTAINER ---------->
    container = ttk.Frame(root)
    container.grid(row=2, column=0, sticky="nsew", padx=12, pady=0, columnspan=5)
    container.columnconfigure(0, weight=1)
    container.rowconfigure(0, weight=1)

    # ---------- ADD SCROLLBAR IN THE FRAME ---------->
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    canvas = tk.Canvas(container, bg="#000000", highlightthickness=0)
    canvas.grid(row=0, column=0, sticky="nsew")
    canvas.bind_all("<MouseWheel>", _on_mousewheel)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollbar.grid(row=0, column=1, sticky="ns")
    canvas.configure(yscrollcommand=scrollbar.set)

    # ---------- MAIN FRAME ---------->
    main_frame = ttk.Frame(canvas)
    frame_window = canvas.create_window((0, 0), window=main_frame, anchor="nw")
    main_frame.columnconfigure([1, 2], weight=1)

    # ---------- MAIN FRAME ---------->
    head = ttk.Label(root, text=f'{len(np_id_ls)} Duplicate NP names found!', background='#3E3B4F', anchor="center", font=("Arial", 14))
    head.grid(row=0, column=0, padx=10, pady=10, sticky="ew", columnspan=4)

    heads = ['No', 'NP ID', 'NP Name', 'Search']
    for c, i in enumerate(heads):
        head_lbl = ttk.Label(main_frame, text=i, font=("Arial", 12, 'bold'))
        head_lbl.grid(row=0, column=c, padx=10, pady=10, sticky="ew")

    sep_1 = ttk.Separator(main_frame, orient="horizontal")
    sep_1.grid(row=2, column=0, sticky="ew", padx=10, pady=10, columnspan=4)

    for r, np_id in enumerate(np_id_ls, start=3):

        no_lbl = ttk.Label(main_frame, text=r-2, font=("Arial", 10))
        no_lbl.grid(row=r, column=0, padx=10, pady=10, sticky="ew")

        id_lbl = ttk.Label(main_frame, text=np_id, font=("Arial", 10))
        id_lbl.grid(row=r, column=1, padx=10, pady=10, sticky="ew")

        name_lbl = ttk.Label(main_frame, text=np_name, font=("Arial", 10))
        name_lbl.grid(row=r, column=2, padx=10, pady=10, sticky="ew")

        search_btn = ttk.Button(main_frame, text=f'Search {np_id[0]}', command=lambda v=np_id: click_search(v))
        search_btn.grid(row=r, column=3, padx=10, pady=10, sticky="ew")

    def update_scroll_region(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(frame_window, width=canvas.winfo_width())  # Ensure full-width expansion
    canvas.bind("<Configure>", update_scroll_region)





