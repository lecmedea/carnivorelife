'use strict';

(async () => {
  const form = document.querySelector('#editor-form');
  const [kind, item, title, body, date, source, url] =
    ["kind", "item", "title", "body", "date", "source", "url"].map(name => form.elements.namedItem(name));
  const copy = document.querySelector('#editor-copy');
  const remove = document.querySelector('#editor-remove');
  const status = document.querySelector('#editor-status');
  const publish = document.querySelector('#editor-publish');
  const output = document.querySelector('#editor-output');

  let updates;
  try {
    updates = await loadEditorialUpdates();
    if (!['reviews', 'articles', 'marathons'].every(key => Array.isArray(updates[key]))) {
      throw new Error('Некорректный файл');
    }
  } catch {
    status.textContent = 'Не удалось загрузить опубликованные материалы. Обновите страницу перед редактированием.';
    return;
  }

  function refreshItems(selected = '') {
    item.replaceChildren(new Option('Добавить новую', ''));
    updates[kind.value].forEach((entry, index) => item.add(new Option(entry.title, String(index))));
    item.value = selected;
    loadItem();
  }

  function loadItem() {
    const existing = updates[kind.value][item.value];
    for (const field of [title, body, date, source, url]) field.value = existing?.[field.name] || '';
    form.querySelectorAll('[data-kind]').forEach(row => {
      row.hidden = row.dataset.kind !== kind.value;
      row.querySelector('input').disabled = row.hidden;
    });
    remove.hidden = !existing;
  }

  async function prepare() {
    output.value = JSON.stringify(updates, null, 2) + '\n';
    publish.hidden = false;
    try {
      await navigator.clipboard.writeText(output.value);
      status.textContent = 'Текст скопирован. Откройте GitHub и сохраните его, чтобы опубликовать изменения.';
    } catch {
      status.textContent = 'Готовый текст доступен в блоке для ручного копирования.';
    }
  }

  kind.addEventListener('change', () => refreshItems());
  item.addEventListener('change', loadItem);
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const entry = { title: title.value.trim(), body: body.value.trim() };
    if (!entry.title || !entry.body) {
      status.textContent = 'Введите заголовок и текст.';
      return;
    }
    if (kind.value === 'marathons' && date.value) entry.date = date.value;
    if (kind.value === 'reviews' && source.value.trim()) entry.source = source.value.trim();
    if (kind.value === 'articles' && url.value.trim()) {
      if (!/^https:\/\//i.test(url.value.trim())) {
        status.textContent = 'Добавьте ссылку, которая начинается с https://.';
        return;
      }
      entry.url = url.value.trim();
    }
    const index = item.value;
    if (index === '') updates[kind.value].unshift(entry);
    else updates[kind.value][Number(index)] = entry;
    refreshItems(index === '' ? '0' : index);
    await prepare();
  });
  remove.addEventListener('click', async () => {
    if (item.value === '') return;
    updates[kind.value].splice(Number(item.value), 1);
    refreshItems();
    await prepare();
  });
  refreshItems();
  copy.disabled = false;
  status.textContent = '';
})();
