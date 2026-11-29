#!/usr/bin/env python3
"""MedDispense: scheduled medication dispenser with a touchscreen app.

Caregivers sign in to add patients and set what each patient takes in the
morning, at noon, and at night. Patients sign in and tap one big button: the
robot checks the clock and drops exactly the right pills.

Put this file in the SAME folder as ui9.py and ServoControl.py on the robot.

Run:
    python3 meddispense.py              on the robot (full screen)
    python3 meddispense.py --simulate   on a laptop, with a pretend robot
    python3 meddispense.py --check      run the self-tests (no robot needed)
Extra options:
    --fake-time "2026-10-04 08:05"   pretend it's that time (great for testing)
    --windowed                       don't go full screen

Close ui9.py before starting this app. Both programs use the same servos and sensors.
Press Esc to leave full screen.
"""

import argparse
import hashlib
import json
import os
import queue
import secrets
import shutil
import sys
import tempfile
import threading
import time
import tkinter as tk
from datetime import datetime, timedelta, time as dtime
from pathlib import Path
from tkinter import messagebox, ttk
from zoneinfo import ZoneInfo

# ===========================================================================
# Settings
# ===========================================================================

# The six medicine slots in the machine (same as MEDICINES in ui9.py)
MEDICINES = ("A", "B", "C", "D", "E", "F")

# ui9.py lets you dispense 1-9 pills at a time, so we keep the same limit.
MAX_PILLS_PER_DOSE = 9

# A patient may take their dose this many minutes before OR after the scheduled time.
DOSE_WINDOW_MINUTES = 60

# The time zone the robot is used in. The clock is converted to this zone.
TIMEZONE = "America/New_York"

# When each dose happens, as (hour, minute) on a 24-hour clock.
DOSE_TIMES = {
    "morning": (8, 0),    # 8:00 AM
    "noon":    (12, 0),   # 12:00 PM
    "night":   (20, 0),   # 8:00 PM
}

# ===========================================================================
# Clock
# ===========================================================================

_fake_now = None


def set_fake_time(text):
    # Pretend the current time is `text` ("YYYY-MM-DD HH:MM"). Pass None to use the real clock.
    global _fake_now
    _fake_now = None if text is None else datetime.strptime(text, "%Y-%m-%d %H:%M")


def get_now():
    # Return the current local time (or the fake time, if one is set).
    if _fake_now is not None:
        return _fake_now
    return datetime.now(ZoneInfo(TIMEZONE)).replace(tzinfo=None)


def get_current_slot(now):
    # Return "morning", "noon", or "night" if `now` is inside that dose window. Otherwise None.
    now_minutes = now.hour * 60 + now.minute
    for slot, (hour, minute) in DOSE_TIMES.items():
        slot_minutes = hour * 60 + minute
        if abs(now_minutes - slot_minutes) <= DOSE_WINDOW_MINUTES:
            return slot
    return None

# ===========================================================================
# Passwords
# ===========================================================================

def hash_password(password, salt):
    # Turn a password + salt (a hex string) into a hex hash string.
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        100_000,
    ).hex()

# ===========================================================================
# Accounts, schedules, and dose rules
# ===========================================================================

