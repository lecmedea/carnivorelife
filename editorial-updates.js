'use strict';

function editorialNode(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function formatEditorialDate(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return '';
  const date = new Date(value + 'T00:00:00Z');
  if (Number.isNaN(date.getTime())) return '';
  return new Intl.DateTimeFormat('ru', { dateStyle: 'long', timeZone: 'UTC' }).format(date);
}

async function loadEditorialUpdates() {
  const response = await fetch('editorial-updates.json', { cache: 'no-cache' });
  if (!response.ok) throw new Error('Не удалось открыть материалы');
  return response.json();
}

function editorialCard(item, section) {
  const kind = section.dataset.updates;
  const card = editorialNode('article', '', 'editorial-card update-card');
  const date = formatEditorialDate(item.date);
  if (date) {
    const time = editorialNode('time', date, 'eyebrow');
    time.dateTime = item.date;
    card.append(time);
  }
  card.append(editorialNode('h3', item.title));
  const expandable = kind === 'articles' && !item.url;
  const body = editorialNode(kind === 'reviews' ? 'blockquote' : expandable ? 'details' : 'div');
  if (expandable) body.append(editorialNode('summary', 'Читать статью'));
  for (const paragraph of item.body.split(/\n\s*\n/)) {
    body.append(editorialNode('p', paragraph));
  }
  card.append(body);
  if (typeof item.source === 'string' && item.source) {
    card.append(editorialNode('p', item.source, 'eyebrow'));
  }
  if (kind === 'marathons') {
    const buttons = editorialNode('div', '', 'contact-buttons');
    const maxChat = section.dataset.maxChat === 'true';
    const links = [
      [section.dataset.vk, 'Записаться ВКонтакте', 'button primary'],
      [section.dataset.max, maxChat ? 'Записаться в MAX' : 'Канал в MAX', maxChat ? 'button primary' : 'button'],
    ];
    for (const [href, label, className] of links) {
      const button = editorialNode('a', label, className);
      button.href = href;
      buttons.append(button);
    }
    card.append(buttons);
  }
  if (kind === 'articles' && typeof item.url === 'string' && /^https:\/\//i.test(item.url)) {
    const button = editorialNode('a', 'Открыть статью', 'text-link');
    button.href = item.url;
    card.append(button);
  }
  return card;
}

const editorialSections = document.querySelectorAll('[data-updates]');
if (editorialSections.length) {
  loadEditorialUpdates().then(updates => {
    for (const section of editorialSections) {
      const items = updates[section.dataset.updates];
      if (!Array.isArray(items)) continue;
      const list = section.querySelector('[data-update-items]');
      for (const item of items) {
        if (item && typeof item.title === 'string' && typeof item.body === 'string') {
          list.append(editorialCard(item, section));
        }
      }
      section.hidden = !list.childElementCount;
    }
  }).catch(() => {
    for (const section of editorialSections) section.hidden = true;
  });
}
