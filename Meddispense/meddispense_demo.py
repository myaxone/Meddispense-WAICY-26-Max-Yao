"""MedDispense with the pill-cup check added (for the WAICY demo video).

Runs the normal touchscreen app (meddispense_screen.py) with two changes:

1. While a dose alarm is on, the patient screen has a "Check my pill cup" button.
   Tapping it takes a picture, runs the pill model (pill_check.py) on the robot,
   and shows the photo with the answer.
2. A dose only counts as TAKEN once the picture shows the cup is empty.
   Dropping the pills only counts as DISPENSED. Dispensed still blocks a second
   dispense (never double-dose), but the alarm keeps going, and the caregiver
   sees the dose as missed, until the empty cup is confirmed.

No camera? Use --photo with pictures of the pill cup taken earlier. Give it several and
it uses them in order, one per tap (the last one repeats). The model still runs live
on each picture; only taking the picture is skipped. The screen then says
"Demo mode: saved photo", so viewers know the picture was taken earlier.

Put this file in the same folder as meddispense_screen.py, meddispense_core.py,
pill_check.py, pill_model.tflite and labels.txt.

    python3 meddispense_demo.py                                    robot, real camera
    python3 meddispense_demo.py --photo full.jpg --photo empty.jpg robot, saved photos
    add --simulate                                                 laptop, pretend robot
    add --fake-time "2026-11-28 08:02"                             pretend it's 8:02 (alarm on)
"""
import argparse
import base64
import io
import sys
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk

import meddispense_screen as screen
from meddispense_screen import Screen, tk_safe

core = screen.core

ANSWER_TEXT = {
    "has_pills": "Pills are still in the cup.",
    "empty": "The cup is empty.",
    "no_container": "No cup found under the dispenser.",
    "unsure": "The robot couldn't tell what's in the cup.",
}
PHOTO_BOX = (380, 285)   # biggest the photo can be on the 800x480 screen

saved_photos = []        # set by --photo
photos_used = 0
pill_check = None        # imported in main(), because it loads the model


# --------------------------------------------------------------------------- taking the picture
def take_picture():
    # Returns (RGB numpy array, saved photo name or None if it came from the camera).
    global photos_used
    import numpy as np
    from PIL import Image
    if saved_photos:
        path = saved_photos[min(photos_used, len(saved_photos) - 1)]
        photos_used += 1
        time.sleep(1.0)   # about as long as the webcam takes
        return np.array(Image.open(path).convert("RGB")), path.name
    return pill_check.take_photo(), None


def photo_for_tk(photo):
    # Tk can show PNGs itself, so this works without PIL's ImageTk add-on.
    from PIL import Image
    image = Image.fromarray(photo)
    image.thumbnail(PHOTO_BOX)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return tk.PhotoImage(data=base64.b64encode(buffer.getvalue()))


