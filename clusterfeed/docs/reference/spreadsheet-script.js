const QUICK_LOG = 'Quick Log';
const CONTROL_COLUMN = 2;
const RUNNING_COLUMN = 3;
const STATUS_COLUMN = 3;
const STATE_COLUMN = 5;
const SESSION_LIMIT_CELL = 'B10';
const DEFAULT_SESSION_LIMIT_MINUTES = 90;
const RESUME_LIMIT_MINUTES = 30;
const LOCK_TIMEOUT_MS = 20000;
const PASS_COUNT = 3;
const PASS_DELAY_MS = 1200;
const LAST_CONTROL_ROW = 32;
const LATE_ENTRY_LIMIT_DAYS = 0.5;
const MINUTES_PER_DAY = 1440;
const UNIX_EPOCH_SERIAL = 25569;
const MS_PER_DAY = 86400000;

const ROW = {
  lastSaved: 4,
  undo: 5,
  loggedBy: 6,
  bottleTimer: 9,
  bottleStart: 10,
  bottleAmount: 11,
  bottleMilk: 12,
  saveBottle: 13,
  leftBreast: 16,
  rightBreast: 17,
  saveFeed: 18,
  leftPump: 21,
  rightPump: 22,
  pumpStart: 23,
  leftAmount: 24,
  rightAmount: 25,
  savePumping: 26,
  diaperStart: 29,
  diaperContents: 30,
  stoolColor: 31,
  saveDiaper: 32,
};

const BREAST_TIMERS = [ROW.leftBreast, ROW.rightBreast];
const BOTTLE_TIMERS = [ROW.bottleTimer];
const PUMP_TIMERS = [ROW.leftPump, ROW.rightPump];

const ENTRY_WIDTH = { Feeds: 10, Pumping: 8, Diapers: 6 };

const SECTIONS = [
  { saveRow: ROW.saveFeed, timers: BREAST_TIMERS, inputs: [], save: saveFeed },
  {
    saveRow: ROW.saveBottle,
    timers: BOTTLE_TIMERS,
    inputs: [ROW.bottleStart, ROW.bottleAmount],
    save: saveBottle,
  },
  {
    saveRow: ROW.savePumping,
    timers: PUMP_TIMERS,
    inputs: [ROW.pumpStart, ROW.leftAmount, ROW.rightAmount],
    save: savePumping,
  },
  {
    saveRow: ROW.saveDiaper,
    timers: [],
    inputs: [ROW.diaperStart, ROW.diaperContents, ROW.stoolColor],
    save: saveDiaper,
  },
];

// Google Sheets runs this function after an edit, including edits in the phone app.
function onEdit(event) {
  const range = event?.range;
  const sheet = range?.getSheet();
  const isControl = sheet?.getName() === QUICK_LOG && range.getColumn() === CONTROL_COLUMN;
  if (isControl) handleTap(sheet, range.getRow());
}

// Google skips this trigger during fast taps, so each run checks every checkbox several times.
function handleTap(sheet, tappedRow) {
  const tappedAt = currentSerial();
  runLocked(() => {
    clearOldStatus(sheet, tappedRow);
    processControls(sheet, tappedAt, tappedRow);
  });
  for (let pass = 1; pass < PASS_COUNT; pass += 1) {
    Utilities.sleep(PASS_DELAY_MS);
    runLocked(() => processControls(sheet, currentSerial()));
  }
}

// The lock makes taps wait for each other, so a late tap cannot undo a finished save.
function runLocked(action) {
  const lock = LockService.getDocumentLock();
  lock.waitLock(LOCK_TIMEOUT_MS);
  try {
    SpreadsheetApp.flush();
    action();
    SpreadsheetApp.flush();
  } finally {
    lock.releaseLock();
  }
}

function processControls(sheet, now, tappedRow) {
  const controls = sheet.getRange(1, CONTROL_COLUMN, LAST_CONTROL_ROW, 2).getValues();
  const isTicked = (row) => controls[row - 1][0] === true;
  const isRunning = (row) => controls[row - 1][1] !== '';

  if (isTicked(ROW.undo)) undoLastSave(sheet);

  SECTIONS.forEach((section) => {
    section.timers
      .filter((row) => isTicked(row) !== isRunning(row))
      .forEach((row) => toggleTimer(sheet, section, row, now));

    if (isTicked(section.saveRow)) {
      runSave(sheet, section, now);
      return;
    }
    if (section.saveRow === tappedRow) runRepeatedSave(sheet, section, now);
  });
}

function runSave(sheet, section, now) {
  const result = section.save(sheet, now);
  showResult(sheet, section, result);
  setControl(sheet, section.saveRow, false);
}

