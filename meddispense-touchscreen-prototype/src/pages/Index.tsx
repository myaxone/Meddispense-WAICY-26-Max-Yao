import { useState, type ReactNode } from 'react';
import { Button } from '@/components/ui/button';
import { ArrowLeft, Check, Minus, Plus, LogOut, Bell, ChevronLeft, ChevronRight } from 'lucide-react';
import cupPhoto from '@/assets/meddispense-cup.png.asset.json';
import { adjustCount, validPin, validatePerson, cupResult, initialTimes, initialMedicines, initialSchedule, slots, formatDoseTime, colors, measurements, requiresPin, overdueDose, timeMinutes, type DoseState } from '@/lib/meddispense';

type Person = { name: string; role: 'Caregiver' | 'Patient' };
const screenNames = [
  ['signin', '1. Sign in'], ['pin', '2. PIN pad'], ['caregiver', '3. Caregiver home'],
  ['add', '4. Add patient'], ['schedule', '5. Edit schedule'], ['stock', '6. Pill stock'],
  ['missed', '7. Missed doses'], ['waiting', '8. Patient · waiting'], ['alarm', '9. Patient · alarm'],
  ['result', '10. Pill cup · empty'], ['result-full', '10. Pill cup · not empty'], ['done', '11. Patient · done'],
  ['new', 'New caregiver'], ['times', 'Dose times'], ['medicines', 'Medicine names'], ['notifications', 'Caregiver notifications'],
];
const initialPeople: Person[] = [{ name: 'Sarah Miller', role: 'Caregiver' }, { name: 'James Wilson', role: 'Caregiver' }, { name: 'Margaret Ellis', role: 'Patient' }, { name: 'Robert Chen', role: 'Patient' }];
const copyGrid = () => initialSchedule.map(row => [...row]);
function TouchButton({ children, onClick, secondary = false, className = '', disabled = false, label }: { children: ReactNode; onClick?: () => void; secondary?: boolean; className?: string; disabled?: boolean; label?: string }) {
  return <Button className={`touch-button ${className}`} variant={secondary ? 'outline' : 'default'} disabled={disabled} onClick={onClick} aria-label={label}>{children}</Button>;
}
function DoseStrip({ state, times }: { state: DoseState; times: string[] }) {
  return <div className="dose-strip">{slots.map((slot, i) => <div className={`dose-item ${i === 0 && state === 'taken' ? 'state-success' : i === 0 && state === 'dispensed' ? 'state-problem' : ''}`} key={slot}>
    <strong>{slot} · {times[i]}</strong><span>{i > 0 || state === 'not-dispensed' ? 'Not dispensed' : state === 'dispensed' ? 'Dispensed · not taken' : <><Check size={18} /> Taken</>}</span>
  </div>)}</div>;
}
export default function Index() {
  const [screen, setScreen] = useState('signin');
  const [tokens, setTokens] = useState(false);
  const [people, setPeople] = useState(initialPeople);
  const [chosen, setChosen] = useState<Person>(initialPeople[0]);
  const [patient, setPatient] = useState('Margaret Ellis');
  const [caregiver, setCaregiver] = useState('Sarah Miller');
  const [pin, setPin] = useState('');
  const [page, setPage] = useState(0);
  const [patientPage, setPatientPage] = useState(0);
  const [notice, setNotice] = useState('');
  const [fullName, setFullName] = useState('');
  const [newPin, setNewPin] = useState('');
  const [again, setAgain] = useState('');
  const [medicines, setMedicines] = useState(initialMedicines);
  const [medicineDraft, setMedicineDraft] = useState(initialMedicines);
  const [times, setTimes] = useState(initialTimes);
  const [timeDraft, setTimeDraft] = useState(['08:00', '12:00', '20:00']);
  const [savedTimes, setSavedTimes] = useState(['08:00', '12:00', '20:00']);
  const [schedules, setSchedules] = useState<Record<string, number[][]>>({ 'Margaret Ellis': copyGrid(), 'Robert Chen': copyGrid() });
  const [scheduleDraft, setScheduleDraft] = useState(copyGrid);
  const [stocks, setStocks] = useState([42, 28, 56, 18, 35, 12]);
  const [doseStates, setDoseStates] = useState<Record<string, DoseState[]>>({});
  const [demoTime, setDemoTime] = useState('07:45');
  const [notificationPage, setNotificationPage] = useState(0);
  const dose = doseStates[patient]?.[0] || 'not-dispensed';
  function setPatientDose(name: string, state: DoseState) {
    setDoseStates(previous => ({ ...previous, [name]: [state, ...(previous[name]?.slice(1) || ['not-dispensed', 'not-dispensed'])] }));
  }
  function setDose(state: DoseState) { setPatientDose(patient, state); }
  const [answer, setAnswer] = useState('empty');
  const [checkAnswer, setCheckAnswer] = useState('empty');
  const patients = people.filter(p => p.role === 'Patient');
  const notifications = patients.flatMap(p => savedTimes.flatMap((scheduled, i) => {
    const state = doseStates[p.name]?.[i] || 'not-dispensed';
    if (!(schedules[p.name]?.[i]?.some(count => count > 0)) || !overdueDose(state, scheduled, demoTime)) return [];
    return [{ name: p.name, slot: slots[i], scheduled, state, minutes: timeMinutes(demoTime) - timeMinutes(scheduled) }];
  }));
  const visibleNotificationPage = Math.min(notificationPage, Math.max(0, Math.ceil(notifications.length / 2) - 1));
  function go(next: string) {
    setNotice(''); setTokens(false);
    if (next === 'schedule') setScheduleDraft((schedules[patient] || copyGrid()).map(row => [...row]));
    if (next === 'medicines') setMedicineDraft([...medicines]);
    if (next === 'times') setTimeDraft([...savedTimes]);
    if (next === 'add' || next === 'new') { setFullName(''); setNewPin(''); setAgain(''); }
    if (next === 'pin') setPin('');
    if (next === 'notifications') setNotificationPage(0);
    setScreen(next);
  }
  function jump(next: string) {
    if (['waiting', 'alarm', 'result', 'result-full', 'done'].includes(next)) {
      setPatient('Margaret Ellis');
      setPatientDose('Margaret Ellis', next === 'waiting' ? 'not-dispensed' : next === 'done' || next === 'result' ? 'taken' : 'dispensed');
      setDemoTime(next === 'waiting' ? '07:45' : next === 'done' || next === 'result' ? '08:05' : '08:00');
      setAnswer(next === 'result-full' ? 'has_pills' : 'empty');
    }
    if (next === 'pin' && !requiresPin(chosen.role)) setChosen(people.find(p => p.role === 'Caregiver') || initialPeople[0]);
    go(next);
  }
  function savePerson() {
    const role = screen === 'new' ? 'Caregiver' : 'Patient';
    const error = validatePerson(fullName, newPin, again, role);
    if (error) { setNotice(error); return; }
    if (people.some(p => p.name.toLowerCase() === fullName.trim().toLowerCase())) { setNotice('That name is already listed. Please use a different name.'); return; }
    const name = fullName.trim();
    setPeople([...people, { name, role }]);
    if (role === 'Patient') { setPatient(name); setSchedules({ ...schedules, [name]: Array.from({ length: 3 }, () => Array(6).fill(0)) }); }
    go(role === 'Caregiver' ? 'signin' : 'caregiver'); setNotice(`${name} added.`);
  }
  function checkCup() {
    setAnswer(checkAnswer); setDose(cupResult(dose, checkAnswer)); go(checkAnswer === 'empty' ? 'result' : 'result-full');
  }
  const title = (text: string, right?: ReactNode) => <header className="screen-header"><h1>{text}</h1>{right}</header>;
  const back = (next = 'caregiver') => <TouchButton secondary onClick={() => go(next)}><ArrowLeft /> Back</TouchButton>;
  const actions = (save: () => void, next = 'caregiver') => <footer className="screen-actions">{back(next)}<TouchButton onClick={save}><Check /> Save</TouchButton></footer>;
  const patientHeader = () => title(`Hi ${patient.split(' ')[0]}`, <TouchButton secondary onClick={() => go('signin')}><LogOut /> Sign out</TouchButton>);
  const form = screen === 'add' || screen === 'new';
  return <main className="prototype-page">
    <div className="demo-bar">
      <div className="demo-title"><strong>MedDispense</strong><span>Touchscreen prototype · 800 × 480</span></div>
      <div className="demo-controls"><label htmlFor="demo-screen">Demo: jump to screen</label><select id="demo-screen" value={tokens ? 'tokens' : screen} onChange={e => e.target.value === 'tokens' ? setTokens(true) : jump(e.target.value)}>{screenNames.map(([id, label]) => <option key={id} value={id}>{label}</option>)}<option value="tokens">Design tokens</option></select><Button className="demo-token-button" variant="outline" onClick={() => setTokens(!tokens)}>{tokens ? 'Back to screen' : 'Design tokens'}</Button></div>
    </div>
    {tokens ? <section className="tokens-page"><header><h1>Design tokens</h1><p>MedDispense · Python Tkinter reference</p></header><h2>Colors</h2><table><thead><tr><th>Color</th><th>Hex code</th><th>Use</th></tr></thead><tbody>{colors.map(([token, hex, use]) => <tr key={token}><td><span className="color-swatch" style={{ background: `hsl(var(${token}))` }} />{token.replace('--', '')}</td><td><code>{hex}</code></td><td>{use}</td></tr>)}</tbody></table><h2>Type and dimensions</h2><table><thead><tr><th>Token</th><th>Value</th><th>Use</th></tr></thead><tbody>{measurements.map(([token, value, use]) => <tr key={token}><td>{token}</td><td>{value}</td><td>{use}</td></tr>)}</tbody></table></section> : <>
    <div className="device-wrap"><section className={`device-screen screen-${screen}`} aria-label="MedDispense touchscreen">
      {screen === 'signin' && <>
        <header className="signin-header"><div><h1>MedDispense</h1><p>Please tap your name</p></div><span className="brand-cross" aria-hidden="true">+</span></header>
        <div className="name-grid">{people.slice(page * 4, page * 4 + 4).map(person => <TouchButton secondary className="name-button" key={person.name} onClick={() => { setChosen(person); if (requiresPin(person.role)) go('pin'); else { setPatient(person.name); go('waiting'); } }}><span>{person.name}</span><small>{person.role}</small><ChevronRight /></TouchButton>)}</div>
        <footer className="signin-footer"><TouchButton onClick={() => go('new')}><Plus /> New caregiver</TouchButton>{people.length > 4 && <div className="pagination"><TouchButton secondary label="Previous names" disabled={page === 0} onClick={() => setPage(page - 1)}><ChevronLeft /></TouchButton><span>{page + 1} / {Math.ceil(people.length / 4)}</span><TouchButton secondary label="Next names" disabled={(page + 1) * 4 >= people.length} onClick={() => setPage(page + 1)}><ChevronRight /></TouchButton></div>}</footer>{notice && <p className="inline-notice state-success">{notice}</p>}
      </>}
      {screen === 'pin' && <>{title('Enter your PIN')}<div className="pin-layout"><div className="pin-summary"><h2>{chosen.name}</h2><p>{chosen.role}</p><div className="pin-dots" aria-label={`${pin.length} digits entered`}>{Array.from({ length: 6 }, (_, i) => <span className={i < pin.length ? 'filled' : ''} key={i} />)}</div><p className="pin-caption">4 to 6 numbers</p><TouchButton disabled={!validPin(pin)} onClick={() => { if (chosen.role === 'Caregiver') { setCaregiver(chosen.name); go('caregiver'); } else { setPatient(chosen.name); setDose('not-dispensed'); go('waiting'); } }}>Sign in</TouchButton>{back('signin')}</div><div className="keypad">{[1, 2, 3, 4, 5, 6, 7, 8, 9].map(n => <TouchButton secondary key={n} onClick={() => setPin((pin + n).slice(0, 6))}>{n}</TouchButton>)}<TouchButton secondary label="Clear PIN" onClick={() => setPin('')}>Clear</TouchButton><TouchButton secondary onClick={() => setPin((pin + '0').slice(0, 6))}>0</TouchButton><TouchButton secondary onClick={() => setPin(pin.slice(0, -1))}>Delete</TouchButton></div></div></>}
      {screen === 'caregiver' && <>{title(`Hi ${caregiver.split(' ')[0]}`, <TouchButton secondary onClick={() => go('signin')}><LogOut /> Sign out</TouchButton>)}<div className="caregiver-layout"><section className="patient-list"><h2>Your patients</h2>{patients.slice(patientPage * 2, patientPage * 2 + 2).map(p => <TouchButton secondary className={`patient-choice ${patient === p.name ? 'selected' : ''}`} key={p.name} onClick={() => setPatient(p.name)}><span>{p.name}</span>{patient === p.name && <Check />}</TouchButton>)}{patients.length > 2 && <div className="pagination"><TouchButton secondary label="Previous patients" disabled={patientPage === 0} onClick={() => setPatientPage(patientPage - 1)}><ChevronLeft /></TouchButton><TouchButton secondary label="Next patients" disabled={(patientPage + 1) * 2 >= patients.length} onClick={() => setPatientPage(patientPage + 1)}><ChevronRight /></TouchButton></div>}<TouchButton secondary onClick={() => go('add')}><Plus /> Add patient</TouchButton></section><div className="caregiver-tools"><TouchButton onClick={() => go('schedule')}>Edit schedule</TouchButton><TouchButton secondary onClick={() => go('times')}>Dose times</TouchButton><TouchButton secondary onClick={() => go('medicines')}>Medicine names</TouchButton><TouchButton secondary onClick={() => go('stock')}>Pill stock</TouchButton><TouchButton secondary onClick={() => go('missed')}>Missed doses</TouchButton><TouchButton secondary onClick={() => go('notifications')}><Bell /> Alerts ({notifications.length})</TouchButton><p className="selected-label">For {patient}</p></div></div><p role="status" aria-live="polite" className={`notification-summary ${notifications.length ? 'state-problem' : ''}`}>{notifications.length ? `${notifications.length} overdue dose alerts. Open Alerts to review.` : 'No overdue dose alerts.'}</p>{notice && <p className="inline-notice state-success">{notice}</p>}</>}
      {form && <>{title(screen === 'new' ? 'New caregiver' : 'Add patient')}<div className="person-form"><label>Full name<input maxLength={28} value={fullName} onChange={e => setFullName(e.target.value)} autoComplete="off" /></label>{screen === 'new' && <div className="pin-fields"><label>PIN<input type="password" inputMode="numeric" maxLength={6} value={newPin} onChange={e => setNewPin(e.target.value.replace(/\D/g, ''))} autoComplete="new-password" /></label><label>PIN again<input type="password" inputMode="numeric" maxLength={6} value={again} onChange={e => setAgain(e.target.value.replace(/\D/g, ''))} autoComplete="new-password" /></label></div>}<p className={notice ? 'form-notice state-problem' : 'form-notice'}>{notice || (screen === 'new' ? 'Choose a PIN with 4 to 6 numbers.' : 'Patients tap their name to enter. No PIN needed.')}</p></div>{actions(savePerson, screen === 'new' ? 'signin' : 'caregiver')}</>}
      {screen === 'schedule' && <>{title('Edit schedule', <span className="header-patient">{patient}</span>)}<div className="schedule-grid"><div className="schedule-heading">Dose time</div>{medicines.map((m, i) => <div className="schedule-heading" key={i}><strong>{String.fromCharCode(65 + i)}</strong><span>{m}</span></div>)}{scheduleDraft.map((row, r) => <div className="schedule-row" key={r}><div className="schedule-time"><strong>{slots[r]}</strong><span>{times[r]}</span></div>{row.map((count, c) => <div className="schedule-cell" key={c}><output aria-label={`${slots[r]} ${medicines[c]} pill count`}>{count}</output><div><TouchButton secondary disabled={count === 0} label={`Remove ${slots[r]} ${medicines[c]}`} onClick={() => setScheduleDraft(scheduleDraft.map((line, ri) => line.map((v, ci) => ri === r && ci === c ? adjustCount(v, -1) : v)))}><Minus /></TouchButton><TouchButton secondary disabled={count === 3} label={`Add ${slots[r]} ${medicines[c]}`} onClick={() => setScheduleDraft(scheduleDraft.map((line, ri) => line.map((v, ci) => ri === r && ci === c ? adjustCount(v, 1) : v)))}><Plus /></TouchButton></div></div>)}</div>)}</div>{actions(() => { setSchedules({ ...schedules, [patient]: scheduleDraft.map(r => [...r]) }); go('caregiver'); setNotice('Schedule saved.'); })}</>}
      {screen === 'stock' && <>{title('Pill stock')}<div className="stock-grid">{medicines.map((m, i) => <div className="stock-item" key={i}><div><h2>{String.fromCharCode(65 + i)} · {m}</h2><p><strong>{stocks[i]}</strong> pills left</p></div><TouchButton secondary label={`Add 10 pills to ${m}`} onClick={() => setStocks(stocks.map((v, j) => i === j ? v + 10 : v))}><Plus /> Add 10</TouchButton></div>)}</div><footer className="screen-actions">{back()}</footer></>}
      {screen === 'missed' && <>{title('Missed doses')}<div className="missed-list"><section><h2>Never dispensed</h2><div className="missed-row"><strong>Robert Chen</strong><span>Yesterday · Night · 8:00 PM</span><span className="state-problem">Not dispensed</span></div></section><section><h2>Dispensed but not taken</h2><div className="missed-row"><strong>Margaret Ellis</strong><span>Today · Morning · 8:00 AM</span><span className="state-problem">Pills still in the cup</span></div></section></div><footer className="screen-actions">{back()}</footer></>}
      {(screen === 'waiting' || screen === 'done') && <>{patientHeader()}<div className="patient-wait"><div className="clock">{formatDoseTime(demoTime).split(' ')[0]} <span>{formatDoseTime(demoTime).split(' ')[1]}</span></div>{screen === 'done' && <p className="taken-heading state-success"><Check /> Morning dose taken</p>}<p className="main-message">{screen === 'waiting' ? `Your morning pills will drop at ${times[0]}.` : `Your next dose is noon at ${times[1]}.`}</p></div><DoseStrip state={screen === 'done' ? 'taken' : dose} times={times} /></>}
      {screen === 'alarm' && <>{patientHeader()}<div className="alarm-banner"><Bell size={30} /><strong>Your pills are ready</strong><span>Morning · {times[0]}</span></div><p className="main-message alarm-message">Your pills are in the cup. Take them, then tap Check my pill cup.</p><TouchButton className="check-cup-button" onClick={checkCup}>Check my pill cup</TouchButton><DoseStrip state="dispensed" times={times} /></>}
      {(screen === 'result' || screen === 'result-full') && <>{title('Pill cup check')}<div className="cup-layout"><img src={cupPhoto.url} alt="Placeholder reference photo of an empty medication cup" width={380} height={285} /><div className="cup-answer"><span className="simulation-label">Simulated AI result</span><h2>{answer === 'empty' ? 'The cup is empty' : 'Pills are still in the cup'}</h2><p>AI answer: {answer === 'empty' ? 'empty' : 'has pills'},<br />Confidence: {answer === 'empty' ? '96%' : '98%'}</p><div className={`result-message ${answer === 'empty' ? 'result-success' : 'result-problem'}`}>{answer === 'empty' ? 'Your morning dose is marked as taken' : 'Not marked as taken yet. Please take your pills, then check again.'}</div></div></div><footer className="result-footer"><p>Demo mode: saved photo. Camera not connected;<br />the AI answer is simulated for this prototype.</p><TouchButton onClick={() => go(dose === 'taken' ? 'done' : 'alarm')}>Done</TouchButton></footer></>}
      {screen === 'notifications' && <>{title('Caregiver notifications', <span className="header-patient">Demo · {formatDoseTime(demoTime)}</span>)}<p className="notification-summary">Alerts appear when a dose is not taken more than 30 minutes after its scheduled time.</p><div className="notification-list" aria-live="polite">{notifications.length === 0 ? <p className="result-message result-success">No overdue doses.</p> : notifications.slice(visibleNotificationPage * 2, visibleNotificationPage * 2 + 2).map(n => <section className="notification-card" key={`${n.name}-${n.slot}`}><h2>{n.name} · {n.slot}</h2><p>Scheduled {formatDoseTime(n.scheduled)} · {n.minutes} minutes overdue</p><p className="state-problem">{n.state === 'dispensed' ? 'Dispensed but not taken' : 'Not dispensed'} · Please check on the patient.</p></section>)}</div><p className="simulation-label">Simulated in-app alerts only. No messages are sent.</p><footer className="notification-footer">{back()}{notifications.length > 2 && <div className="pagination"><TouchButton secondary label="Previous alerts" disabled={visibleNotificationPage === 0} onClick={() => setNotificationPage(visibleNotificationPage - 1)}><ChevronLeft /></TouchButton><span>{visibleNotificationPage + 1} / {Math.ceil(notifications.length / 2)}</span><TouchButton secondary label="Next alerts" disabled={(visibleNotificationPage + 1) * 2 >= notifications.length} onClick={() => setNotificationPage(visibleNotificationPage + 1)}><ChevronRight /></TouchButton></div>}</footer></>}
      {screen === 'times' && <>{title('Dose times')}<div className="time-list">{slots.map((slot, i) => <label key={slot}><strong>{slot}</strong><input aria-label={`${slot} dose time`} type="time" value={timeDraft[i]} onChange={e => setTimeDraft(timeDraft.map((t, j) => i === j ? e.target.value : t))} /></label>)}{notice && <p className="state-problem">{notice}</p>}</div>{actions(() => { if (timeDraft.some(t => !t)) { setNotice('Please choose all three times.'); return; } setTimes(timeDraft.map(formatDoseTime)); setSavedTimes([...timeDraft]); go('caregiver'); setNotice('Dose times saved.'); })}</>}
      {screen === 'medicines' && <>{title('Medicine names')}<div className="medicine-form">{medicineDraft.map((name, i) => <label key={i}>Medicine {String.fromCharCode(65 + i)}<input value={name} maxLength={12} onChange={e => setMedicineDraft(medicineDraft.map((v, j) => j === i ? e.target.value : v))} /></label>)}</div>{notice && <p className="state-problem">{notice}</p>}{actions(() => { if (medicineDraft.some(n => !n.trim())) { setNotice('Please name each medicine.'); return; } setMedicines(medicineDraft.map(n => n.trim())); go('caregiver'); setNotice('Medicine names saved.'); })}</>}
    </section></div>
    <div className="demo-bottom"><span>Clickable demo only · No robot, camera, or live AI connected</span><label>Demo time (today)<input aria-label="Demo time (today)" type="time" value={demoTime} onChange={e => { if (e.target.value) setDemoTime(e.target.value); }} /></label><span>Change demo time to test the 30-minute caregiver alerts.</span>{screen === 'alarm' && <label>Next cup result <select value={checkAnswer} onChange={e => setCheckAnswer(e.target.value)}><option value="empty">Empty cup · taken</option><option value="has_pills">Pills in cup · not taken</option></select></label>}{screen === 'pin' && <span>Demo: any 4–6 digit PIN</span>}</div>
    </>}
  </main>;
}
