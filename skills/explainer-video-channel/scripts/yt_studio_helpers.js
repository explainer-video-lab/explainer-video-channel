// Helpers for the YouTube Studio upload dialog. Paste into the page with a JavaScript tool once the
// upload dialog is open (or store in localStorage.__h and run eval(localStorage.__h) after reloads).
// Studio's DOM changes over time: if a helper fails, fall back to clicking and typing, then fix it here.
//
//   __fill(title, description)            -> [title, description] as the dialog now shows them
//   await __lang("English")               -> sets "Video language" to the option whose label matches exactly
//   await __time("21:30")                 -> types the schedule time (Visibility step, after "Schedule" is expanded)
//   await __prep(title, desc, "English")  -> __fill + "No, it's not made for kids" + Show more + language
//                                            + "Altered content: No". Use only when those answers are true.

window.__fill = (title, desc) => {
  const boxes = [...document.querySelectorAll('ytcp-uploads-dialog #textbox')];
  const set = (el, t) => { el.focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, t); el.blur(); };
  set(boxes[0], title);
  set(boxes[1], desc);
  return boxes.map(b => b.innerText);
};

window.__lang = async (label) => {
  document.querySelector('ytcp-uploads-dialog #language-input ytcp-text-dropdown-trigger, ytcp-uploads-dialog #language-input #trigger')?.click();
  await new Promise(r => setTimeout(r, 800));
  const opt = [...document.querySelectorAll('tp-yt-paper-item, ytcp-text-menu tp-yt-paper-item, [role=option]')]
    .find(e => e.innerText.trim() === label && e.offsetParent);
  if (opt) opt.click();
  await new Promise(r => setTimeout(r, 500));
  return document.querySelector('ytcp-uploads-dialog #language-input')?.innerText.replace(/\s+/g, ' ');
};

window.__time = async (hhmm) => {
  const inp = [...document.querySelectorAll('ytcp-uploads-dialog input')].find(i => /^\d{1,2}:\d{2}(\s?[AP]M)?$/i.test(i.value));
  if (!inp) return 'time input not found: expand "Schedule" first';
  inp.focus();
  inp.value = hhmm;
  inp.dispatchEvent(new Event('input', { bubbles: true }));
  inp.dispatchEvent(new Event('change', { bubbles: true }));
  inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', keyCode: 13, bubbles: true }));
  inp.blur();
  await new Promise(r => setTimeout(r, 700));
  const box = document.querySelector('ytcp-uploads-dialog #schedule-section, ytcp-uploads-dialog ytcp-video-visibility-select');
  return box ? box.innerText.replace(/\s+/g, ' ').slice(0, 160) : inp.value;
};

window.__prep = async (title, desc, langLabel) => {
  const res = __fill(title, desc);
  document.querySelector('ytcp-uploads-dialog tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]')?.click();
  document.querySelector('ytcp-uploads-dialog #toggle-button')?.click();
  await new Promise(r => setTimeout(r, 800));
  const lang = langLabel ? await __lang(langLabel) : '(language not set)';
  document.querySelector('ytcp-uploads-dialog tp-yt-paper-radio-button[name="VIDEO_HAS_ALTERED_CONTENT_NO"]')?.click();
  await new Promise(r => setTimeout(r, 400));
  const checked = [...document.querySelectorAll('ytcp-uploads-dialog tp-yt-paper-radio-button')]
    .filter(e => e.getAttribute('aria-checked') === 'true').map(e => e.getAttribute('name')).join(',');
  return [res[0], res[1].slice(0, 80), lang, checked];
};