// A second tap unticks Save. It still means "save" when the entry is waiting.
function runRepeatedSave(sheet, section, now) {
  const result = section.save(sheet, now);
  if (result.saved) showResult(sheet, section, result);
}

function showResult(sheet, section, { status, summary, saved }) {
  setStatus(sheet, section.saveRow, status);
  if (saved === undefined) return;

  setControl(sheet, ROW.lastSaved, summary);
  setStatus(sheet, ROW.undo, '');
  writeUndoRecord(sheet, saved);
}

function undoLastSave(sheet) {
  setControl(sheet, ROW.undo, false);
  const [[tabName, row, contents]] = undoRecordRange(sheet).getValues();
  if (tabName === '') {
    setStatus(sheet, ROW.undo, 'Nothing to undo');
    return;
  }

  const entryRange = SpreadsheetApp.getActive().getSheetByName(tabName)
    .getRange(row, 1, 1, ENTRY_WIDTH[tabName]);
  if (describeEntry(entryRange) !== contents) {
    setStatus(sheet, ROW.undo, `Edited since: see ${tabName}`);
    return;
  }

  entryRange.clearContent();
  writeUndoRecord(sheet, ['', '', '']);
  SECTIONS.forEach(({ saveRow }) => setStatus(sheet, saveRow, ''));
  setStatus(sheet, ROW.undo, 'Removed');
  setControl(sheet, ROW.lastSaved, readControl(sheet, ROW.lastSaved).replace('Saved', 'Removed'));
}

function undoRecordRange(sheet) {
  return sheet.getRange(ROW.undo, STATE_COLUMN, 1, 3);
}

function writeUndoRecord(sheet, record) {
  undoRecordRange(sheet).setValues([record]);
}

// The displayed text shows whether somebody changed the entry after the save.
function describeEntry(entryRange) {
  return entryRange.getDisplayValues()[0].join(' | ');
}

// An empty input was already saved, so its confirmation must stay visible.
function clearOldStatus(sheet, tappedRow) {
  const section = SECTIONS.find(({ inputs }) => inputs.includes(tappedRow));
  const isWaiting = section !== undefined && readControl(sheet, tappedRow) !== '';
  if (isWaiting) setStatus(sheet, section.saveRow, '');
}

function saveFeed(sheet, now) {
  const left = readTimer(sheet, ROW.leftBreast, now);
  const right = readTimer(sheet, ROW.rightBreast, now);
  const session = buildSession([left, right], now);
  if (session.isTimed === false) return { status: 'Start a timer first' };

  const saved = appendEntry('Feeds', [
    dayOf(session.start), timeOf(session.start), session.endTime, 'Breast',
    trustedMinutes(left, session), trustedMinutes(right, session), '', '',
    readControl(sheet, ROW.loggedBy), '',
  ]);
  clearTimers(sheet, BREAST_TIMERS);
  return describeSave(session, 'breastfeed', saved);
}

function saveBottle(sheet, now) {
  const amount = readControl(sheet, ROW.bottleAmount);
  if (amount === '') return { status: 'Enter the amount first' };

  const typedStart = readTypedStart(sheet, ROW.bottleStart, now);
  if (typedStart.problem) return { status: typedStart.problem };

  const session = buildSession([readTimer(sheet, ROW.bottleTimer, now)], now, typedStart.start);
  const saved = appendEntry('Feeds', [
    dayOf(session.start), timeOf(session.start), session.endTime, 'Bottle', '', '', amount,
    readControl(sheet, ROW.bottleMilk), readControl(sheet, ROW.loggedBy), '',
  ]);
  clearTimers(sheet, BOTTLE_TIMERS);
  clearControls(sheet, [ROW.bottleStart, ROW.bottleAmount]);
  return describeSave(session, `bottle, ${amount} ml`, saved);
}

function savePumping(sheet, now) {
  const left = readTimer(sheet, ROW.leftPump, now);
  const right = readTimer(sheet, ROW.rightPump, now);
  const leftAmount = readControl(sheet, ROW.leftAmount);
  const rightAmount = readControl(sheet, ROW.rightAmount);
  const usedLeft = left.isUsed || leftAmount !== '';
  const usedRight = right.isUsed || rightAmount !== '';
  const side = pumpSide(usedLeft, usedRight);
  if (side === '') return { status: 'Enter an amount first' };

  const typedStart = readTypedStart(sheet, ROW.pumpStart, now);
  if (typedStart.problem) return { status: typedStart.problem };

  const session = buildSession([left, right], now, typedStart.start);
  const saved = appendEntry('Pumping', [
    dayOf(session.start), timeOf(session.start), session.endTime, side, leftAmount, rightAmount,
    readControl(sheet, ROW.loggedBy), '',
  ]);
  clearTimers(sheet, PUMP_TIMERS);
  clearControls(sheet, [ROW.pumpStart, ROW.leftAmount, ROW.rightAmount]);
  return describeSave(session, `pumping, ${Number(leftAmount) + Number(rightAmount)} ml`, saved);
}

