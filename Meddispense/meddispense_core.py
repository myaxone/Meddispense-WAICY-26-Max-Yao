"""MedDispense core logic: accounts, schedules, dose rules, and the robot driver.

ANSWER KEY. Same code as Parts 1-5 and Part 7 of the Colab notebook, with TODO 1-11
filled in, saved as a normal Python file so meddispense_screen.py can import it.

Check:   python3 meddispense_core.py
"""

import getpass
import hashlib
import json
import os
import secrets
import threading
import time
from datetime import datetime, timedelta, time as dtime
from zoneinfo import ZoneInfo

# The six medicine slots in the machine (same as MEDICINES in ui9.py)
MEDICINES = ("A", "B", "C", "D", "E", "F")

# ui9.py lets you dispense 1-9 pills at a time, so we keep the same limit.
MAX_PILLS_PER_DOSE = 9

# A patient may take their dose this many minutes before OR after the scheduled time.
DOSE_WINDOW_MINUTES = 60

# Google Colab's clock runs on UTC time, so we convert to the patient's time zone.
TIMEZONE = "America/New_York"

# Where accounts, schedules, and the dose history are saved.
DATA_FILE = "meddispense_data.json"


# When each dose happens, as (hour, minute) on a 24-hour clock.
# ✅ ANSWER (TODO 1)
DOSE_TIMES = {
    "morning": (8, 0),    # 8:00 AM
    "noon":    (12, 0),   # 12:00 PM
    "night":   (20, 0),   # 8:00 PM
}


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
        # ✅ ANSWER (TODO 7)
        if abs(now_minutes - slot_minutes) <= DOSE_WINDOW_MINUTES:
            return slot
    return None


def hash_password(password, salt):
    # Turn a password + salt (a hex string) into a hex hash string.
    # ✅ ANSWER (TODO 2)
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        100_000,
    ).hex()


class MedDispenseSystem:
    def __init__(self, data_file=DATA_FILE):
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
        # ✅ ANSWER (TODO 4)
        caregiver["patients"].append(user["username"])
        self.save()
        return user

    def login(self, username, password):
        # Return the user dict if the username and password are correct, otherwise None.
        user = self.users.get(username.strip().lower())
        if user is None:
            return None
        attempt_hash = hash_password(password, user["salt"])
        # ✅ ANSWER (TODO 3)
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
        # ✅ ANSWER (TODO 5)
        if patient_username not in caregiver["patients"]:
            raise PermissionError(f"'{patient_username}' is not one of your patients.")
        if slot not in DOSE_TIMES:
            raise ValueError(f"Time must be one of: {', '.join(DOSE_TIMES)}.")

        clean_pills = {}
        for medicine, quantity in pills.items():
            medicine = medicine.strip().upper()
            if medicine not in MEDICINES:
                raise ValueError(f"'{medicine}' is not a slot. Use {', '.join(MEDICINES)}.")
            # ✅ ANSWER (TODO 6)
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
        # ✅ ANSWER (TODO 8)
        if self.has_taken(patient["username"], now.date(), slot):
            return False, f"You already took your {slot} dose today. Next dose: {self.next_dose_text(patient, now)}."

        # 4. Does the machine have enough of EVERY pill? Check all of them BEFORE dropping any.
        for medicine, quantity in pills.items():
            # ✅ ANSWER (TODO 9)
            if dispenser.get_stock(medicine) < quantity:
                label = self.medicine_labels.get(medicine, medicine)
                return False, (
                    f"The machine is low on {label} (slot {medicine}): needs {quantity}, "
                    f"has {dispenser.get_stock(medicine)}. Please contact your caregiver."
                )

        # 5. Dispense every pill on the schedule and record how many actually came out.
        delivered = {}
        # ✅ ANSWER (TODO 10)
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
            # ✅ ANSWER (TODO 11)
            if pills and not self.has_taken(user["username"], now.date(), slot):
                reminders.append(
                    f"⏰ REMINDER for {user['full_name']}: it's time for your {slot} medication "
                    f"({self.describe_pills(pills)}). Please sign in to the dispenser."
                )
        return reminders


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


# Copied from ui9.py. Keep these in sync with the real hardware wiring.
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


def run_reminder_loop(system, check_every_seconds=60, remind_every_minutes=15, stop_event=None):
    # Background loop: print reminders while a dose is due (every `remind_every_minutes`).
    last_sent = {}
    while stop_event is None or not stop_event.is_set():
        now = get_now()
        for message in system.check_reminders(now):
            previous = last_sent.get(message)
            if previous is None or now - previous >= timedelta(minutes=remind_every_minutes):
                print("\n" + message)   # 💡 next step: also beep a buzzer / light an LED here
                last_sent[message] = now
        time.sleep(check_every_seconds)


import builtins


def run_checks():
    results = []

    def check(name, test):
        try:
            test()
            results.append((name, True, ""))
        except Exception as exc:
            results.append((name, False, f"{type(exc).__name__}: {exc}"))

    def fresh_system():
        # Builds test data by hand so one unfinished TODO doesn't break the other checks.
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

    def t12():
        s, cg, p = fresh_system()
        robot = SimulatedDispenser({"A": 5})
        set_fake_time("2026-10-04 08:00")
        answers = iter(["1", "0"])
        real_input = builtins.input
        builtins.input = lambda prompt="": next(answers)
        try:
            patient_menu(s, p, robot)
        finally:
            builtins.input = real_input
            set_fake_time(None)
        assert robot.get_stock("A") == 3, "choosing 1 in the patient menu should dispense the dose"

    tests = [t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11]
    if "patient_menu" in globals():
        tests.append(t12)
    for number, test in enumerate(tests, start=1):
        check(f"TODO {number}", test)

    if os.path.exists("check_data.json"):
        os.remove("check_data.json")

    print()
    for name, passed, error in results:
        print(("✅ " if passed else "❌ ") + name + ("" if passed else f": {error}"))
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\n{passed}/{len(results)} checks passed")


if __name__ == "__main__":
    run_checks()
