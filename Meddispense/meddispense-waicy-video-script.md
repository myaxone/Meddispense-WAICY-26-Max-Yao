# MedDispense — WAICY 6-Minute Video
### Script & Storyboard

**Runtime:** 6:00 total
- **Part 1 — Presentation:** 0:00–3:00 (the problem, the AI, the impact)
- **Part 2 — Demo:** 3:00–6:00 (hardware dispensing, then the app)

**Pacing:** ~128 words/minute overall. The presentation runs ~150 wpm; the demo runs a little slower (~120 wpm) so each action has room to breathe. Speak clearly and let the visuals carry the demo beats — the pauses between action steps are intentional.

**On-screen captions:** each beat lists a suggested lower-third caption. If you add captions or subtitles in editing, use these; they match the deck's navy/cyan look.

---

## Part 1 — Presentation (0:00–3:00)

### Beat 1 · 0:00–0:15 — Title (Slide 0)
**Visual:** Dark cover — MedDispense wordmark, the rotating six-chamber ring, "Presented by Max Yao."
**Caption:** `MedDispense — AI-powered medication management for dementia`

> Every day, millions of people living with dementia take medication — and every day, some of them forget. I'm Max Yao, and this is MedDispense: an AI-powered dispenser that makes sure the right dose is taken, every single time.

*(42 words)*

### Beat 2 · 0:15–0:50 — The Problem (Slide 1)
**Visual:** "One slip of memory…" title, the three stats (57M / 18% / 5%), and the "day of doses" strip showing a missed dose and a doubled dose.
**Caption:** `57M people · 18% forget · 5% over-take`

> Fifty-seven million people worldwide live with dementia, which is a condition that attacks memory and clouds judgment. For people with this disease, that can turn a simple pill into a daily risk. Studies show about eighteen percent of these patients forget to take their medication and around five percent of people take it more often than they should. A missed dose means their condition could worsen. A repeated dose can mean an accidental overdose. Both are dangerous, and both happen silently in the home, every day.

*(90 words)*

### Beat 3 · 0:50–1:15 — My Motivation (Slide 2)
**Visual:** "She managed every dose, every single day" with the two-person diagram (grandfather + grandmother, connected by a single dose).
**Caption:** `Motivation — a family's care, one dose at a time`

> My grandfather actually had dementia, and my grandmother was his main caregiver. Although I did not make this machine in time for her to use, I made it because the task that I saw my grandmother complete every day, managing doeses and schedules, made me want to be able to share that weight with her. My goal is to alleviate pressure on some future caregivers and to tackle this problem once and for all.


### Beat 4 · 1:15–1:45 — Introducing MedDispense (Slide 3)
**Visual:** Prototype photo, five spec rows (six chambers · rotating dispenser · laser gate · locking system · Raspberry Pi 5), and the 4-step flow.
**Caption:** `Six chambers · laser gate · locking system · Raspberry Pi 5`

> So I built MedDispense. The robot is a six-chamber medicine dispenser;one chamber per medication — built around a Raspberry Pi 5. When a dose is due, a motor rotates the correct chamber into place and releases the pills. They fall through a laser gate that counts each one as it passes, and a locking system keeps the medication sealed the rest of the time.


### Beat 5 · 1:45–2:20 — How the AI Works (Slide 5)
**Visual:** The 5-step flow (camera → image → CNN → status → caregiver) and the three classification states.
**Caption:** `A CNN trained on 900 images · 3 states`

> The cool part about this machine is the AI checking system. After every dispense, a camera takes a picture of the container. That image goes into a convolutional neural network — which I trained on nine hundred labeled images. It categorizes the box into one of three states: pills still present, no pills present, or no container at all. And if pills remain past the window, it alerts the caregiver. 


### Beat 6 · 2:20–2:50 — Expected Impact (Slides 6–7)
**Visual:** Three benefit cards (patients / caregivers / facilities) and the market funnel (TAM → SAM → SOM).
**Caption:** `Independence for patients · visibility for caregivers · $494M reachable`

> I created this machine also with the goal of letting patients regain their independence, while staying safe. This allows caregivers to attend to more important matters, while also easing the workload. For hospitals and nursing homes, having a robot in each room can manage the prescriptions of many patients while also cutting down on labor costs. There is also a big market for this robot. Currently, there lies a 3.4 billion dollar category with a servicable market of around 500 million dollars. I believe with future improvements, such as a lidar navigation system around the hospital would expand the market even more.

### Beat 7 · 2:50–3:00 — Transition to Demo
**Visual:** Fade from slides to the prototype.
**Caption:** `Demo — how it actually works`

> Let me show you how it actually works — first the hardware, then the software that runs it.

*(19 words)*

---

## Part 2 — Demo (3:00–6:00)

### Beat 8 · 3:00–3:12 — Setup
**Visual:** Close-up of the dispenser; highlight the six chambers.
**Caption:** `The hardware`

> Here's the prototype. The heart of it is this rotating dispenser, with six independent chambers.

*(17 words)*

### Beat 9 · 3:12–3:35 — Schedule & Reminder
**Visual:** App reminder card — "Morning dose · Lisinopril, Metformin · 8:00 AM" — and the allowed-window bar.
**Caption:** `A schedule, a reminder, a safe window`

> Everything starts with a schedule. Here we can first login to the app, before checking the medication schedules.  At 10 pm, the medication drops into the box. A reminder will appear to tell the person that their pill is ready. If the pill is not taken within a certain time an alarm sounds and the caregiver is notified. 

