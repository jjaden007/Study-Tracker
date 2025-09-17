import tkinter as tk
from tkinter import simpledialog, messagebox
import json, os

DATA_FILE = "study_history.json"

# ---- backend functions ----
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"weeks": []}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def parse_time_input(time_str):
    """Convert input like '20', '3h', '1.5 hours' to minutes."""
    try:
        time_str = time_str.lower().replace(" ", "")
        if "h" in time_str:
            hours = float(time_str.replace("h", ""))
            return int(hours * 60)
        elif "hour" in time_str:
            hours = float(time_str.replace("hours", "").replace("hour",""))
            return int(hours * 60)
        else:
            return int(time_str)  # assume minutes if no h/hour
    except:
        raise ValueError("Invalid time format")

def minutes_to_hours_minutes(minutes):
    """Convert minutes to (hours, minutes) tuple."""
    hours = minutes // 60
    mins = minutes % 60
    return hours, mins

def format_hours_minutes(minutes):
    """Return a nicely formatted string like '2h 15m'."""
    h, m = minutes_to_hours_minutes(minutes)
    return f"{h}h {m}m" if h else f"{m}m"

def start_new_week():
    week_number = len(data["weeks"]) + 1
    new_week = {"week_number": week_number,
                "days": {d: [] for d in ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]}}
    data["weeks"].append(new_week)
    save_data(data)
    update_summary()
    messagebox.showinfo("New Week", f"✅ Week {week_number} created!")

def add_study_block():
    if not data["weeks"]:
        messagebox.showwarning("No Week", "Please create a new week first!")
        return
    day = simpledialog.askstring("Day", "Enter day (Mon/Tue/Wed/Thu/Fri/Sat/Sun):")
    time_input = simpledialog.askstring("Time", "Enter study time (e.g., 20, 1.5h, 2 hours):")
    try:
        minutes = parse_time_input(time_input)
    except:
        messagebox.showerror("Error", "Invalid time format!")
        return
    
    if day and minutes is not None:
        current_week = data["weeks"][-1]
        if day in current_week["days"]:
            current_week["days"][day].append(minutes)
            save_data(data)
            update_summary()
            messagebox.showinfo("Added", f"✅ Added {format_hours_minutes(minutes)} to {day}")
        else:
            messagebox.showerror("Error", "Invalid day entered.")

def update_summary():
    summary_text.delete("1.0", tk.END)
    if not data["weeks"]:
        summary_text.insert(tk.END, "⚠️ No weeks recorded yet.\n")
        return
    
    current_week = data["weeks"][-1]
    week_total = 0
    summary_text.insert(tk.END, f"📅 Week {current_week['week_number']} Summary:\n\n")
    for day, blocks in current_week["days"].items():
        day_total = sum(blocks)
        week_total += day_total
        formatted_blocks = [format_hours_minutes(b) for b in blocks]
        summary_text.insert(tk.END, f"{day}: {format_hours_minutes(day_total)} {formatted_blocks}\n")
    summary_text.insert(tk.END, f"\n🟢 Total this week: {format_hours_minutes(week_total)}\n")

# ---- GUI setup ----
data = load_data()

root = tk.Tk()
root.title("Study Tracker")

btn1 = tk.Button(root, text="➕ Add Block", command=add_study_block, width=20)
btn1.pack(pady=5)

btn2 = tk.Button(root, text="📅 New Week", command=start_new_week, width=20)
btn2.pack(pady=5)

summary_text = tk.Text(root, height=15, width=50)
summary_text.pack(pady=10)

update_summary()

root.mainloop()
