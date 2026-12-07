"""SQ LITE"""
import sqlite3


#TYPES OF EXERCISES
EXERCISES = [
    ("Bench Press", "Chest"),
    ("Incline Bench Press", "Chest"),
    ("Dumbbell Press", "Chest"),
    ("Incline Dumbbell Press", "Chest"),
    ("Cable Fly", "Chest"),
]


class WorkoutDatabase:
    def __init__(self, filename="ChestTracking.db"):
        #CONNECTING SQLITE
        self.conn = sqlite3.connect(filename)

        #ENFORCING
        self.conn.execute("PRAGMA foreign_keys = ON")

        # CREATING THE TABLE
        self.setup()

    def setup(self):
        cursor = self.conn.cursor()
        # CREATING A CONNECT USING FOREIGN KEY
        cursor.execute("""CREATE TABLE IF NOT EXISTS exercises (
            exercise_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            muscle_group TEXT NOT NULL
        )""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS workouts (
            workout_id INTEGER PRIMARY KEY,
            exercise_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            sets INTEGER NOT NULL,
            reps INTEGER NOT NULL,
            weight REAL NOT NULL,
            FOREIGN KEY (exercise_id) REFERENCES exercises(exercise_id)
        )""")
        #ADD DEFAULT EXERCISE IF EMPTY
        cursor.execute("SELECT COUNT(*) FROM exercises")
        if cursor.fetchone()[0] == 0:
            for exercise in EXERCISES:
                cursor.execute(
                    "INSERT INTO exercises (name, muscle_group) VALUES (?, ?)",
                    exercise
                )
        self.conn.commit()
    # EXERCISE FOR DROP DOWN
    def get_exercises(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT exercise_id, name, muscle_group FROM exercises "
                       "ORDER BY muscle_group, name")
        return cursor.fetchall()

    def get_workouts(self):
        cursor = self.conn.cursor()
        cursor.execute("""SELECT w.workout_id, w.date, e.name, w.sets,
                                 w.reps, w.weight
                          FROM workouts w JOIN exercises e
                          ON w.exercise_id = e.exercise_id
                          ORDER BY w.date DESC, w.workout_id DESC""")
        return cursor.fetchall()

    # JOINING TABLES
    def get_workout(self, workout_id):
        cursor = self.conn.cursor()
        cursor.execute("""SELECT exercise_id, date, sets, reps, weight
                          FROM workouts WHERE workout_id = ?""",
                       (workout_id,))
        return cursor.fetchone()

    #ADD & SAVE FOR WORKOUT
    def add_workout(self, exercise_id, date, sets, reps, weight):
        cursor = self.conn.cursor()
        cursor.execute("""INSERT INTO workouts
                          (exercise_id, date, sets, reps, weight)
                          VALUES (?, ?, ?, ?, ?)""",
                       (exercise_id, date, sets, reps, weight))
        self.conn.commit()

    # UPDATE EXIST WORKOUT
    def update_workout(self, workout_id, exercise_id, date, sets, reps, weight):
        cursor = self.conn.cursor()
        cursor.execute("""UPDATE workouts SET exercise_id = ?, date = ?,
                          sets = ?, reps = ?, weight = ? WHERE workout_id = ?""",
                       (exercise_id, date, sets, reps, weight, workout_id))
        self.conn.commit()

    #DELETE A WORKOUT
    def delete_workout(self, workout_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM workouts WHERE workout_id = ?", (workout_id,))
        self.conn.commit()

    #GETTING DATA FOR A SELECTED EXERCISE
    def get_progress_history(self, exercise_id):
        cursor = self.conn.cursor()
        cursor.execute("""SELECT date, weight FROM workouts
                          WHERE exercise_id = ? ORDER BY date, workout_id""",
                       (exercise_id,))
        return cursor.fetchall()

    #RETRIEVING DATA OF COUNT, MAX WEIGHT AND AVG FROM DATA BASE
    def get_exercise_stats(self, exercise_id):
        cursor = self.conn.cursor()
        cursor.execute("""SELECT COUNT(*), MAX(weight), AVG(weight)
                          FROM workouts WHERE exercise_id = ?""",
                       (exercise_id,))
        return cursor.fetchone()

    def close(self):
        self.conn.close()