function saveDiaper(sheet, now) {
  const contents = readControl(sheet, ROW.diaperContents);
  if (contents === '') return { status: 'Choose contents first' };

  const typedStart = readTypedStart(sheet, ROW.diaperStart, now);
  if (typedStart.problem) return { status: typedStart.problem };

  const { start = now } = typedStart;
  const saved = appendEntry('Diapers', [
    dayOf(start), timeOf(start), contents, readControl(sheet, ROW.stoolColor),
    readControl(sheet, ROW.loggedBy), '',
  ]);
  clearControls(sheet, [ROW.diaperStart, ROW.diaperContents, ROW.stoolColor]);
  return describeSave({ start, endTime: '' }, `diaper, ${contents.toLowerCase()}`, saved);
}

// A typed time belongs to today, or to yesterday when it has not happened yet today.
function readTypedStart(sheet, row, now) {
  const text = sheet.getRange(row, CONTROL_COLUMN).getDisplayValue().trim();
  if (text === '') return {};

  const minutes = parseClock(text);
  if (minutes === null) return { problem: 'Use a time like 3:10 PM' };

  const today = dayOf(now) + minutes / MINUTES_PER_DAY;
  const start = today <= now ? today : today - 1;
  return now - start > LATE_ENTRY_LIMIT_DAYS ? { problem: 'Check the start time' } : { start };
}

// A timer that ran past the limit was forgotten, so its end time is unknown.
function buildSession(timers, now, typedStart) {
  const used = timers.filter((timer) => timer.isUsed);
  if (used.length === 0) {
    return { isTimed: false, isTooLong: false, start: typedStart ?? now, endTime: '' };
  }

  const start = typedStart ?? Math.min(...used.map((timer) => timer.start));
  const end = Math.max(start, ...used.map((timer) => timer.end));
  const isTooLong = (end - start) * MINUTES_PER_DAY > readSessionLimit();
  return { isTimed: true, isTooLong, start, endTime: isTooLong ? '' : timeOf(end) };
}

function trustedMinutes(timer, session) {
  const isForgotten = session.isTooLong && timer.isRunning;
  return isForgotten ? '' : timer.minutes;
}

function describeSave(session, label, saved) {
  const start = formatTime(timeOf(session.start));
  const period = session.endTime === '' ? start : formatPeriod(start, formatTime(session.endTime));
  return {
    status: session.isTooLong ? `Check times: ${start}` : `Saved ${period}`,
    summary: `Saved ${label} (${period})`,
    saved,
  };
}

function readSessionLimit() {
  const settings = SpreadsheetApp.getActive().getSheetByName('Settings');
  return Number(settings.getRange(SESSION_LIMIT_CELL).getValue()) || DEFAULT_SESSION_LIMIT_MINUTES;
}

function pumpSide(usedLeft, usedRight) {
  if (usedLeft && usedRight) return 'Both';
  if (usedLeft) return 'Left';
  return usedRight ? 'Right' : '';
}

// The checkbox itself, not the tap, decides the state, because taps can arrive out of order.
function toggleTimer(sheet, section, row, now) {
  const isTicked = readControl(sheet, row) === true;
  if (isTicked === readTimer(sheet, row, now).isRunning) return;

  if (isTicked) {
    startTimer(sheet, section, row, now);
    return;
  }
  const { start, exactMinutes } = readTimer(sheet, row, now);
  writeTimer(sheet, row, '', [start, exactMinutes, Math.max(start, now)]);
}

function startTimer(sheet, section, row, now) {
  const expiredRows = section.timers.filter((timerRow) => (
    isExpired(readTimer(sheet, timerRow, now), now)
  ));
  expiredRows.forEach((expiredRow) => writeTimer(sheet, expiredRow, '', ['', '', '']));
  setStatus(sheet, section.saveRow, expiredRows.length > 0 ? 'Old timer discarded' : '');

  const timer = readTimer(sheet, row, now);
  writeTimer(sheet, row, now, [timer.isUsed ? timer.start : now, timer.exactMinutes, '']);
}

function isExpired(timer, now) {
  const isPaused = timer.isUsed && timer.isRunning === false;
  return isPaused && (now - timer.end) * MINUTES_PER_DAY > RESUME_LIMIT_MINUTES;
}

