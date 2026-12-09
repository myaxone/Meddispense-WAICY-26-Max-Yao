import { describe, expect, test } from 'bun:test';
import { adjustCount, validPin, validatePerson, requiresPin, overdueDose, cupResult, initialTimes, initialMedicines } from './meddispense';
describe('touchscreen prototype rules', () => {
  test('pill counts stay between 0 and 3', () => {
    expect(adjustCount(0, -1)).toBe(0); expect(adjustCount(3, 1)).toBe(3);
    expect(adjustCount(1, 1)).toBe(2); expect(adjustCount(2, -1)).toBe(1);
  });
  test('PIN accepts 4 to 6 digits only', () => {
    expect(validPin('1234')).toBe(true); expect(validPin('123456')).toBe(true);
    expect(validPin('123')).toBe(false); expect(validPin('1234567')).toBe(false); expect(validPin('abcd')).toBe(false);
  });
  test('PIN confirmation must match', () => {
    expect(validatePerson('Alex', '1234', '4321')).not.toBe(''); expect(validatePerson('Alex', '1234', '1234')).toBe('');
  });
  test('patients require only a name, never a PIN', () => {
    expect(requiresPin('Patient')).toBe(false);
    expect(validatePerson('Alex', '', '', 'Patient')).toBe('');
    expect(validatePerson('', '', '', 'Patient')).toBe('Please enter a full name.');
  });
  test('caregivers still require a PIN', () => {
    expect(requiresPin('Caregiver')).toBe(true);
    expect(validatePerson('Alex', '', '', 'Caregiver')).not.toBe('');
  });
  test('alerts start only past 30 minutes from the original scheduled time', () => {
    expect(overdueDose('dispensed', '08:00', '07:59')).toBe(false);
    expect(overdueDose('dispensed', '08:00', '08:29')).toBe(false);
    expect(overdueDose('dispensed', '08:00', '08:30')).toBe(false);
    expect(overdueDose('dispensed', '08:00', '08:31')).toBe(true);
    expect(overdueDose('not-dispensed', '20:00', '20:31')).toBe(true);
  });
  test('taken doses never generate overdue alerts', () => {
    expect(overdueDose('taken', '08:00', '08:31')).toBe(false);
    expect(overdueDose('taken', '08:00', '23:59')).toBe(false);
  });
  test('empty cup marks a dispensed dose taken', () => { expect(cupResult('dispensed', 'empty')).toBe('taken'); });
  test('pills still in cup leave dose dispensed but not taken', () => { expect(cupResult('dispensed', 'has_pills')).toBe('dispensed'); });
  test('not-dispensed dose cannot be marked taken', () => { expect(cupResult('not-dispensed', 'empty')).toBe('not-dispensed'); });
  test('three requested dose times and six medicines', () => { expect(initialTimes).toEqual(['8:00 AM', '12:00 PM', '8:00 PM']); expect(initialMedicines.length).toBe(6); });
});
