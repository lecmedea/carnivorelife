'use strict';

(async () => {
  const form = document.querySelector('#marathon-form');
  if (!form) return;

  const status = document.querySelector('#marathon-status');
  const error = document.querySelector('#marathon-error');
  const save = document.querySelector('#marathon-pdf');
  const download = document.querySelector('#marathon-download');
  const jsPDF = window.jspdf?.jsPDF;

  let objectUrl;
  let fontBase64;

  function clearPdf() {
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    objectUrl = undefined;
    download.removeAttribute('href');
    status.hidden = true;
  }

  function readApplication() {
    return [...form.querySelectorAll('fieldset')].map(section => ({
      title: section.querySelector('legend').textContent.replace(/^\s*\d+\s*/, ''),
      fields: [...section.querySelectorAll('.marathon-field')].map(field => ({
        label: field.querySelector('label').textContent.replace(/\s*\*\s*$/, '').trim(),
        answer: field.querySelector('input, select, textarea').value.trim(),
      })),
    }));
  }

  form.addEventListener('submit', event => {
    event.preventDefault();
    if (save.disabled) return;

    error.textContent = '';
    try {
      if (!objectUrl) {
        const now = new Date();
        const bytes = createMarathonPdf(jsPDF, fontBase64, readApplication(), now.toLocaleDateString('ru-RU'));
        const stamp = now.toISOString().slice(0, 19).replace('T', '-').replace(/:/g, '');
        download.download = 'anketa-marafona-' + stamp + '.pdf';
        objectUrl = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
        download.href = objectUrl;
      }

      download.click();
      status.hidden = false;
      status.textContent = 'PDF готов. Проверьте папку «Загрузки».';
    } catch {
      error.textContent = 'Не удалось создать PDF. Ответы остались в анкете. Попробуйте ещё раз.';
    }
  });

  form.addEventListener('input', clearPdf);
  window.addEventListener('pagehide', () => {
    form.reset();
    clearPdf();
  });

  try {
    if (!jsPDF || typeof createMarathonPdf !== 'function') throw new Error('PDF library unavailable');
    const response = await fetch('assets/marathon-pdf/Carlito-Regular.ttf');
    if (!response.ok) throw new Error('PDF font unavailable');
    const bytes = new Uint8Array(await response.arrayBuffer());
    let binary = '';
    for (let offset = 0; offset < bytes.length; offset += 8192) {
      binary += String.fromCharCode(...bytes.subarray(offset, offset + 8192));
    }
    fontBase64 = btoa(binary);
    save.disabled = false;
  } catch {
    error.textContent = 'Не удалось подготовить PDF. Обновите страницу и попробуйте снова.';
  }
})();