# --------------------------------------------------------------------------- dispensed vs taken
class CupCheckedSystem(core.MedDispenseSystem):
    # Same as MedDispenseSystem, except "taken" means the cup was seen empty after dispensing.
    # The confirmation is saved as "confirmed_taken" on the dose_log entry.

    def _entry(self, patient_username, day, slot):
        for entry in self.dose_log:
            if entry["patient"] == patient_username and entry["date"] == day.isoformat() and entry["slot"] == slot:
                return entry
        return None

    def has_dispensed(self, patient_username, day, slot):
        return self._entry(patient_username, day, slot) is not None

    def has_taken(self, patient_username, day, slot):
        entry = self._entry(patient_username, day, slot)
        return entry is not None and entry.get("confirmed_taken", False)

    def dose_status(self, patient_username, day, slot):
        # Every dose is in one of three states.
        if not self.has_dispensed(patient_username, day, slot):
            return "not dispensed"
        if not self.has_taken(patient_username, day, slot):
            return "dispensed, not taken"
        return "dispensed, taken"

    def missed_doses(self, caregiver, now=None):
        # Doses from today whose window has closed without being taken, saying which kind of miss.
        missed = super().missed_doses(caregiver, now)   # checks the caregiver and lists them
        if not missed:
            return missed
        now = now or core.get_now()
        lines = []
        for patient in self.get_patients(caregiver):
            for slot in core.DOSE_TIMES:
                pills = patient["schedule"].get(slot)
                if not pills or not any(line.startswith(f"{patient['full_name']} missed their {slot} ")
                                        for line in missed):
                    continue
                if self.dose_status(patient["username"], now.date(), slot) == "not dispensed":
                    lines.append(f"{patient['full_name']}: {slot} dose never dispensed "
                                 f"({self.describe_pills(pills)})")
                else:
                    lines.append(f"{patient['full_name']}: {slot} pills dispensed but NOT taken; "
                                 "still in the cup")
        return lines

    def dispense_for_patient(self, patient, dispenser, now=None):
        # Never double-dose: block a second dispense even if the first wasn't confirmed yet.
        now = now or core.get_now()
        slot = core.get_current_slot(now)
        if slot and self.has_dispensed(patient["username"], now.date(), slot):
            if self.has_taken(patient["username"], now.date(), slot):
                return False, f"You already took your {slot} dose today. Next dose: {self.next_dose_text(patient, now)}."
            return False, (f"Your {slot} pills are already in the cup. Take them, "
                           "then tap \"Check my pill cup\".")
        return super().dispense_for_patient(patient, dispenser, now)

    def confirm_taken(self, patient, answer, now=None):
        # Called with the AI's answer after a cup check. Returns (marked_taken, message).
        now = now or core.get_now()
        slot = core.get_current_slot(now)
        entry = self._entry(patient["username"], now.date(), slot) if slot else None
        if entry is None:
            return False, "Tap \"Take my medicine\" first to get your pills."
        if entry.get("confirmed_taken"):
            return True, f"Your {slot} dose was already marked as taken."
        if answer == "empty":
            entry["confirmed_taken"] = True
            entry["confirmed_time"] = now.strftime("%H:%M")
            self.save()
            return True, f"Your {slot} dose is marked as taken. Well done!"
        if answer == "has_pills":
            return False, "Not marked as taken yet. Please take your pills, then check again."
        if answer == "no_container":
            return False, "Not marked as taken. Put the cup back under the dispenser and check again."
        return False, "Not marked as taken. Try again, or ask your caregiver for help."


# --------------------------------------------------------------------------- screens
class DemoPatientHome(screen.PatientHome):
    # The normal patient screen plus a "Check my pill cup" button. The button only shows
    # during a dose window (the same window the reminder banner uses, DOSE_WINDOW_MINUTES
    # either side of the dose time), and stays after the pills drop so the cup can be checked.

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.check_button = ttk.Button(self, text="Check my pill cup", command=self.check_cup)
        self._alarm_timer = None
        self.update_check_button()

    def status_message(self):
        now = core.get_now()
        slot = core.get_current_slot(now)
        username = self.patient["username"]
        if (slot and self.system.has_dispensed(username, now.date(), slot)
                and not self.system.has_taken(username, now.date(), slot)):
            return "Your pills are in the cup. Take them, then tap \"Check my pill cup\"."
        return super().status_message()

    def alarm_on(self):
        slot = core.get_current_slot(core.get_now())
        return bool(slot and self.patient["schedule"].get(slot))

    def update_check_button(self):
        if self.alarm_on():
            if not self.check_button.winfo_ismapped():
                self.check_button.pack(fill="x", pady=(0, 8), after=self.take_button)
        elif not self.app.busy:
            self.check_button.pack_forget()
        self._alarm_timer = self.after(1000, self.update_check_button)

    def destroy(self):
        if self._alarm_timer is not None:
            self.after_cancel(self._alarm_timer)
        super().destroy()

    def check_cup(self):
        if self.app.busy:
            return
        self.app.busy = True
        self.check_button.configure(state="disabled")
        self.take_button.configure(state="disabled")
        self.status_label.configure(foreground=screen.TEXT)
        self.status_var.set("Taking a picture of the pill cup...")

        def work():
            photo, saved_name = take_picture()
            answer, confidence = pill_check.check_container(photo)
            return {"photo": photo, "saved_name": saved_name, "answer": answer, "confidence": confidence}

        self.app.run_in_background(work, self.checked)

    def checked(self, result):
        self.app.busy = False
        if not self.winfo_exists():
            return
        if isinstance(result, tuple):   # run_in_background caught an error
            self.check_button.configure(state="normal")
            self.take_button.configure(state="normal")
            self.status_label.configure(foreground=screen.DANGER)
            self.status_var.set(tk_safe(result[1]))
            return
        result["taken"], result["message"] = self.system.confirm_taken(self.patient, result["answer"])
        self.app.show(CupResultScreen, result)