function readTimer(sheet, row, now) {
  const [values] = sheet.getRange(row, RUNNING_COLUMN, 1, 5).getValues();
  const [typedSince, , firstStart, pausedMinutes, lastStop] = values.map(toSerial);
  const runningSince = resolveTime(typedSince, now);
  const isRunning = runningSince !== '';
  const start = earliestStart(firstStart, runningSince);
  const isUsed = start !== '';
  const runningMinutes = isRunning ? Math.max(0, now - runningSince) * MINUTES_PER_DAY : 0;
  const exactMinutes = Number(pausedMinutes) + runningMinutes;
  return {
    isRunning,
    isUsed,
    start,
    end: isRunning ? now : lastStop,
    exactMinutes,
    minutes: isUsed ? Math.max(1, Math.round(exactMinutes)) : '',
  };
}

// A person can correct "Since" by typing a time, which arrives without a date.
function resolveTime(value, now) {
  if (value === '' || value >= 1) return value;

  const today = dayOf(now) + value;
  return today <= now ? today : today - 1;
}

function earliestStart(firstStart, runningSince) {
  const starts = [firstStart, runningSince].filter((start) => start !== '');
  return starts.length === 0 ? '' : Math.min(...starts);
}

function writeTimer(sheet, row, runningSince, state) {
  sheet.getRange(row, RUNNING_COLUMN).setValue(runningSince);
  sheet.getRange(row, STATE_COLUMN, 1, 3).setValues([state]);
}

function clearTimers(sheet, rows) {
  rows.forEach((row) => {
    setControl(sheet, row, false);
    writeTimer(sheet, row, '', ['', '', '']);
  });
}

function readControl(sheet, row) {
  return sheet.getRange(row, CONTROL_COLUMN).getValue();
}

function setControl(sheet, row, value) {
  sheet.getRange(row, CONTROL_COLUMN).setValue(value);
}

function clearControls(sheet, rows) {
  rows.forEach((row) => setControl(sheet, row, ''));
}

function setStatus(sheet, saveRow, status) {
  sheet.getRange(saveRow, STATUS_COLUMN).setValue(status);
}

function appendEntry(tabName, entry) {
  const sheet = SpreadsheetApp.getActive().getSheetByName(tabName);
  const dates = sheet.getRange(1, 1, sheet.getMaxRows(), 1).getValues();
  const lastFilledRow = dates.findLastIndex(([date]) => date !== '') + 1;
  if (lastFilledRow === sheet.getMaxRows()) sheet.insertRowAfter(lastFilledRow);
  const entryRange = sheet.getRange(lastFilledRow + 1, 1, 1, entry.length);
  entryRange.setValues([entry]);
  return [tabName, lastFilledRow + 1, describeEntry(entryRange)];
}

// Accepts 3:10 PM as well as 15:10 and returns minutes since midnight.
function parseClock(text) {
  const match = /^(\d{1,2}):(\d{2})(?:\s*([ap])m)?$/i.exec(text);
  if (match === null) return null;

  const [, hourText, minuteText, half] = match;
  const isPm = half?.toLowerCase() === 'p';
  const hour = half ? (Number(hourText) % 12) + (isPm ? 12 : 0) : Number(hourText);
  return hour * 60 + Number(minuteText);
}

function currentSerial() {
  return toSerial(new Date());
}

// Sheets stores a date as days since 1899-12-30 in the time zone of the spreadsheet.
function toSerial(value) {
  if (value instanceof Date) {
    const zone = SpreadsheetApp.getActive().getSpreadsheetTimeZone();
    const [year, month, day, hour, minute, second] = Utilities
      .formatDate(value, zone, 'yyyy,MM,dd,HH,mm,ss')
      .split(',')
      .map(Number);
    return Date.UTC(year, month - 1, day, hour, minute, second) / MS_PER_DAY + UNIX_EPOCH_SERIAL;
  }
  return value;
}

function dayOf(serial) {
  return Math.floor(serial);
}

function timeOf(serial) {
  return Math.floor((serial - Math.floor(serial)) * MINUTES_PER_DAY + 0.001) / MINUTES_PER_DAY;
}

function formatTime(time) {
  const totalMinutes = Math.round(time * MINUTES_PER_DAY);
  const hour = Math.floor(totalMinutes / 60) % 24;
  const minute = String(totalMinutes % 60).padStart(2, '0');
  return `${hour % 12 || 12}:${minute} ${hour < 12 ? 'AM' : 'PM'}`;
}

// Names AM or PM once when both times share it, because the status cell is narrow.
function formatPeriod(start, end) {
  const [startClock, startHalf] = start.split(' ');
  const [, endHalf] = end.split(' ');
  return startHalf === endHalf ? `${startClock}–${end}` : `${start}–${end}`;
}
