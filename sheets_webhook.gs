// Google Apps Script — вставь в редактор и опубликуй как Web App
// Расширения → Apps Script → вставь код → Развернуть → Новое развёртывание
// Тип: Веб-приложение, Доступ: Все

function doPost(e) {
  const data = JSON.parse(e.postData.contents);
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();

  sheet.appendRow([
    data.date || new Date().toLocaleString('ru-RU'),
    data.name || '',
    data.profile || '',
    data.transcript || '',
  ]);

  return ContentService
    .createTextOutput(JSON.stringify({ status: 'ok' }))
    .setMimeType(ContentService.MimeType.JSON);
}

// Заголовки для первой строки — запусти один раз вручную
function setupHeaders() {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  sheet.getRange(1, 1, 1, 4).setValues([['Дата', 'Имя', 'Профиль', 'Транскрипт']]);
  sheet.getRange(1, 1, 1, 4).setFontWeight('bold');
}