### Beat 10 · 3:35–4:00 — The Dispense
**Visual:** Animated chamber rotation → pills drop through the laser gate → count ticks up → lock closes.
**Caption:** `Rotate → drop → count → lock`

> The motor rotates the correct chamber into position. The dose drops through the opening, and the laser gate counts the pills as they pass. One… two. Then the lock re-engages, sealing the unit until the next set time.

### Beat 11 · 4:00–4:25 — The AI Check
**Visual:** Camera frame over the container → result "no pills present ✓" → automatic log entry.
**Caption:** `Camera → CNN → "no pills present"`

> And now the AI. After the dispense, the camera captures the container. The neural network inspects it — and sees it's empty. No pills present. The caregiver sees the dose was taken, and saves time + effort.



### Beat 12 · 4:25–4:50 — The App Walkthrough
**Visual:** Login screen → dose reminder → patient catalog.
**Caption:** `Login · dose reminder · patient catalog`

> This is the login screen, with separate accounts for caregivers and patients. The dose reminder shows today's schedule, the current window, and other useful info.


### Beat 13 · 4:50–5:20 — The "Aha": Catching a Missed Dose
**Visual:** A dispensed cup left full → camera re-check → "pills present" → alert banner on the caregiver's phone.
**Caption:** `"Pills present" → caregiver alert`

> The verification is important, because, say, a dose is dispensed, but the patient forgets to take it. The next time the camera checks, the network sees pills still present — and it flags the caregiver. This guarantees safety and prevents missed doses. 

*(63 words)*

### Beat 14 · 5:20–5:45 — Future Goal
**Visual:** Robot-on-wheels concept, more chambers in a smaller body, a LiDAR route traced over a hospital floor plan.
**Caption:** `Next: wheels + LiDAR, bedside-to-bedside`

> And this is only the beginning. My envisioned v2 puts this on wheels with more chambers in a smaller body — navigating a hospital on a guided LiDAR system, going bedside to bedside to deliver every patient's dose.

*(40 words)*

### Beat 15 · 5:45–6:00 — Close
**Visual:** Return to the cover / MedDispense wordmark.
**Caption:** `MedDispense — thank you`

> Thats it for my project. I hope to continue improving! Thank you!

*(17 words)*

---

## Shot-by-shot storyboard

| # | Time | On screen | Narration (key line) | Caption |
|---|------|-----------|----------------------|---------|
| 1 | 0:00–0:15 | Cover + rotating chamber ring | "…makes sure the right dose is taken, every single time." | MedDispense — AI-powered medication management |
| 2 | 0:15–0:50 | Problem: stats + dose strip | "…both happen silently in the home, every day." | 57M people · 18% forget · 5% over-take |
| 3 | 0:50–1:15 | Motivation: two-person diagram | "…for every family like mine." | A family's care, one dose at a time |
| 4 | 1:15–1:45 | Prototype + 5 spec rows + flow | "…sealed the rest of the time." | Six chambers · laser gate · lock · Raspberry Pi 5 |
| 5 | 1:45–2:20 | AI flow + 3 classification states | "…it verifies it." | CNN trained on 900 images · 3 states |
| 6 | 2:20–2:50 | Benefit cards + market funnel | "…doesn't have to worry about the next dose." | Independence · visibility · $494M |
| 7 | 2:50–3:00 | Fade to prototype | "…first the hardware, then the software." | Demo — how it works |
| 8 | 3:00–3:12 | Dispenser close-up | "…six independent chambers." | The hardware |
| 9 | 3:12–3:35 | Reminder card + window bar | "…never early enough to take it twice." | A schedule, a reminder, a safe window |
| 10 | 3:35–4:00 | Animated dispense | "One… two. Then the lock re-engages." | Rotate → drop → count → lock |
| 11 | 4:00–4:25 | Camera check → "no pills present" | "…without lifting a finger." | Camera → CNN → "no pills present" |
| 12 | 4:25–4:50 | Login → reminder → catalog | "…on schedule, needs attention, or refill soon." | Login · dose reminder · patient catalog |
| 13 | 4:50–5:20 | Missed dose → alert | "…catches the moment the medication was left behind." | "Pills present" → caregiver alert |
| 14 | 5:20–5:45 | Wheels + LiDAR concept | "…bedside to bedside to deliver every patient's dose." | Next: wheels + LiDAR |
| 15 | 5:45–6:00 | Cover / wordmark | "…a daily guarantee. Thank you." | MedDispense — thank you |

---

## Recording & editing notes

- **Narration total:** ~770 words over 6:00 = ~128 wpm. Read the presentation beats at a steady ~150 wpm; slow down for the demo beats so the action lands.
- **The "aha" (Beat 13) is the emotional peak** of the demo — give it a half-beat of silence after "it flags the caregiver" before you continue.
- **Visual aids for Part 1** can be the HTML deck itself (presented fullscreen). The captions above are optional lower-thirds, not required.
- **Demo visuals:** if you can film the real prototype dispensing, use it for Beats 8–11. Otherwise, the on-screen animation (chamber → drop → laser count → lock) plus the app screens is a clean simulated demo.
- **Two jump-cut rules:** cut on the action (right as a pill drops or a screen changes), and never cut while you're mid-sentence — land the sentence, then cut.
- **Audio:** record narration and any mechanism sounds separately; the laser-gate "count" and lock "click" are the only sound effects the demo benefits from.
