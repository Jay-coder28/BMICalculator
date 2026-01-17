import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates
from datetime import datetime
import numpy as np

# BMI Categories
def get_category(bmi):
    if bmi < 18.5: return "Underweight"
    elif bmi < 25: return "Normal"
    elif bmi < 30: return "Overweight"
    else: return "Obese"

# Database setup
conn = sqlite3.connect('bmi_data.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS records 
             (id INTEGER PRIMARY KEY AUTOINCREMENT, 
              date TEXT, name TEXT, bmi REAL)''')
conn.commit()

class BMICalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced BMI Calculator - Oasis Infobyte")
        self.root.geometry("700x600")
        
        # Title
        ttk.Label(root, text="BMI Calculator", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Input frame
        input_frame = ttk.LabelFrame(root, text="Enter Details", padding="20")
        input_frame.pack(pady=10, padx=20, fill="x")
        
        ttk.Label(input_frame, text="Name:").grid(row=0, column=0, sticky="w", pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.name_var, width=20).grid(row=0, column=1, padx=10)
        
        ttk.Label(input_frame, text="Weight (kg):").grid(row=1, column=0, sticky="w", pady=5)
        self.weight_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.weight_var, width=20).grid(row=1, column=1, padx=10)
        
        ttk.Label(input_frame, text="Height (m):").grid(row=2, column=0, sticky="w", pady=5)
        self.height_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.height_var, width=20).grid(row=2, column=1, padx=10)
        
        ttk.Button(input_frame, text="Calculate & Save", command=self.calculate, style="Accent.TButton").grid(row=3, column=0, columnspan=2, pady=20)
        
        # Result
        self.result_label = ttk.Label(root, text="", font=("Arial", 14, "bold"), foreground="blue")
        self.result_label.pack(pady=10)
        
        # Buttons
        btn_frame = ttk.Frame(root)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="View History", command=self.view_history).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Show Graph", command=self.show_graph).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Clear", command=self.clear).pack(side="left", padx=10)
        
        # Treeview for history
        tree_frame = ttk.LabelFrame(root, text="Recent Records", padding="10")
        tree_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        cols = ("ID", "Date", "Name", "BMI", "Category")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=5)
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(fill="both", expand=True)
        
        self.refresh_tree()
    
    def validate_float(self, value, name=""):
        try:
            val = float(value)
            if val <= 0: 
                raise ValueError("must be positive")
            if name == "height" and val > 3:
                raise ValueError("height < 3m")
            return val
        except:
            return None
    
    def calculate(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Enter your name")
            return
        weight = self.validate_float(self.weight_var.get())
        height = self.validate_float(self.height_var.get(), "height")
        if weight is None or height is None:
            messagebox.showerror("Error", "Enter valid weight (>0 kg) and height (0.5-3m)")
            return
        
        bmi = weight / (height ** 2)
        category = get_category(bmi)
        self.result_label.config(text=f"{name}: BMI {bmi:.2f} - {category}")
        
        # Save
        date = datetime.now().strftime("%Y-%m-%d %H:%M")
        c.execute("INSERT INTO records (date, name, bmi) VALUES (?, ?, ?)", (date, name, bmi))
        conn.commit()
        self.refresh_tree()
    
    def clear(self):
        self.name_var.set(""); self.weight_var.set(""); self.height_var.set("")
        self.result_label.config(text="")
    
    def refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        c.execute("SELECT id, date, name, bmi FROM records ORDER BY date DESC LIMIT 10")
        for row in c.fetchall():
            cat = get_category(row[3])
            self.tree.insert("", "end", values=(row[0], row[1], row[2], f"{row[3]:.2f}", cat))
    
    def view_history(self):
        self.refresh_tree()
        messagebox.showinfo("History", "Latest 10 records shown above")
    
    def show_graph(self):
        c.execute("SELECT date, bmi FROM records ORDER BY date")
        data = c.fetchall()
        if not data:
            messagebox.showinfo("No Data", "Calculate some BMIs first!")
            return
        
        dates = [datetime.strptime(d[0], "%Y-%m-%d %H:%M") for d in data]
        bmis = [d[1] for d in data]
        
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(dates, bmis, marker='o', linewidth=2, markersize=6)
        ax.axhline(y=18.5, color='r', linestyle='--', alpha=0.7, label='Underweight')
        ax.axhline(y=25, color='g', linestyle='--', alpha=0.7, label='Normal')
        ax.axhline(y=30, color='orange', linestyle='--', alpha=0.7, label='Overweight')
        ax.set_title("Your BMI Trends Over Time")
        ax.set_ylabel("BMI")
        ax.legend()
        ax.tick_params(axis='x', rotation=45)
        fig.autofmt_xdate()
        
        graph_win = tk.Toplevel(self.root)
        graph_win.title("BMI Trend Graph")
        canvas = FigureCanvasTkAgg(fig, master=graph_win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        toolbar = tk.Frame(graph_win); toolbar.pack(fill="x")
        canvas.get_tk_widget().pack(side="top", fill="both", expand=True)

if __name__ == "__main__":
    root = tk.Tk()
    app = BMICalculator(root)
    root.mainloop()
    conn.close()
