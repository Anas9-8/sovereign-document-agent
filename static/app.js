// Small page for the local document agent. All texts are inserted as text, never as HTML.
const $ = (s) => document.querySelector(s);
let lang = 'de';
const t = (de, en) => (lang === 'de' ? de : en);
const add = (parent, tag, text, cls) => { const e = document.createElement(tag); e.textContent = text; if (cls) e.className = cls; parent.append(e); return e; };

function translate() {
  document.documentElement.lang = lang;
  document.querySelectorAll('[data-de]').forEach((e) => { e.textContent = e.dataset[lang]; });
  $('#lang').textContent = t('English', 'Deutsch');
}

function explain(status, detail) {
  if (status === 503) return t('Das Sprachmodell antwortet nicht. Starten Sie Ollama und versuchen Sie es noch einmal.', 'The language model does not answer. Start Ollama and try again.');
  if (status === 409) return t('Eine Datei mit diesem Namen gibt es schon.', 'A file with this name already exists.');
  if (status === 413) return t('Die Datei ist zu groß.', 'The file is too large.');
  if (status === 0) return t('Der Server ist nicht erreichbar. Läuft er noch?', 'The server cannot be reached. Is it still running?');
  if (status === 422) return t('Das konnte nicht gelesen werden. Ist die Frage leer oder die Datei beschädigt?', 'This could not be read. Is the question empty or the file damaged?');
  return typeof detail === 'string' ? detail : t('Das hat nicht geklappt.', 'That did not work.');
}

async function call(path, options) {
  let response;
  try { response = await fetch(path, options); } catch { throw new Error(explain(0)); }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(explain(response.status, body.detail));
  return body;
}

async function loadDocuments() {
  const list = $('#docs');
  try {
    const { documents } = await call('/documents');
    list.replaceChildren();
    if (!documents.length) add(list, 'li', t('Noch keine Dokumente. Fügen Sie unten eine Datei hinzu.', 'No documents yet. Add a file below.'));
    documents.forEach((d) => add(list, 'li', d.filename));
  } catch (e) { list.replaceChildren(); add(list, 'li', e.message, 'error'); }
}

// One request at a time: the button stays off until the answer is there
async function busy(form, work) {
  const button = form.querySelector('button');
  if (button.disabled) return;
  button.disabled = true;
  try { await work(); } finally { button.disabled = false; }
}

$('#ask').addEventListener('submit', (event) => {
  event.preventDefault();
  busy(event.target, async () => {
    const box = $('#answer'); box.replaceChildren();
    add(box, 'p', t('Das Modell liest und antwortet. Ohne Grafikkarte dauert das oft über eine Minute.', 'The model is reading and answering. Without a graphics card this often takes more than a minute.'));
    try {
      const r = await call('/query', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: $('#q').value }) });
      box.replaceChildren(); add(box, 'p', r.answer, 'say');
      if (r.excerpts.length) add(box, 'h3', t('Diese Textstellen hat das Modell bekommen', 'The model was given these passages'));
      r.excerpts.forEach((x) => { add(box, 'b', x.source); add(box, 'pre', x.text); });
    } catch (e) { box.replaceChildren(); add(box, 'p', e.message, 'error'); }
  });
});

$('#upload').addEventListener('submit', (event) => {
  event.preventDefault();
  busy(event.target, async () => {
    const message = $('#upmsg'); message.textContent = t('Datei wird gelesen …', 'Reading the file …');
    const data = new FormData(); data.append('file', $('#file').files[0]);
    try { const r = await call('/upload', { method: 'POST', body: data }); message.textContent = r.status === 'success' ? t(`„${r.filename}“ ist bereit.`, `“${r.filename}” is ready.`) : (r.message ?? t('Die Datei enthält keinen lesbaren Text.', 'The file has no readable text.')); event.target.reset(); await loadDocuments(); } catch (e) { message.textContent = e.message; }
  });
});

$('#lang').addEventListener('click', () => { lang = lang === 'de' ? 'en' : 'de'; translate(); loadDocuments(); });
translate(); loadDocuments();
