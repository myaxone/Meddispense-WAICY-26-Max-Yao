export type DoseState = 'not-dispensed' | 'dispensed' | 'taken';
export const initialTimes = ['8:00 AM', '12:00 PM', '8:00 PM'];
export const slots = ['Morning', 'Noon', 'Night'];
export const initialMedicines = ['Pill Red', 'Pill Blue', 'Pill White', 'Pill Green', 'Pill Yellow', 'Pill Pink'];
export const initialSchedule = [[1, 0, 1, 0, 0, 0], [0, 1, 0, 0, 1, 0], [1, 0, 0, 1, 0, 0]];
export function adjustCount(value: number, change: number) { return Math.max(0, Math.min(3, value + change)); }
export function validPin(pin: string) { return /^\d{4,6}$/.test(pin); }
export function requiresPin(role: 'Caregiver' | 'Patient') { return role === 'Caregiver'; }
export function validatePerson(name: string, pin: string, again: string, role: 'Caregiver' | 'Patient' = 'Caregiver') {
  if (!name.trim()) return 'Please enter a full name.';
  if (!requiresPin(role)) return '';
  if (!validPin(pin)) return 'Please use 4 to 6 numbers for your PIN.';
  if (pin !== again) return 'Your PINs do not match. Please try again.';
  return '';
}
export function cupResult(current: DoseState, answer: string): DoseState {
  return current === 'dispensed' && answer === 'empty' ? 'taken' : current;
}
export function formatDoseTime(value: string) {
  const [hours, minutes] = value.split(':').map(Number);
  return `${hours % 12 || 12}:${String(minutes).padStart(2, '0')} ${hours >= 12 ? 'PM' : 'AM'}`;
}
export function timeMinutes(value: string) {
  const [hours, minutes] = value.split(':').map(Number);
  return hours * 60 + minutes;
}
export function overdueDose(state: DoseState, scheduled: string, now: string) {
  return state !== 'taken' && timeMinutes(now) - timeMinutes(scheduled) > 30;
}
export const colors = [
  ['--background', '#FFFFFF', 'Screen and fields'],
  ['--foreground', '#172B35', 'Main text'],
  ['--primary', '#8B1E2D', 'All enabled buttons and brand'],
  ['--primary-foreground', '#FFFFFF', 'Text on primary buttons'],
  ['--secondary', '#EFF4F5', 'Secondary surfaces and table headers'],
  ['--secondary-foreground', '#172B35', 'Text on secondary surfaces'],
  ['--muted', '#F3F5F5', 'Page outside the device'],
  ['--muted-foreground', '#52616B', 'Supporting text and borders'],
  ['--border', '#9BA9AE', 'Dividers, field and frame borders'],
  ['--input', '#9BA9AE', 'Input borders'],
  ['--ring', '#8B1E2D', 'Keyboard focus outline'],
  ['--accent', '#F8EAED', 'Soft brand surface'],
  ['--accent-foreground', '#8B1E2D', 'Accent text'],
  ['--success', '#17643B', 'Taken dose text and success buttons'],
  ['--success-soft', '#EAF5ED', 'Success message background'],
  ['--destructive', '#B42318', 'Problems and not-taken text'],
  ['--destructive-foreground', '#FFFFFF', 'Text on red buttons'],
  ['--danger-soft', '#FCEDEB', 'Problem message background'],
  ['--alarm', '#F6C453', 'Alarm banner'],
  ['--alarm-foreground', '#493400', 'Alarm text'],
  ['--card', '#FFFFFF', 'Result and token surfaces'],
  ['--card-foreground', '#172B35', 'Surface text'],
  ['--popover', '#FFFFFF', 'Menu surfaces'],
  ['--popover-foreground', '#172B35', 'Menu text'],
];
export const measurements = [
  ['Font family', 'DejaVu Sans, Arial, sans-serif', 'All screens'],
  ['Supporting text', '18px / 400; line height 24px', 'Roles, status, labels, demo footer'],
  ['Standard text', '20px / 400; line height 26px', 'Names, inputs, result details'],
  ['Buttons', '20px / 700; line height 26px', 'All standard buttons'],
  ['Section heading', '24px / 700; line height 30px', 'Missed-dose groups, cup answer'],
  ['Main message', '28px / 400; line height 36px', 'Waiting, alarm and next-dose messages'],
  ['Screen title', '30px / 700; line height 38px', 'Caregiver and form headings'],
  ['Brand title', '36px / 700; line height 44px', 'Sign-in MedDispense heading'],
  ['Clock', '64px / 700; line height 76px', 'Patient waiting and done'],
  ['Keypad / pill count', '26px / 700; line height 32px', 'Digits, +, − and counts'],
  ['Alarm heading', '28px / 700; line height 36px', 'Pills are ready banner'],
  ['Device size', '800 × 480px', 'Fixed landscape; no scroll; border included'],
  ['Frame border', '1px', 'Thin device border'],
  ['Screen padding', '20px', 'All four edges'],
  ['Header / footer gap', '12px', 'Between page sections'],
  ['Standard button height', '60px', 'All touch buttons, including + and −'],
  ['Large check button', '84px', 'Check my pill cup'],
  ['Name button', '84px', 'Sign-in name choices'],
  ['Button padding', '8px vertical, 16px horizontal', 'Standard buttons'],
  ['Button / field border', '2px', 'Outlined buttons and all fields'],
  ['Input height', '60px', 'Name, PIN, time, medicine inputs'],
  ['Corner radius', '4px', 'Buttons, fields and status messages'],
  ['Touch-control gap', '12px', 'Standard controls'],
  ['Compact-control gap', '8px', 'Keypad and schedule + / −'],
  ['Keypad key', '108 × 60px', '3 columns × 4 rows; gap 8px'],
  ['Schedule row', '86px', 'Count 24px + controls 60px + 2px gap'],
  ['Schedule columns', '112px + six equal columns', 'Time labels then medicines A–F'],
  ['Cup photo', '380 × 285px', 'Left of result; entire placeholder photo visible'],
  ['PIN dot', '20 × 20px; gap 12px', 'Six positions; filled for entered digits'],
  ['Status strip', '78px; 3 equal columns', 'Every patient dose and its state'],
  ['Focus outline', '3px; offset 2px', 'Keyboard focus; no shadows'],
  ['Effects', 'None', 'No gradients, shadows or animations'],
];