class CupResultScreen(Screen):
    def __init__(self, parent, app, result):
        super().__init__(parent, app)
        bar = self.title_bar("Pill cup check")
        ttk.Button(bar, text="Done", command=lambda: app.show(screen.PatientHome)).pack(side="right")

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)
        self.image = photo_for_tk(result["photo"])   # keep a reference or Tk drops the picture
        tk.Label(body, image=self.image, bd=0).pack(side="left", anchor="n")

        side = ttk.Frame(body, padding=(16, 0, 0, 0))
        side.pack(side="left", fill="both", expand=True, anchor="n")
        ttk.Label(side, text=ANSWER_TEXT.get(result["answer"], result["answer"]),
                  font=("Arial", 18, "bold"), wraplength=360, justify="left").pack(anchor="w")
        ttk.Label(side, text=f"AI answer: {result['answer']}   Confidence: {result['confidence']:.0%}",
                  style="Muted.TLabel", wraplength=360).pack(anchor="w", pady=(6, 0))
        ttk.Label(side, text=tk_safe(result["message"]), font=("Arial", 16, "bold"),
                  foreground=screen.OK if result["taken"] else screen.DANGER,
                  wraplength=360, justify="left").pack(anchor="w", pady=(14, 0))
        if result["saved_name"]:
            ttk.Label(side, text=f"Demo mode: saved photo ({result['saved_name']}).\n"
                                 "Camera not connected; the AI ran live on this photo.",
                      style="Muted.TLabel", wraplength=360, justify="left").pack(anchor="sw",
                                                                                side="bottom")
        app.refresh_reminders()   # the alarm banner goes away once the dose is taken


# --------------------------------------------------------------------------- start
def main():
    global pill_check
    parser = argparse.ArgumentParser(description="MedDispense with the pill-cup check")
    parser.add_argument("--photo", action="append", default=[],
                        help="use this saved picture instead of the camera (repeat for several, used in order)")
    parser.add_argument("--simulate", action="store_true", help="use a pretend robot (for a laptop)")
    parser.add_argument("--fake-time", help='pretend it is this time, e.g. "2026-11-28 08:02"')
    parser.add_argument("--windowed", action="store_true", help="don't go full screen")
    args = parser.parse_args()

    for name in args.photo:
        path = Path(name).expanduser().resolve()
        if not path.exists():
            sys.exit(f"Can't find the photo {path}")
        saved_photos.append(path)
    try:
        import pill_check as loaded
    except Exception as exc:
        sys.exit(f"Couldn't load the pill model: {exc}\n"
                 "Are pill_check.py, pill_model.tflite and labels.txt in this folder?")
    pill_check = loaded

    screen.PatientHome = DemoPatientHome      # the app now opens the demo patient screen
    core.MedDispenseSystem = CupCheckedSystem  # and uses dispensed-vs-taken
    sys.argv = [sys.argv[0]] + [a for a in ("--simulate", "--windowed") if getattr(args, a[2:])]
    if args.fake_time:
        sys.argv += ["--fake-time", args.fake_time]
    screen.main()


if __name__ == "__main__":
    main()
