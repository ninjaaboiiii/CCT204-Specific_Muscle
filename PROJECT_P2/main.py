
import sqlite3
import customtkinter as ctk
from tkinter import ttk, messagebox
from database import WorkoutDatabase
from views import ExerciseProgressWindow, WorkoutWindow

#CREATING COLOR
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class Application(ctk.CTk):
    def __init__(self, database):
        super().__init__()
        self.database = database
        self.title("ChestTracker")
        self.geometry("1000x350")
        self.protocol("WM_DELETE_WINDOW", self.close_application)
        self.build_widgets()
        self.refresh_workout_history()

    # Styling the main frame and labels
    def build_widgets(self):
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=18, pady=18)


    #Menu move to the left
        sidebar = ctk.CTkFrame(frame)
        sidebar.pack(side="left", fill="y", padx= 10, pady= 10)

    #main menu
        content = ctk.CTkFrame(frame)
        content.pack(side="right", fill="both", expand=True)

        #TITLE
        ctk.CTkLabel(sidebar, text="Chest Tracker",
                     font=("Arial", 28, "bold")).pack(anchor="c", padx=18, pady=(12, 0))

        #BOTTOM WORDS FOR ENCOURAGEMENT
        ctk.CTkLabel(sidebar, text="Lets log what exercises you done with your chest.",
                     text_color="gray").pack(anchor="c", padx=18)

        #XP BAR
        self.xp_label = ctk.CTkLabel(sidebar,text="")
        self.xp_label.pack( anchor="c", padx=18)


        #TOOL BAR STYLING

        toolbar = ctk.CTkFrame(sidebar, fg_color="transparent")
        toolbar.pack( padx=18, pady=14)

        # CREATING BUTTONS FOR THE SIDE BARS
        for text, command in [("Log Workout", self.open_workout_form), ("Edit Selected", self.edit_workout),
                              ("Delete Selected", self.delete_workout), ("View Progress", self.open_progress)]:

        #CREATING MODERN BUTTON
            ctk.CTkButton(toolbar, text=text, command=command).pack(fill = "x", pady=6)

        #CREATE WORKOUT HISTORY TABLE
        table = ttk.Frame(content)
        table.pack(fill="both", expand=True)
        columns = ("Date", "Exercise", "Sets", "Reps", "Weight (lbs)")
        self.tree = ttk.Treeview(table, columns=columns, show="headings",
                                 selectmode="browse")
        for column, width in zip(columns, (120, 210, 65, 65, 100)):
            self.tree.heading(column, text=column)
            self.tree.column(column, width=width, minwidth=55, anchor="center")

        #SCROLL FOR WORKOUTS
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        self.status = ctk.CTkLabel(content, text="")
        self.status.pack(anchor="w", pady=(10, 0))

    #REFRESH AFTER CHANGES
    def refresh_workout_history(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        records = self.database.get_workouts()

        #ADD XP, INCENTIVE TO ADD WORKOUTS
        xp = len(records) * 20
        level = xp // 100 + 1

        #DISPLAYS XP LINE
        self.xp_label.configure(text=f"Level {level} | {xp % 100}/100 XP")

        # SAVED WORKOUTS FROM SQLITE
        for record in records:
            self.tree.insert("", "end", iid=str(record[0]), values=record[1:])
        self.status.configure(text=f"{len(records)} workout entries" if records else
                           "No entries yet. Select Log Workout to begin.")

    # GETTING THE SELECTED WORKOUT
    def selected_workout_id(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select a workout", "Select a workout in the history first.",
                                   parent=self)
            return None
        return int(selected[0])

    def open_workout_form(self):
        WorkoutWindow(self, self.database, self.refresh_workout_history)

    def edit_workout(self):
        workout_id = self.selected_workout_id()
        if workout_id is not None:
            WorkoutWindow(self, self.database, self.refresh_workout_history, workout_id)

    def delete_workout(self):
        workout_id = self.selected_workout_id()
        if workout_id is None:
            return
        if messagebox.askyesno("Delete workout", "Delete the selected workout?", parent=self):
            try:
                self.database.delete_workout(workout_id)
                self.refresh_workout_history()
            except sqlite3.Error as error:
                messagebox.showerror("Error. Cannot Delete.", str(error), parent=self)

    def open_progress(self):
        ExerciseProgressWindow(self, self.database)

    # CLOSING THE DATABASE AND APPLICATION
    def close_application(self):
        self.database.close()
        self.destroy()


#START APPLICATION
if __name__ == "__main__":
    database = WorkoutDatabase("ChestTracking.db")
    Application(database).mainloop()
