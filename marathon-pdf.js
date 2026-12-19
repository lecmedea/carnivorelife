'use strict';

function createMarathonPdf(jsPDF, fontBase64, sections, date) {
  const doc = new jsPDF({ format: 'a4', unit: 'mm', compress: true, putOnlyUsedFonts: true });
  doc.addFileToVFS('Carlito-Regular.ttf', fontBase64);
  doc.addFont('Carlito-Regular.ttf', 'Carlito', 'normal');
  doc.setFont('Carlito');
  doc.setProperties({ title: 'Анкета марафона', creator: 'Дневник Хищницы' });

  const margin = 18;
  const width = doc.internal.pageSize.getWidth() - 2 * margin;
  const bottom = doc.internal.pageSize.getHeight() - margin - 7;
  let y = margin;

  function reserve(height) {
    if (y + height > bottom) {
      doc.addPage();
      y = margin;
    }
  }

  function write(lines, gap) {
    for (const line of lines) {
      reserve(gap);
      if (line) doc.text(line, margin, y);
      y += gap;
    }
  }

  doc.setTextColor('#8c152c');
  doc.setFontSize(25);
  write(['Анкета марафона'], 11);
  doc.setTextColor('#554b47');
  doc.setFontSize(11);
  write(['Дневник Хищницы · ' + date], 7);

  for (const section of sections) {
    y += 4;
    doc.setTextColor('#8c152c');
    doc.setFontSize(15);
    const heading = doc.splitTextToSize(section.title, width);
    reserve(heading.length * 7 + 12);
    write(heading, 7);

    for (const { label, answer } of section.fields) {
      doc.setTextColor('#554b47');
      doc.setFontSize(10);
      const question = doc.splitTextToSize(label, width);
      reserve(question.length * 4.5 + 5);
      write(question, 4.5);

      doc.setTextColor('#242020');
      doc.setFontSize(12);
      write(doc.splitTextToSize(answer || '—', width), 5.5);
      y += 3;
    }
  }

  y += 3;
  doc.setTextColor('#554b47');
  doc.setFontSize(10);
  write(['Согласие на обработку данных: дано.', 'Дата заполнения: ' + date], 5);

  const pages = doc.getNumberOfPages();
  for (let page = 1; page <= pages; page++) {
    doc.setPage(page);
    doc.setTextColor('#554b47');
    doc.setFontSize(9);
    doc.text(page + ' / ' + pages, margin + width, bottom + 12, { align: 'right' });
  }

  return doc.output('arraybuffer');
}