class MedDispenseSystem:
    def __init__(self, data_file):
        self.data_file = data_file
        self.users = {}
        self.dose_log = []
        self.medicine_labels = {m: f"Medicine {m}" for m in MEDICINES}
        self.load()

    # ------------------------------------------------------------------ saving
    def load(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.users = data.get("users", {})
            self.dose_log = data.get("dose_log", [])
            self.medicine_labels.update(data.get("medicine_labels", {}))

    def save(self):
        temp_path = self.data_file + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(
                {"users": self.users, "dose_log": self.dose_log, "medicine_labels": self.medicine_labels},
                f,
                indent=2,
            )
        os.replace(temp_path, self.data_file)

    # ---------------------------------------------------------------- accounts
    def _create_user(self, username, password, role, full_name):
        username = username.strip().lower()
        if not username:
            raise ValueError("Username can't be empty.")
        if username in self.users:
            raise ValueError(f"Username '{username}' is already taken.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters.")
        salt = secrets.token_hex(16)
        user = {
            "username": username,
            "role": role,
            "full_name": full_name.strip() or username,
            "salt": salt,
            "password_hash": hash_password(password, salt),
        }
        self.users[username] = user
        return user

    def _require_role(self, user, role):
        if user is None or user.get("role") != role:
            raise PermissionError(f"Only a {role} can do this.")

    def register_caregiver(self, username, password, full_name):
        user = self._create_user(username, password, "caregiver", full_name)
        user["patients"] = []
        self.save()
        return user

    def register_patient(self, caregiver, username, password, full_name):
        # A caregiver creates an account for one of their patients.
        self._require_role(caregiver, "caregiver")
        user = self._create_user(username, password, "patient", full_name)
        user["caregiver"] = caregiver["username"]
        user["schedule"] = {slot: {} for slot in DOSE_TIMES}
        caregiver["patients"].append(user["username"])
        self.save()
        return user

    def login(self, username, password):
        # Return the user dict if the username and password are correct, otherwise None.
        user = self.users.get(username.strip().lower())
        if user is None:
            return None
        attempt_hash = hash_password(password, user["salt"])
        # compare_digest is like == but takes the same time whether or not the hashes
        # match, so attackers can't learn anything from timing. A plain == is also fine
        # for this project.
        if secrets.compare_digest(attempt_hash, user["password_hash"]):
            return user
        return None

    # --------------------------------------------------------- caregiver tools
    def get_patients(self, caregiver):
        self._require_role(caregiver, "caregiver")
        return [self.users[name] for name in caregiver["patients"]]

    def label_medicine(self, caregiver, medicine, name):
        # Give a slot a friendly name, e.g. label_medicine(nurse, "A", "Lisinopril 10mg").
        self._require_role(caregiver, "caregiver")
        medicine = medicine.strip().upper()
        if medicine not in MEDICINES:
            raise ValueError(f"Slot must be one of {', '.join(MEDICINES)}.")
        self.medicine_labels[medicine] = name.strip()
        self.save()

    def set_schedule(self, caregiver, patient_username, slot, pills):
        # Set what `patient_username` takes at `slot`.
        # pills is a dict like {"A": 1, "C": 2}. It replaces whatever was there; {} clears the slot.
        self._require_role(caregiver, "caregiver")
        patient_username = patient_username.strip().lower()
        if patient_username not in caregiver["patients"]:
            raise PermissionError(f"'{patient_username}' is not one of your patients.")
        if slot not in DOSE_TIMES:
            raise ValueError(f"Time must be one of: {', '.join(DOSE_TIMES)}.")

        clean_pills = {}
        for medicine, quantity in pills.items():
            medicine = medicine.strip().upper()
            if medicine not in MEDICINES:
                raise ValueError(f"'{medicine}' is not a slot. Use {', '.join(MEDICINES)}.")
            if not isinstance(quantity, int) or quantity < 1 or quantity > MAX_PILLS_PER_DOSE:
                raise ValueError(f"Quantity must be a whole number from 1 to {MAX_PILLS_PER_DOSE}.")
            clean_pills[medicine] = quantity

        self.users[patient_username]["schedule"][slot] = clean_pills
        self.save()

    def missed_doses(self, caregiver, now=None):
        # List doses from today whose window has closed without the patient taking them.
        self._require_role(caregiver, "caregiver")
        now = now or get_now()
        missed = []
        for patient in self.get_patients(caregiver):
            for slot, (hour, minute) in DOSE_TIMES.items():
                window_end = datetime.combine(now.date(), dtime(hour, minute)) + timedelta(minutes=DOSE_WINDOW_MINUTES)
                if patient["schedule"].get(slot) and window_end < now and not self.has_taken(patient["username"], now.date(), slot):
                    missed.append(f"{patient['full_name']} missed their {slot} dose ({self.describe_pills(patient['schedule'][slot])})")
        return missed

    # ------------------------------------------------------------ dose history
    def has_taken(self, patient_username, day, slot):
        # True if the robot already dispensed this patient's `slot` dose on `day`.
        return any(
            entry["patient"] == patient_username and entry["date"] == day.isoformat() and entry["slot"] == slot
            for entry in self.dose_log
        )

    def describe_pills(self, pills):
        if not pills:
            return "nothing scheduled"
        return ", ".join(
            f"{quantity} x {self.medicine_labels.get(m, 'Medicine ' + m)} (slot {m})"
            for m, quantity in sorted(pills.items())
        )

    def next_dose(self, patient, now=None):
        # Return (datetime, slot) for the next dose the patient still needs to take, or None.
        now = now or get_now()
        for day_offset in (0, 1):
            day = now.date() + timedelta(days=day_offset)
            for slot, (hour, minute) in sorted(DOSE_TIMES.items(), key=lambda item: item[1]):
                if not patient["schedule"].get(slot):
                    continue
                dose_time = datetime.combine(day, dtime(hour, minute))
                if dose_time + timedelta(minutes=DOSE_WINDOW_MINUTES) < now:
                    continue
                if self.has_taken(patient["username"], day, slot):
                    continue
                return dose_time, slot
        return None

    def next_dose_text(self, patient, now=None):
        found = self.next_dose(patient, now)
        if found is None:
            return "not scheduled. Ask your caregiver to set up your schedule"
        dose_time, slot = found
        return f"{slot} at {dose_time.strftime('%I:%M %p on %a %b %d')}"

    # --------------------------------------------------------------- dispensing
    def dispense_for_patient(self, patient, dispenser, now=None):
        # The robot looks at the clock and dispenses this patient's pills.
        # Returns (success: bool, message: str).
        self._require_role(patient, "patient")
        now = now or get_now()

        # 1. Is it a dose time right now?
        slot = get_current_slot(now)
        if slot is None:
            return False, f"It's not time for a dose right now. Your next dose is {self.next_dose_text(patient, now)}."

        # 2. Does this patient take anything at this time?
        pills = patient["schedule"].get(slot, {})
        if not pills:
            return False, f"You have no medication scheduled for {slot}. Next dose: {self.next_dose_text(patient, now)}."

        # 3. Already taken today? (Never double-dose!)
        if self.has_taken(patient["username"], now.date(), slot):
            return False, f"You already took your {slot} dose today. Next dose: {self.next_dose_text(patient, now)}."

        # 4. Does the machine have enough of EVERY pill? Check all of them BEFORE dropping any.
        for medicine, quantity in pills.items():
            if dispenser.get_stock(medicine) < quantity:
                label = self.medicine_labels.get(medicine, medicine)
                return False, (
                    f"The machine is low on {label} (slot {medicine}): needs {quantity}, "
                    f"has {dispenser.get_stock(medicine)}. Please contact your caregiver."
                )

        # 5. Dispense every pill on the schedule and record how many actually came out.
        delivered = {}
        for medicine, quantity in sorted(pills.items()):
            delivered[medicine] = dispenser.dispense(medicine, quantity)

        complete = all(delivered.get(m, 0) >= q for m, q in pills.items())
        self.dose_log.append({
            "patient": patient["username"],
            "date": now.date().isoformat(),
            "slot": slot,
            "time": now.strftime("%H:%M"),
            "pills": delivered,
            "complete": complete,
        })
        self.save()

        if complete:
            return True, f"Here is your {slot} medication: {self.describe_pills(pills)}. 💊"
        return False, (
            f"Only part of your {slot} dose came out ({self.describe_pills(delivered)}). "
            "Please contact your caregiver. Do NOT try again."
        )

    # ---------------------------------------------------------------- reminders
    def check_reminders(self, now=None):
        # Return a reminder message for every patient whose dose is due right now and not yet taken.
        now = now or get_now()
        slot = get_current_slot(now)
        if slot is None:
            return []
        reminders = []
        for user in self.users.values():
            if user["role"] != "patient":
                continue
            pills = user["schedule"].get(slot, {})
            if pills and not self.has_taken(user["username"], now.date(), slot):
                reminders.append(
                    f"⏰ REMINDER for {user['full_name']}: it's time for your {slot} medication "
                    f"({self.describe_pills(pills)}). Please sign in to the dispenser."
                )
        return reminders

# ===========================================================================
# Dispensers (pretend robot and real robot)
# ===========================================================================

class SimulatedDispenser:
    def __init__(self, stock=None):
        self.stock = {m: 0 for m in MEDICINES}
        if stock:
            self.stock.update(stock)

    def get_stock(self, medicine):
        return self.stock.get(medicine, 0)

    def refill(self, medicine, count):
        self.stock[medicine] = self.get_stock(medicine) + count

    def dispense(self, medicine, quantity):
        delivered = min(quantity, self.get_stock(medicine))
        for i in range(delivered):
            print(f"   🤖 *whirr* dropping a pill from slot {medicine} ({i + 1}/{quantity})")
        self.stock[medicine] -= delivered
        return delivered

# Hardware settings from ui9.py. Keep these in sync with the real hardware wiring.
SENSOR_PINS = (17, 18, 23, 24, 25, 26)
SERVO_IDS = (6, 1, 2, 3, 4, 5)
MOVE_TIME_MS = 1000
SENSOR_DECISION_WAIT_SECONDS = 1.0
MIN_SENSOR_INTERVAL = 0.02
MAX_FAILED_POSITIONS = 6
STOCK_CSV = "medicine_counts.csv"   # same file ui9.py uses


class RobotDispenser:
    def __init__(self):
        import ServoControl
        from gpiozero import DigitalInputDevice

        self.servo_control = ServoControl
        self.lock = threading.Lock()
        self.counts = [0] * 6
        self.last_times = [0.0] * 6
        self.positions = [0] * 6
        self.directions = [1] * 6
        self.sensors = []
        for index, pin in enumerate(SENSOR_PINS):
            sensor = DigitalInputDevice(pin=pin, pull_up=True, bounce_time=0.003)
            sensor.when_activated = self._make_sensor_callback(index)
            self.sensors.append(sensor)

    # ----- stock (same CSV format as ui9.py: medicine,total,dispensed)
    def _read_stock(self):
        import csv
        records = {m: {"medicine": m, "total": 0, "dispensed": 0} for m in MEDICINES}
        if os.path.exists(STOCK_CSV):
            with open(STOCK_CSV, "r", encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    name = row.get("medicine", "").strip().upper()
                    if name in records:
                        records[name]["total"] = int(row.get("total", 0))
                        records[name]["dispensed"] = int(row.get("dispensed", 0))
        return records

    def _write_stock(self, records):
        import csv
        temp_path = STOCK_CSV + ".tmp"
        with open(temp_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=("medicine", "total", "dispensed"))
            writer.writeheader()
            writer.writerows(records[m] for m in MEDICINES)
        os.replace(temp_path, STOCK_CSV)

    def get_stock(self, medicine):
        record = self._read_stock()[medicine]
        return max(record["total"] - record["dispensed"], 0)

    def refill(self, medicine, count):
        # Caregiver added `count` pills to a slot (same as raising Total Stock in ui9.py).
        records = self._read_stock()
        records[medicine]["total"] += count
        self._write_stock(records)

    # ----- hardware
    def _make_sensor_callback(self, index):
        def detected():
            now = time.monotonic()
            with self.lock:
                if now - self.last_times[index] < MIN_SENSOR_INTERVAL:
                    return
                self.last_times[index] = now
                self.counts[index] += 1
        return detected

    def _advance_servo_position(self, index):
        # Same back-and-forth stepping as advance_servo_position() in ui9.py.
        next_position = self.positions[index] + self.directions[index] * 250
        if next_position >= 1000:
            next_position = 1000
            self.directions[index] = -1
        elif next_position <= 0:
            next_position = 0
            self.directions[index] = 1
        self.positions[index] = next_position
        return next_position

    def dispense(self, medicine, quantity):
        index = MEDICINES.index(medicine)
        with self.lock:
            start = self.counts[index]
        delivered = 0
        failed_positions = 0
        while delivered < quantity and failed_positions < MAX_FAILED_POSITIONS:
            before = delivered
            position = self._advance_servo_position(index)
            self.servo_control.setMoreBusServoMove([SERVO_IDS[index], position], 1, MOVE_TIME_MS)
            print(f"   🤖 slot {medicine}: servo {SERVO_IDS[index]} → {position}")
            time.sleep(MOVE_TIME_MS / 1000.0 + SENSOR_DECISION_WAIT_SECONDS)
            with self.lock:
                delivered = self.counts[index] - start
            failed_positions = 0 if delivered > before else failed_positions + 1

        records = self._read_stock()
        records[medicine]["dispensed"] += delivered
        self._write_stock(records)
        return delivered

    def close(self):
        for sensor in self.sensors:
            sensor.close()

# ===========================================================================
# Touchscreen settings
# ===========================================================================

HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "meddispense_data.json"          # accounts, schedules, dose history
SETTINGS_FILE = HERE / "meddispense_settings.json"  # dose times set on the screen
STOCK_CSV = str(HERE / "medicine_counts.csv")  # same stock file ui9.py uses

IDLE_SIGN_OUT_SECONDS = 120   # sign out automatically if nobody touches the screen
REMINDER_CHECK_MS = 30_000    # look for due doses every 30 seconds

BG = "#f4f6f8"
CARD = "#ffffff"
TEXT = "#1f2937"
MUTED = "#4b5563"
ACCENT = "#2563eb"
WARN_BG = "#fef3c7"
WARN_FG = "#92400e"
OK = "#047857"
DANGER = "#b91c1c"

# --------------------------------------------------------------------------- helpers
def tk_safe(text):
    # Tkinter on the Raspberry Pi can't draw emoji like 💊, so drop those characters.
    return "".join(ch for ch in str(text) if ord(ch) <= 0xFFFF)


def format_time(hour, minute):
    return dtime(hour, minute).strftime("%I:%M %p").lstrip("0")


def shorten(text, length):
    return text if len(text) <= length else text[: length - 1] + "…"


def make_username(system, full_name):
    # "Alice Johnson" -> "alice_johnson" (or "alice_johnson2" if that's taken).
    base = "".join(ch for ch in full_name.lower().replace(" ", "_") if ch.isalnum() or ch == "_") or "user"
    username, number = base, 2
    while username in system.users:
        username = f"{base}{number}"
        number += 1
    return username


def check_new_pin(pin, pin_again):
    # Return a problem message, or None if the PIN is OK.
    if pin != pin_again:
        return "The two PINs don't match."
    if not pin.isdigit() or len(pin) < 6:
        return "The PIN must be at least 6 digits (numbers only)."
    return None


def check_dose_times(times):
    # Dose windows must not overlap, or the robot couldn't tell which dose it is.
    minutes = [hour * 60 + minute for hour, minute in times.values()]   # morning, noon, night
    for earlier, later in zip(minutes, minutes[1:]):
        if later - earlier <= 2 * DOSE_WINDOW_MINUTES:
            return ("Times must go morning, then noon, then night, with more than "
                    f"{2 * DOSE_WINDOW_MINUTES // 60} hours between them.")
    return None


def load_settings():
    try:
        data = json.loads(SETTINGS_FILE.read_text())
        times = {slot: tuple(data["dose_times"][slot]) for slot in DOSE_TIMES}
        if check_dose_times(times) is None:
            DOSE_TIMES.update(times)
    except (OSError, ValueError, KeyError, TypeError):
        pass


def save_settings():
    SETTINGS_FILE.write_text(json.dumps({"dose_times": DOSE_TIMES}, indent=2))


def configure_style(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    root.configure(bg=BG)
    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=CARD)
    style.configure("TLabel", background=BG, foreground=TEXT, font=("Arial", 12))
    style.configure("Card.TLabel", background=CARD, foreground=TEXT, font=("Arial", 12))
    style.configure("Title.TLabel", background=BG, foreground=TEXT, font=("Arial", 20, "bold"))
    style.configure("Heading.TLabel", background=CARD, foreground="#374151", font=("Arial", 12, "bold"))
    style.configure("Value.TLabel", background=CARD, foreground=TEXT, font=("Arial", 16, "bold"))
    style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=("Arial", 11))
    style.configure("TButton", font=("Arial", 12), padding=(10, 6))
    style.configure("Big.TButton", font=("Arial", 15, "bold"), padding=(16, 10))
    style.configure("Huge.TButton", font=("Arial", 24, "bold"), padding=(20, 24))
    style.configure("Adjust.TButton", font=("Arial", 12, "bold"), padding=(1, 1), width=2)
    style.configure("Key.TButton", font=("Arial", 18, "bold"), padding=(6, 8), width=4)

# --------------------------------------------------------------------------- app
class MedDispenseApp:
    # Owns the window and switches between screens. Only one screen shows at a time.

    def __init__(self, root, system, dispenser, simulated=False, test_mode=False):
        self.root = root
        self.system = system
        self.dispenser = dispenser
        self.test_mode = test_mode
        self.alerts = []            # in test mode, pop-ups are saved here instead of shown
        self.current_user = None
        self.screen = None
        self.busy = False           # True while the robot is dropping pills
        self.ui_queue = queue.Queue()
        self.last_activity = time.monotonic()
        self._timers = {}

        root.title("MedDispense" + (" (SIMULATION: no real robot)" if simulated else ""))
        configure_style(root)
        self.reminder_var = tk.StringVar()
        self.banner = tk.Label(root, textvariable=self.reminder_var, bg=WARN_BG, fg=WARN_FG,
                               font=("Arial", 12, "bold"), justify="left", anchor="w",
                               wraplength=760, padx=12, pady=6)
        self.container = ttk.Frame(root, padding=16)
        self.container.pack(fill="both", expand=True)

        root.bind_all("<ButtonPress>", self.note_activity, add="+")
        root.bind_all("<KeyPress>", self.note_activity, add="+")
        root.protocol("WM_DELETE_WINDOW", self.quit)

        self.show(LoginScreen)
        self.schedule("queue", 100, self.process_queue)
        self.schedule("idle", 1000, self.check_idle)
        self.schedule("reminders", 200, self.reminder_loop)

    # ----- repeating timers
    def schedule(self, name, ms, callback):
        self._timers[name] = self.root.after(ms, callback)

    def stop_timers(self):
        for timer in self._timers.values():
            try:
                self.root.after_cancel(timer)
            except tk.TclError:
                pass

    # ----- switching screens
    def show(self, screen_class, *args):
        if self.screen is not None:
            self.screen.destroy()
        self.screen = screen_class(self.container, self, *args)
        self.screen.pack(fill="both", expand=True)

    def sign_in(self, user):
        self.current_user = user
        self.note_activity()
        if user["role"] == "caregiver":
            self.show(CaregiverHome)
        else:
            self.show(PatientHome)

    def sign_out(self):
        if self.busy:
            return
        self.current_user = None
        self.show(LoginScreen)
        self.refresh_reminders()

    def quit(self):
        if self.busy and not self.confirm("Exit", "The robot is dispensing. Stop and exit?"):
            return
        close = getattr(self.dispenser, "close", None)
        if close is not None:
            close()
        self.stop_timers()
        self.root.destroy()

    # ----- pop-ups
    def alert(self, title, message, kind="info"):
        message = tk_safe(message)
        if self.test_mode:
            self.alerts.append((kind, title, message))
            return
        {"info": messagebox.showinfo, "warning": messagebox.showwarning,
         "error": messagebox.showerror}[kind](title, message)

    def confirm(self, title, message):
        return True if self.test_mode else messagebox.askyesno(title, message)

    # ----- background work (the real robot takes a few seconds per pill)
    def run_in_background(self, work, on_done):
        def worker():
            try:
                result = work()
            except Exception as exc:
                result = (False, f"Something went wrong: {exc}. Please contact your caregiver.")
            self.ui_queue.put(lambda: on_done(result))
        threading.Thread(target=worker, daemon=True).start()

    def process_queue(self):
        try:
            while True:
                self.ui_queue.get_nowait()()
        except queue.Empty:
            pass
        self.schedule("queue", 100, self.process_queue)

    # ----- automatic sign-out
    def note_activity(self, _event=None):
        self.last_activity = time.monotonic()

    def check_idle(self):
        idle = time.monotonic() - self.last_activity
        if self.current_user is not None and not self.busy and idle > IDLE_SIGN_OUT_SECONDS:
            self.sign_out()
        self.schedule("idle", 1000, self.check_idle)

    # ----- reminders banner
    def reminder_loop(self):
        self.refresh_reminders()
        self.schedule("reminders", REMINDER_CHECK_MS, self.reminder_loop)

    def refresh_reminders(self):
        if self.busy:
            return
        reminders = self.system.check_reminders()
        if len(reminders) > 2:   # keep the banner small enough to fit on the screen
            reminders = reminders[:2] + [f"...and {len(reminders) - 2} more patients have medicine due now."]
        if reminders:
            self.reminder_var.set(tk_safe("\n".join(reminders)))
            self.banner.pack(before=self.container, fill="x")
        else:
            self.reminder_var.set("")
            self.banner.pack_forget()


class Screen(ttk.Frame):
    # Base class for every screen.

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.system = app.system
        self._timer = None

    def title_bar(self, text, back=None):
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 10))
        ttk.Label(bar, text=tk_safe(text), style="Title.TLabel").pack(side="left")
        if back is not None:
            ttk.Button(bar, text="← Back", command=back).pack(side="right")
        return bar

    def repeat(self, ms, callback):
        # Run callback now and then every `ms` milliseconds until this screen closes.
        def run():
            callback()
            self._timer = self.after(ms, run)
        run()

    def destroy(self):
        if self._timer is not None:
            self.after_cancel(self._timer)
        super().destroy()

