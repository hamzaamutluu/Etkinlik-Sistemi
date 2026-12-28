/**
 * Hafta 9: Ön Yüz (Fetch API) ve Flask REST API Asenkron İletişim Özeti.
 */
async function postJsonApi(endpoint, payload) {
  const response = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || 'İstek işlenirken hata oluştu.');
  }
  return data;
}
