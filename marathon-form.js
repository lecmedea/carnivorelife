'use strict';

(async () => {
  const form = document.querySelector('#marathon-form');
  if (!form) return;

  const status = document.querySelector('#marathon-status');
  const error = document.querySelector('#marathon-error');
  const send = document.querySelector('#marathon-send');
  const save = document.querySelector('#marathon-pdf');
  const delivery = document.querySelector('#marathon-delivery');
  const next = document.querySelector('#marathon-next');
  const download = document.querySelector('#marathon-download');
  const chat = document.querySelector('#marathon-chat');
  const shareOption = document.querySelector('#marathon-share-option');
  const share = document.querySelector('#marathon-share');
  const jsPDF = window.jspdf?.jsPDF;

  let file;
  let objectUrl;
  let fontBase64;

  function clearPdf() {
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    objectUrl = undefined;
    file = undefined;
    delivery.hidden = true;
    download.removeAttribute('href');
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

  function downloadApplication(openChat) {
    error.textContent = '';
    if (!form.reportValidity()) return;

    try {
      if (!file) {
        const date = new Date().toLocaleDateString('ru-RU');
        const bytes = createMarathonPdf(jsPDF, fontBase64, readApplication(), date);
        file = new File([bytes], 'anketa-marafona.pdf', { type: 'application/pdf' });
        objectUrl = URL.createObjectURL(file);
        download.href = objectUrl;
      }

      shareOption.hidden = !(navigator.share && navigator.canShare?.({ files: [file] }));
      delivery.hidden = false;
      next.textContent = 'PDF готов. Прикрепите файл из загрузок в личном чате Алёны и нажмите «Отправить».';
      download.click();
      if (openChat) chat.click();
    } catch {
      error.textContent = 'Не удалось создать PDF. Ответы остались в анкете. Попробуйте ещё раз.';
    }
  }

  form.addEventListener('submit', event => {
    event.preventDefault();
    if (!send.disabled) downloadApplication(true);
  });
  save.addEventListener('click', () => downloadApplication(false));
  form.addEventListener('input', clearPdf);
  window.addEventListener('pagehide', () => {
    form.reset();
    clearPdf();
  });

  share.addEventListener('click', async () => {
    if (!file) return;
    error.textContent = '';
    try {
      await navigator.share({ files: [file] });
    } catch (failure) {
      if (failure.name !== 'AbortError') {
        next.textContent = 'Откройте личный чат Алёны и прикрепите PDF из загрузок.';
      }
    }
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
    send.disabled = false;
    save.disabled = false;
    status.textContent = 'Кнопка «Отправить Алёне в MAX» скачает PDF и откроет её личный чат. Прикрепите файл в чате и отправьте сообщение.';
  } catch {
    status.textContent = 'Не удалось подготовить PDF. Обновите страницу и попробуйте снова.';
  }
})();