# --------------------------------------------------------------------------- sign in
class LoginScreen(Screen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        bar = self.title_bar("MedDispense")
        self.clock_var = tk.StringVar()
        ttk.Label(bar, textvariable=self.clock_var, style="Muted.TLabel").pack(side="right")
        ttk.Label(self, text="Tap your name to sign in").pack(anchor="w")

        box = ttk.Frame(self)
        box.pack(fill="both", expand=True, pady=8)
        self.listbox = tk.Listbox(box, font=("Arial", 18), height=5, activestyle="none", exportselection=False,
                                  bg=CARD, fg=TEXT, selectbackground=ACCENT, bd=0, highlightthickness=1)
        scroll = ttk.Scrollbar(box, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scroll.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        users = sorted(self.system.users.values(),
                       key=lambda u: (u["role"] != "patient", u["full_name"].lower()))
        self.usernames = [user["username"] for user in users]
        for user in users:
            self.listbox.insert("end", f"  {user['full_name']}   ({user['role']})")
        if not users:
            self.listbox.insert("end", "  No accounts yet. Caregiver: tap 'New caregiver account'.")
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

        ttk.Button(self, text="New caregiver account",
                   command=lambda: app.show(NewCaregiverScreen)).pack(anchor="e")
        self.repeat(1000, lambda: self.clock_var.set(get_now().strftime("%a %b %d   %I:%M %p")))

    def on_select(self, _event=None):
        selection = self.listbox.curselection()
        if selection and selection[0] < len(self.usernames):
            self.app.show(PinScreen, self.usernames[selection[0]])


class PinScreen(Screen):
    def __init__(self, parent, app, username):
        super().__init__(parent, app)
        self.username = username
        self.title_bar(f"Hi {self.system.users[username]['full_name']}!", back=app.sign_out)

        body = ttk.Frame(self)
        body.pack(expand=True)
        left = ttk.Frame(body)
        left.pack(side="left", padx=(0, 30))
        ttk.Label(left, text="Enter your PIN", font=("Arial", 16)).pack(pady=(0, 8))
        self.pin_var = tk.StringVar()
        entry = ttk.Entry(left, textvariable=self.pin_var, show="•", font=("Arial", 22),
                          justify="center", width=10)
        entry.pack()
        entry.focus_set()
        entry.bind("<Return>", lambda _event: self.submit())
        ttk.Button(left, text="Sign in", style="Big.TButton", command=self.submit).pack(pady=16, fill="x")

        keypad = ttk.Frame(body)
        keypad.pack(side="left")
        keys = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "Clear", "0", "⌫"]
        for i, key in enumerate(keys):
            ttk.Button(keypad, text=key, style="Key.TButton",
                       command=lambda k=key: self.press(k)).grid(row=i // 3, column=i % 3, padx=4, pady=3)

    def press(self, key):
        if key == "Clear":
            self.pin_var.set("")
        elif key == "⌫":
            self.pin_var.set(self.pin_var.get()[:-1])
        else:
            self.pin_var.set(self.pin_var.get() + key)

    def submit(self):
        user = self.system.login(self.username, self.pin_var.get())
        if user is None:
            self.pin_var.set("")
            self.app.alert("Wrong PIN", "That PIN isn't right. Please try again.", "warning")
            return
        self.app.sign_in(user)


class PersonForm(Screen):
    # A form with a name and a PIN (typed twice). Used for new caregivers and new patients.
    heading = ""
    button_text = "Save"

    def __init__(self, parent, app, back):
        super().__init__(parent, app)
        self.title_bar(self.heading, back=back)
        card = ttk.Frame(self, style="Card.TFrame", padding=18)
        card.pack(fill="x")
        card.columnconfigure(1, weight=1)
        self.name_var = tk.StringVar()
        self.pin_var = tk.StringVar()
        self.pin_again_var = tk.StringVar()
        rows = (("Full name", self.name_var, ""),
                ("PIN (6+ digits)", self.pin_var, "•"),
                ("Type the PIN again", self.pin_again_var, "•"))
        for row, (label, variable, show) in enumerate(rows):
            ttk.Label(card, text=label, style="Heading.TLabel").grid(row=row, column=0, sticky="w",
                                                                    padx=(0, 12), pady=6)
            entry = ttk.Entry(card, textvariable=variable, show=show, font=("Arial", 15), width=24)
            entry.grid(row=row, column=1, sticky="ew", pady=6)
            if row == 0:
                entry.focus_set()
        ttk.Label(self, text="Tip: plug in the keyboard to type names.", style="Muted.TLabel").pack(anchor="w", pady=6)
        ttk.Button(self, text=self.button_text, style="Big.TButton", command=self.save).pack(anchor="e")

    def read_form(self):
        full_name = self.name_var.get().strip()
        if not full_name:
            self.app.alert("Missing name", "Please type a name.", "warning")
            return None
        problem = check_new_pin(self.pin_var.get(), self.pin_again_var.get())
        if problem:
            self.app.alert("PIN problem", problem, "warning")
            return None
        return full_name, self.pin_var.get()

    def save(self):
        raise NotImplementedError


class NewCaregiverScreen(PersonForm):
    heading = "New caregiver account"
    button_text = "Create account"

    def __init__(self, parent, app):
        super().__init__(parent, app, back=app.sign_out)

    def save(self):
        form = self.read_form()
        if form is None:
            return
        full_name, pin = form
        try:
            self.system.register_caregiver(make_username(self.system, full_name), pin, full_name)
        except ValueError as exc:
            self.app.alert("Couldn't create account", str(exc), "warning")
            return
        self.app.alert("Account created", f"Welcome, {full_name}! Tap your name to sign in.")
        self.app.show(LoginScreen)

# --------------------------------------------------------------------------- caregiver
class CaregiverHome(Screen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.caregiver = app.current_user
        self.title_bar(f"Caregiver: {self.caregiver['full_name']}")

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body, style="Card.TFrame", padding=12)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        ttk.Label(left, text="My patients", style="Heading.TLabel").pack(anchor="w")
        self.listbox = tk.Listbox(left, font=("Arial", 15), height=4, activestyle="none", exportselection=False,
                                  bg=CARD, fg=TEXT, selectbackground=ACCENT, bd=0, highlightthickness=1)
        self.listbox.pack(fill="x", pady=6)
        self.patients = self.system.get_patients(self.caregiver)
        for patient in self.patients:
            self.listbox.insert("end", "  " + patient["full_name"])
        if not self.patients:
            self.listbox.insert("end", "  No patients yet. Tap 'Add patient'.")
        self.listbox.bind("<<ListboxSelect>>", self.on_select)
        self.summary_var = tk.StringVar(value="Tap a patient to see their schedule.")
        ttk.Label(left, textvariable=self.summary_var, style="Card.TLabel", justify="left",
                  wraplength=420).pack(anchor="w", fill="x")

        right = ttk.Frame(body)
        right.pack(side="right", fill="y")
        buttons = (
            ("Add patient", lambda: app.show(AddPatientScreen)),
            ("Edit schedule", self.edit_schedule),
            ("Dose times", lambda: app.show(DoseTimesScreen)),
            ("Medicine names", lambda: app.show(MedicineNamesScreen)),
            ("Stock / refill", lambda: app.show(StockScreen)),
            ("Missed doses", self.show_missed),
            ("Sign out", app.sign_out),
            ("Close app", app.quit),
        )
        for text, command in buttons:
            ttk.Button(right, text=text, command=command, width=16).pack(fill="x", pady=2)

    def selected_patient(self):
        selection = self.listbox.curselection()
        if selection and selection[0] < len(self.patients):
            return self.patients[selection[0]]
        return None

    def on_select(self, _event=None):
        patient = self.selected_patient()
        if patient is None:
            return
        lines = [f"{slot.title()} ({format_time(*DOSE_TIMES[slot])}): "
                 f"{self.system.describe_pills(patient['schedule'].get(slot, {}))}"
                 for slot in DOSE_TIMES]
        self.summary_var.set("\n".join(lines))

    def edit_schedule(self):
        patient = self.selected_patient()
        if patient is None:
            self.app.alert("Pick a patient", "Tap a patient in the list first.")
            return
        self.app.show(ScheduleScreen, patient["username"])

    def show_missed(self):
        missed = self.system.missed_doses(self.caregiver)
        self.app.alert("Missed doses today", "\n".join(missed) if missed else "No missed doses today.")


class AddPatientScreen(PersonForm):
    heading = "Add a patient"
    button_text = "Add patient"

    def __init__(self, parent, app):
        super().__init__(parent, app, back=lambda: app.show(CaregiverHome))

    def save(self):
        form = self.read_form()
        if form is None:
            return
        full_name, pin = form
        username = make_username(self.system, full_name)
        try:
            self.system.register_patient(self.app.current_user, username, pin, full_name)
        except (ValueError, PermissionError) as exc:
            self.app.alert("Couldn't add patient", str(exc), "warning")
            return
        self.app.alert("Patient added", f"{full_name} was added. Now set their schedule.")
        self.app.show(ScheduleScreen, username)


class ScheduleScreen(Screen):
    def __init__(self, parent, app, patient_username):
        super().__init__(parent, app)
        self.patient = self.system.users[patient_username]
        self.title_bar(f"Schedule: {self.patient['full_name']}", back=lambda: app.show(CaregiverHome))
        ttk.Label(self, text="Tap + and − to choose how many pills of each medicine to take at each time.",
                  style="Muted.TLabel").pack(anchor="w")

        grid = ttk.Frame(self, style="Card.TFrame", padding=10)
        grid.pack(fill="x", pady=8)
        for col, medicine in enumerate(MEDICINES, start=1):
            name = shorten(self.system.medicine_labels.get(medicine, medicine), 11)
            ttk.Label(grid, text=tk_safe(f"{medicine}\n{name}"), style="Heading.TLabel",
                      justify="center", anchor="center").grid(row=0, column=col, padx=3, pady=(0, 6))

        # self.counts["morning"]["A"] is an IntVar holding how many A pills to take in the morning.
        self.counts = {}
        for row, slot in enumerate(DOSE_TIMES, start=1):
            ttk.Label(grid, text=f"{slot.title()}\n{format_time(*DOSE_TIMES[slot])}",
                      style="Heading.TLabel").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=6)
            self.counts[slot] = {}
            for col, medicine in enumerate(MEDICINES, start=1):
                variable = tk.IntVar(value=self.patient["schedule"].get(slot, {}).get(medicine, 0))
                self.counts[slot][medicine] = variable
                cell = ttk.Frame(grid, style="Card.TFrame")
                cell.grid(row=row, column=col, padx=3)
                ttk.Button(cell, text="−", style="Adjust.TButton",
                           command=lambda s=slot, m=medicine: self.change(s, m, -1)).pack(side="left")
                ttk.Label(cell, textvariable=variable, style="Value.TLabel", width=2,
                          anchor="center").pack(side="left")
                ttk.Button(cell, text="+", style="Adjust.TButton",
                           command=lambda s=slot, m=medicine: self.change(s, m, 1)).pack(side="left")

        ttk.Button(self, text="Save schedule", style="Big.TButton", command=self.save).pack(anchor="e")

    def change(self, slot, medicine, step):
        variable = self.counts[slot][medicine]
        variable.set(min(MAX_PILLS_PER_DOSE, max(0, variable.get() + step)))

    def save(self):
        try:
            for slot in DOSE_TIMES:
                pills = {medicine: variable.get()
                         for medicine, variable in self.counts[slot].items()
                         if variable.get() > 0}
                self.system.set_schedule(self.app.current_user, self.patient["username"], slot, pills)
        except (ValueError, PermissionError) as exc:
            self.app.alert("Couldn't save", str(exc), "warning")
            return
        self.app.alert("Saved", f"{self.patient['full_name']}'s schedule was saved.")
        self.app.show(CaregiverHome)


class DoseTimesScreen(Screen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.title_bar("Dose times", back=lambda: app.show(CaregiverHome))
        ttk.Label(self, style="Muted.TLabel", wraplength=760, justify="left",
                  text="These times are the same for every patient on this robot. A patient can take "
                       f"a dose up to {DOSE_WINDOW_MINUTES} minutes before or after its time.").pack(anchor="w")
        self.times = dict(DOSE_TIMES)
        self.time_vars = {}
        card = ttk.Frame(self, style="Card.TFrame", padding=14)
        card.pack(fill="x", pady=8)
        for row, slot in enumerate(self.times):
            ttk.Label(card, text=slot.title(), style="Heading.TLabel", width=9).grid(row=row, column=0, pady=6)
            self.time_vars[slot] = tk.StringVar(value=format_time(*self.times[slot]))
            for col, (text, minutes) in enumerate((("−1 h", -60), ("−15 m", -15)), start=1):
                ttk.Button(card, text=text, command=lambda s=slot, m=minutes: self.change(s, m)).grid(row=row, column=col, padx=3)
            ttk.Label(card, textvariable=self.time_vars[slot], style="Value.TLabel", width=9,
                      anchor="center").grid(row=row, column=3, padx=8)
            for col, (text, minutes) in enumerate((("+15 m", 15), ("+1 h", 60)), start=4):
                ttk.Button(card, text=text, command=lambda s=slot, m=minutes: self.change(s, m)).grid(row=row, column=col, padx=3)
        ttk.Button(self, text="Save times", style="Big.TButton", command=self.save).pack(anchor="e")

    def change(self, slot, minutes):
        hour, minute = self.times[slot]
        total = (hour * 60 + minute + minutes) % (24 * 60)
        self.times[slot] = (total // 60, total % 60)
        self.time_vars[slot].set(format_time(*self.times[slot]))

    def save(self):
        problem = check_dose_times(self.times)
        if problem:
            self.app.alert("Can't save these times", problem, "warning")
            return
        DOSE_TIMES.update(self.times)
        save_settings()
        self.app.alert("Saved", "Dose times saved.")
        self.app.show(CaregiverHome)


class MedicineNamesScreen(Screen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.title_bar("Medicine names", back=lambda: app.show(CaregiverHome))
        ttk.Label(self, text="Type what's loaded in each slot, e.g. 'Lisinopril 10mg'.",
                  style="Muted.TLabel").pack(anchor="w")
        card = ttk.Frame(self, style="Card.TFrame", padding=14)
        card.pack(fill="x", pady=8)
        self.name_vars = {}
        for row, medicine in enumerate(MEDICINES):
            ttk.Label(card, text=f"Slot {medicine}", style="Heading.TLabel").grid(row=row, column=0, padx=(0, 12), pady=3)
            self.name_vars[medicine] = tk.StringVar(value=self.system.medicine_labels.get(medicine, ""))
            ttk.Entry(card, textvariable=self.name_vars[medicine], font=("Arial", 13),
                      width=30).grid(row=row, column=1, sticky="ew", pady=3)
        ttk.Button(self, text="Save names", style="Big.TButton", command=self.save).pack(anchor="e")

    def save(self):
        for medicine, variable in self.name_vars.items():
            name = variable.get().strip()
            if name and name != self.system.medicine_labels.get(medicine):
                self.system.label_medicine(self.app.current_user, medicine, name)
        self.app.alert("Saved", "Medicine names saved.")
        self.app.show(CaregiverHome)


class StockScreen(Screen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.title_bar("Medicine stock", back=lambda: app.show(CaregiverHome))
        ttk.Label(self, text="After you put pills into a slot, add them here so the robot knows.",
                  style="Muted.TLabel").pack(anchor="w")
        card = ttk.Frame(self, style="Card.TFrame", padding=14)
        card.pack(fill="x", pady=8)
        self.stock_vars = {}
        for row, medicine in enumerate(MEDICINES):
            name = shorten(self.system.medicine_labels.get(medicine, medicine), 22)
            ttk.Label(card, text=tk_safe(f"Slot {medicine}  {name}"), style="Heading.TLabel",
                      width=28).grid(row=row, column=0, sticky="w", pady=3)
            self.stock_vars[medicine] = tk.StringVar()
            ttk.Label(card, textvariable=self.stock_vars[medicine], style="Card.TLabel",
                      width=10).grid(row=row, column=1)
            for col, amount in enumerate((-1, 1, 10), start=2):
                ttk.Button(card, text=f"{amount:+d}", width=4,
                           command=lambda m=medicine, a=amount: self.adjust(m, a)).grid(row=row, column=col, padx=3)
        self.refresh()

    def refresh(self):
        for medicine, variable in self.stock_vars.items():
            variable.set(f"{self.app.dispenser.get_stock(medicine)} left")

    def adjust(self, medicine, amount):
        if self.app.dispenser.get_stock(medicine) + amount < 0:
            return
        self.app.dispenser.refill(medicine, amount)
        self.refresh()

# --------------------------------------------------------------------------- patient
class PatientHome(Screen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.patient = app.current_user
        bar = self.title_bar(f"Hi {self.patient['full_name']}!")
        ttk.Button(bar, text="Sign out", command=app.sign_out).pack(side="right")
        self.clock_var = tk.StringVar()
        ttk.Label(self, textvariable=self.clock_var, font=("Arial", 16)).pack(anchor="w")
        self.status_var = tk.StringVar(value=tk_safe(self.status_message()))
        self.status_label = ttk.Label(self, textvariable=self.status_var, font=("Arial", 15, "bold"),
                                      wraplength=760, justify="left")
        self.status_label.pack(anchor="w", fill="x", pady=8)
        self.take_button = ttk.Button(self, text="Take my medicine", style="Huge.TButton",
                                      command=self.take_medicine)
        self.take_button.pack(fill="x", pady=8)
        lines = [f"{slot.title()} ({format_time(*DOSE_TIMES[slot])}): "
                 f"{self.system.describe_pills(self.patient['schedule'].get(slot, {}))}"
                 for slot in DOSE_TIMES]
        ttk.Label(self, text=tk_safe("\n".join(lines)), style="Muted.TLabel", justify="left",
                  wraplength=760).pack(anchor="w")
        self.repeat(1000, lambda: self.clock_var.set(get_now().strftime("%A  %I:%M %p")))

    def status_message(self):
        now = get_now()
        slot = get_current_slot(now)
        if (slot and self.patient["schedule"].get(slot)
                and not self.system.has_taken(self.patient["username"], now.date(), slot)):
            return f"It's time for your {slot} medicine. Tap the big button."
        return f"Your next dose is {self.system.next_dose_text(self.patient, now)}."

    def take_medicine(self):
        if self.app.busy:
            return
        self.app.busy = True
        self.take_button.configure(state="disabled")
        self.status_label.configure(foreground=TEXT)
        self.status_var.set("Dispensing... please wait.")

        def work():
            # This runs in the background so the screen doesn't freeze while the robot moves.
            return self.system.dispense_for_patient(self.patient, self.app.dispenser)

        self.app.run_in_background(work, self.finished)

    def finished(self, result):
        self.app.busy = False
        ok, message = result
        if not self.winfo_exists():
            return
        self.take_button.configure(state="normal")
        self.status_label.configure(foreground=OK if ok else DANGER)
        self.status_var.set(tk_safe(message))
        self.app.refresh_reminders()

# ===========================================================================
# Self-tests (python3 meddispense.py --check)
# ===========================================================================

def run_logic_checks():
    results = []

    def check(name, test):
        try:
            test()
            results.append((name, True, ""))
        except Exception as exc:
            results.append((name, False, f"{type(exc).__name__}: {exc}"))

    def fresh_system():
        # Builds test data by hand so each check stands on its own.
        if os.path.exists("check_data.json"):
            os.remove("check_data.json")
        s = MedDispenseSystem("check_data.json")
        cg = s._create_user("cg", "secret123", "caregiver", "Caregiver")
        cg["patients"] = ["pat"]
        p = s._create_user("pat", "patpass1", "patient", "Pat")
        p["caregiver"] = "cg"
        p["schedule"] = {slot: {} for slot in DOSE_TIMES}
        p["schedule"]["morning"] = {"A": 2}
        return s, cg, p

    def t1():
        assert DOSE_TIMES["noon"] == (12, 0), f"noon should be (12, 0), got {DOSE_TIMES['noon']}"
        assert DOSE_TIMES["night"] == (20, 0), f"night should be (20, 0), got {DOSE_TIMES['night']}"

    def t2():
        salt = "00" * 16
        h = hash_password("hello123", salt)
        assert isinstance(h, str) and len(h) == 64, "hash should be a 64-character hex string"
        assert h == hash_password("hello123", salt), "same password + salt should give the same hash"
        assert h != hash_password("hello124", salt), "different passwords should give different hashes"
        assert h != hash_password("hello123", "11" * 16), "different salts should give different hashes"

    def t3():
        s = MedDispenseSystem("check_data.json")
        s.users = {}
        s.register_caregiver("kim", "carepass1", "Kim")
        assert s.login("kim", "carepass1") is not None, "correct password should log in"
        assert s.login("KIM ", "carepass1") is not None, "usernames should ignore case/spaces"
        assert s.login("kim", "wrongpass") is None, "wrong password must NOT log in"
        assert s.login("nobody", "carepass1") is None, "unknown user must NOT log in"

    def t4():
        s, cg, p = fresh_system()
        s.register_patient(cg, "newbie", "newpass1", "Newbie")
        assert cg["patients"] == ["pat", "newbie"], f"caregiver's patient list should be ['pat', 'newbie'], got {cg['patients']}"

    def t5():
        s, cg, p = fresh_system()
        other = s.register_caregiver("other", "secret123", "Other")
        try:
            s.set_schedule(other, "pat", "noon", {"A": 1})
        except PermissionError:
            return
        raise AssertionError("a caregiver changed someone else's patient. Should raise PermissionError")

    def t6():
        s, cg, p = fresh_system()
        for bad in (0, 10, -1):
            try:
                s.set_schedule(cg, "pat", "noon", {"A": bad})
            except ValueError:
                continue
            raise AssertionError(f"quantity {bad} should raise ValueError")
        s.set_schedule(cg, "pat", "noon", {"A": 9})
        s.set_schedule(cg, "pat", "noon", {"A": 1})
        assert p["schedule"]["noon"] == {"A": 1}

    def t7():
        def at(hhmm):
            return get_current_slot(datetime.strptime("2026-10-04 " + hhmm, "%Y-%m-%d %H:%M"))
        expected = {"07:00": "morning", "08:00": "morning", "08:59": "morning", "09:01": None,
                    "11:30": "noon", "15:00": None, "20:45": "night", "23:00": None}
        for hhmm, slot in expected.items():
            assert at(hhmm) == slot, f"at {hhmm} expected {slot!r}, got {at(hhmm)!r}"

    def t8():
        s, cg, p = fresh_system()
        robot = SimulatedDispenser({"A": 10})
        now = datetime(2026, 10, 4, 8, 5)
        ok1, _ = s.dispense_for_patient(p, robot, now)
        ok2, msg2 = s.dispense_for_patient(p, robot, now + timedelta(minutes=10))
        assert ok1, "first dispense should work"
        assert not ok2 and "already" in msg2, "second dispense in the same slot must be refused"
        assert robot.get_stock("A") == 8, f"robot should have 8 left (dispensed once), has {robot.get_stock('A')}"

    def t9():
        s, cg, p = fresh_system()
        p["schedule"]["morning"] = {"A": 2, "B": 3}
        robot = SimulatedDispenser({"A": 10, "B": 1})
        ok, msg = s.dispense_for_patient(p, robot, datetime(2026, 10, 4, 8, 0))
        assert not ok and "low" in msg, "should refuse when B has only 1 pill but 3 are needed"
        assert robot.get_stock("A") == 10, "must NOT drop any A pills if B is short (all-or-nothing)"

    def t10():
        s, cg, p = fresh_system()
        p["schedule"]["morning"] = {"A": 2, "C": 1}
        robot = SimulatedDispenser({"A": 5, "C": 5})
        ok, msg = s.dispense_for_patient(p, robot, datetime(2026, 10, 4, 8, 0))
        assert ok, f"dispense should succeed, got: {msg}"
        assert robot.get_stock("A") == 3 and robot.get_stock("C") == 4, "should drop 2 x A and 1 x C"
        assert s.dose_log[-1]["pills"] == {"A": 2, "C": 1}, "dose log should record what was dispensed"

    def t11():
        s, cg, p = fresh_system()
        empty = s._create_user("empty", "patpass2", "patient", "Empty")
        empty["schedule"] = {slot: {} for slot in DOSE_TIMES}
        now = datetime(2026, 10, 4, 8, 0)
        r = s.check_reminders(now)
        assert len(r) == 1 and "Pat" in r[0], f"exactly Pat should be reminded, got {r}"
        s.dispense_for_patient(p, SimulatedDispenser({"A": 5}), now)
        assert s.check_reminders(now) == [], "no reminder after the dose was taken"

    tests = (
        ("dose times", t1), ("password hashing", t2), ("login", t3), ("add patient", t4),
        ("only your own patients", t5), ("pill quantity limits", t6), ("dose windows", t7),
        ("no double dosing", t8), ("all-or-nothing stock check", t9), ("dispensing", t10),
        ("reminders", t11),
    )
    for name, test in tests:
        check(name, test)

    if os.path.exists("check_data.json"):
        os.remove("check_data.json")

    print("Logic checks")
    for name, passed, error in results:
        print(("✅ " if passed else "❌ ") + name + ("" if passed else f": {error}"))
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"{passed}/{len(results)} logic checks passed\n")
    return passed == len(results)

# --------------------------------------------------------------------------- checks
def run_screen_checks():
    global DATA_FILE, SETTINGS_FILE
    saved_files = DATA_FILE, SETTINGS_FILE
    temp_dir = Path(tempfile.mkdtemp())
    DATA_FILE, SETTINGS_FILE = temp_dir / "data.json", temp_dir / "settings.json"
    saved_times = dict(DOSE_TIMES)
    set_fake_time("2026-10-04 08:05")
    root = tk.Tk()
    root.withdraw()
    system = MedDispenseSystem(str(DATA_FILE))
    robot = SimulatedDispenser({m: 30 for m in MEDICINES})
    app = MedDispenseApp(root, system, robot, simulated=True, test_mode=True)

    # Test accounts made directly, so each check stands on its own.
    checker = system.register_caregiver("checker", "123456", "Checker")
    patient = system.register_patient(checker, "pat_check", "654321", "Pat Check")
    results = []

    def check(name, test):
        try:
            test()
            results.append((name, True, ""))
        except Exception as exc:
            results.append((name, False, f"{type(exc).__name__}: {exc}"))
        finally:
            app.busy = False
            app.current_user = None
            app.show(LoginScreen)

    def s1():
        app.show(PinScreen, "checker")
        for key in "123457":
            app.screen.press(key)
        app.screen.press("⌫")
        app.screen.press("6")
        assert app.screen.pin_var.get() == "123456", f"PIN should be '123456', got {app.screen.pin_var.get()!r}"

    def s2():
        app.show(PinScreen, "checker")
        app.screen.pin_var.set("999999")
        app.screen.submit()
        assert app.current_user is None, "a wrong PIN must NOT sign in"
        app.screen.pin_var.set("123456")
        app.screen.submit()
        assert app.current_user is not None and app.current_user["username"] == "checker", "the right PIN should sign in"

    def s3():
        app.sign_in(system.users["checker"])
        assert isinstance(app.screen, CaregiverHome), f"caregiver should see CaregiverHome, saw {type(app.screen).__name__}"
        app.sign_in(system.users["pat_check"])
        assert isinstance(app.screen, PatientHome), f"patient should see PatientHome, saw {type(app.screen).__name__}"

    def s4():
        assert check_new_pin("123456", "123457") == "The two PINs don't match.", "different PINs should be rejected"
        assert check_new_pin("123456", "123456") is None, "matching 6-digit PINs should be OK"
        app.show(NewCaregiverScreen)
        app.screen.name_var.set("Nurse Ann")
        app.screen.pin_var.set("222222")
        app.screen.pin_again_var.set("222222")
        app.screen.save()
        assert system.login("nurse_ann", "222222") is not None, "the new caregiver account should exist"

    def s5():
        app.current_user = system.users["checker"]
        app.show(AddPatientScreen)
        app.screen.name_var.set("Alice Test")
        app.screen.pin_var.set("111111")
        app.screen.pin_again_var.set("111111")
        app.screen.save()
        assert "alice_test" in system.users["checker"]["patients"], "Alice should be one of the caregiver's patients"
        assert isinstance(app.screen, ScheduleScreen), "after adding a patient, the schedule screen should open"

    def s6():
        app.current_user = system.users["checker"]
        app.show(ScheduleScreen, "pat_check")
        counts = app.screen.counts["morning"]
        app.screen.change("morning", "A", -1)
        assert counts["A"].get() == 0, "count must not go below 0"
        for _ in range(12):
            app.screen.change("morning", "A", 1)
        assert counts["A"].get() == MAX_PILLS_PER_DOSE, f"count must stop at {MAX_PILLS_PER_DOSE}"
        app.screen.change("morning", "A", -1)
        assert counts["A"].get() == MAX_PILLS_PER_DOSE - 1

    def s7():
        app.current_user = system.users["checker"]
        app.show(ScheduleScreen, "pat_check")
        for slot in DOSE_TIMES:
            for variable in app.screen.counts[slot].values():
                variable.set(0)
        app.screen.counts["morning"]["A"].set(2)
        app.screen.counts["morning"]["C"].set(1)
        app.screen.counts["night"]["B"].set(1)
        app.screen.save()
        schedule = system.users["pat_check"]["schedule"]
        assert schedule["morning"] == {"A": 2, "C": 1}, f"morning should be {{'A': 2, 'C': 1}}, got {schedule['morning']}"
        assert schedule["noon"] == {}, f"noon should be empty, got {schedule['noon']}"
        assert schedule["night"] == {"B": 1}, f"night should be {{'B': 1}}, got {schedule['night']}"

    def s8():
        patient["schedule"]["morning"] = {"A": 2}
        system.dose_log = [e for e in system.dose_log if e["patient"] != "pat_check"]
        app.current_user = patient
        app.show(PatientHome)
        before = robot.get_stock("A")
        app.screen.take_medicine()
        deadline = time.monotonic() + 5
        while app.busy and time.monotonic() < deadline:
            root.update()
            time.sleep(0.01)
        assert robot.get_stock("A") == before - 2, f"robot should drop 2 x A (had {before}, now {robot.get_stock('A')})"
        assert "morning" in app.screen.status_var.get(), f"status should mention the dose, got {app.screen.status_var.get()!r}"

    def s9():
        reminded = system.register_patient(checker, "rem_check", "333333", "Rem Check")
        reminded["schedule"]["morning"] = {"B": 1}
        app.refresh_reminders()
        assert "Rem Check" in app.reminder_var.get(), f"banner should remind Rem Check, got {app.reminder_var.get()!r}"
        system.dispense_for_patient(reminded, robot)
        set_fake_time("2026-10-04 15:00")
        app.refresh_reminders()
        set_fake_time("2026-10-04 08:05")
        assert app.reminder_var.get() == "", f"banner should be empty when nothing is due, got {app.reminder_var.get()!r}"

    def s10():
        app.current_user = system.users["checker"]
        app.show(DoseTimesScreen)
        screen = app.screen
        screen.times = {"morning": (8, 0), "noon": (12, 0), "night": (20, 0)}
        screen.change("morning", 15)
        assert screen.times["morning"] == (8, 15), f"8:00 + 15 min should be (8, 15), got {screen.times['morning']}"
        screen.change("morning", -60)
        assert screen.times["morning"] == (7, 15), f"8:15 - 1 h should be (7, 15), got {screen.times['morning']}"
        screen.change("night", 4 * 60 + 30)
        assert screen.times["night"] == (0, 30), f"8:00 PM + 4.5 h should wrap to (0, 30), got {screen.times['night']}"
        screen.change("noon", -12 * 60 - 15)
        assert screen.times["noon"] == (23, 45), f"12:00 PM - 12 h 15 min should wrap to (23, 45), got {screen.times['noon']}"

    try:
        for name, test in (("PIN keypad", s1), ("PIN sign-in", s2), ("home screen by role", s3),
                           ("new PIN check", s4), ("add patient", s5), ("schedule +/- limits", s6),
                           ("save schedule", s7), ("take medicine", s8), ("reminder banner", s9),
                           ("dose time changes", s10)):
            check(name, test)
    finally:
        DOSE_TIMES.update(saved_times)
        set_fake_time(None)
        app.stop_timers()
        root.destroy()
        shutil.rmtree(temp_dir, ignore_errors=True)
        DATA_FILE, SETTINGS_FILE = saved_files

    print("Screen checks")
    for name, passed, error in results:
        print(("  PASS  " if passed else "  FAIL  ") + name + ("" if passed else f": {error}"))
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"{passed}/{len(results)} screen checks passed")
    return passed == len(results)

# --------------------------------------------------------------------------- start
def main():
    parser = argparse.ArgumentParser(description="MedDispense touchscreen app")
    parser.add_argument("--simulate", action="store_true", help="use a pretend robot (for a laptop)")
    parser.add_argument("--fake-time", help='pretend it is this time, e.g. "2026-10-04 08:05"')
    parser.add_argument("--windowed", action="store_true", help="don't go full screen")
    parser.add_argument("--check", action="store_true", help="run the self-tests")
    args = parser.parse_args()

    if args.check:
        logic_ok = run_logic_checks()
        screen_ok = run_screen_checks()
        sys.exit(0 if logic_ok and screen_ok else 1)
    if args.fake_time:
        set_fake_time(args.fake_time)
    load_settings()

    if args.simulate:
        dispenser = SimulatedDispenser({m: 30 for m in MEDICINES})
    else:
        try:
            dispenser = RobotDispenser()
        except Exception as exc:
            sys.exit(f"Couldn't start the robot hardware: {exc}\n"
                     "Is ui9.py still running? Close it first.\n"
                     "To try the app without the robot:  python3 meddispense.py --simulate")

    root = tk.Tk()
    root.geometry("800x480")
    root.minsize(780, 460)
    if not (args.simulate or args.windowed):
        root.attributes("-fullscreen", True)
    root.bind("<Escape>", lambda _event: root.attributes("-fullscreen", False))
    MedDispenseApp(root, MedDispenseSystem(str(DATA_FILE)), dispenser, simulated=args.simulate)
    root.mainloop()


if __name__ == "__main__":
    main()
