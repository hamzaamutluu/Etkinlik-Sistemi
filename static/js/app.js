/**
 * AhmOrganizasyon - Çok Sayfalı (Multi-Page) Ön Yüz & Flask REST API Entegrasyon Modülü.
 */

let plannerState = {
  categoryId: 1,
  categorySlug: 'dugun-nisan',
  categoryTitle: 'Düğün Salonu & Nişan Etkinlikleri',
  packageId: 1,
  basePrice: 165000,
  perGuestPrice: 1200,
  guestCapacity: 200,
};

let crudFilterState = { status: 'all' };
let cachedEvents = Array.isArray(window.INITIAL_EVENTS) ? window.INITIAL_EVENTS : [];
const allPackages = Array.isArray(window.INITIAL_PACKAGES) ? window.INITIAL_PACKAGES : [];

function formatTL(amount) {
  return Number(amount || 0).toLocaleString('tr-TR') + ' ₺';
}

function showToast(message) {
  const box = document.getElementById('toastBox');
  if (!box) return;
  box.textContent = message;
  box.classList.add('show');
  clearTimeout(window._ahmToastTimer);
  window._ahmToastTimer = setTimeout(() => box.classList.remove('show'), 3500);
}

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

/* ---------------- 1. HOME PAGE INTERACTIVE TOPIC BUTTONS ---------------- */
function activateHomeTopic(slug, scrollIntoView = false) {
  document.querySelectorAll('[data-topic-btn]').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.topicBtn === slug);
  });
  document.querySelectorAll('.topic-panel[id^="home-topic-"]').forEach(panel => {
    panel.classList.toggle('active', panel.id === `home-topic-${slug}`);
  });
  if (scrollIntoView) {
    const sec = document.getElementById('etkinlik-secici');
    if (sec) sec.scrollIntoView({ behavior: 'smooth' });
  }
}

async function quickLookup(code) {
  try {
    const res = await fetch(`/api/events/${encodeURIComponent(code)}`);
    if (!res.ok) return;
    const ev = await res.json();
    const catEl = document.getElementById('envCat');
    if (catEl) catEl.textContent = `✦ ${ev.category_title} ✦`;
    const titleEl = document.getElementById('envTitle');
    if (titleEl) titleEl.textContent = ev.title;
    const metaEl = document.getElementById('envMeta');
    if (metaEl) metaEl.textContent = `${ev.event_date} • ${ev.venue_name} • ${ev.guest_capacity} Konuk`;
    const stEl = document.getElementById('lookupStatusText');
    if (stEl) stEl.textContent = `✓ ${ev.status} • Kod: ${ev.event_code}`;
    const rsvpEl = document.getElementById('lookupRsvpCount');
    if (rsvpEl) rsvpEl.textContent = `LCV: ${ev.rsvp_confirmed} / ${ev.guest_capacity}`;
    const env = document.getElementById('heroEnvelope');
    if (env) env.classList.add('open');
    showToast(`${ev.event_code} davetiye önizlemesi açıldı.`);
  } catch (e) {
    console.error(e);
  }
}

/* ---------------- 2. CATEGORIES & PACKAGES PAGE BUTTONS ---------------- */
function filterCategoryPage(group, btn) {
  document.querySelectorAll('.topic-btn-row .topic-switch-btn').forEach(b => b.classList.toggle('active', b === btn));
  document.querySelectorAll('#allCategoriesGrid .category-card').forEach(card => {
    card.style.display = (group === 'all' || card.dataset.group === group) ? 'flex' : 'none';
  });
}

function filterPackagesBySlug(slug, clickedBtn = null) {
  document.querySelectorAll('#packageFilterBar [data-slug]').forEach(btn => {
    btn.classList.toggle('active', clickedBtn ? btn === clickedBtn : btn.dataset.slug === slug);
  });
  document.querySelectorAll('#packagesGrid .pkg-card').forEach(card => {
    const visible = slug === 'all' || card.dataset.cat === slug;
    card.style.display = visible ? 'flex' : 'none';
  });
}

function activateAboutTab(tabKey, btn) {
  document.querySelectorAll('[data-about-btn]').forEach(b => b.classList.toggle('active', b === btn));
  document.querySelectorAll('[id^="about-tab-"]').forEach(p => {
    p.classList.toggle('active', p.id === `about-tab-${tabKey}`);
  });
}

/* ---------------- 3. INVITATION & RSVP DEDICATED PAGE (/davetiye) ---------------- */
async function loadInvitationPageEvent(rawCode, clickedBtn = null) {
  const code = String(rawCode || '').trim().toUpperCase();
  if (!code) return;
  try {
    const res = await fetch(`/api/events/${encodeURIComponent(code)}`);
    if (!res.ok) {
      showToast(`${code} kodlu bir davetiye bulunamadı.`);
      return;
    }
    const ev = await res.json();
    document.querySelectorAll('[data-inv-btn]').forEach(b => {
      b.classList.toggle('active', clickedBtn ? b === clickedBtn : b.dataset.invBtn === ev.event_code);
    });

    document.getElementById('lookupInput').value = ev.event_code;
    document.getElementById('invCodePill').textContent = ev.event_code;
    document.getElementById('pageRsvpCode').value = ev.event_code;
    document.getElementById('envCat').textContent = `✦ ${ev.category_title} ✦`;
    document.getElementById('envTitle').textContent = ev.title;
    document.getElementById('envMeta').textContent = `${ev.event_date} • ${ev.venue_name}`;
    document.getElementById('lookupStatusText').textContent = `✓ ${ev.status} • ${ev.venue_name}`;
    document.getElementById('lookupRsvpCount').textContent = `LCV: ${ev.rsvp_confirmed} / ${ev.guest_capacity}`;
    document.getElementById('invRightTitle').textContent = ev.title;
    document.getElementById('invRightMeta').textContent = `📅 ${ev.event_date} | 📍 ${ev.venue_name} | Düzenleyen: ${ev.organizer_name}`;
    document.getElementById('heroEnvelope').classList.add('open');

    const listEl = document.getElementById('pageGuestList');
    if (listEl) {
      if (!ev.guests || !ev.guests.length) {
        listEl.innerHTML = `<div style="font-size:0.85rem; color:var(--muted); padding:12px; background:var(--off-white); border-radius:10px;">İlk LCV bildirimini yukarıdaki formdan ekleyebilirsiniz.</div>`;
      } else {
        listEl.innerHTML = ev.guests.map(g => `
          <div style="display:flex; justify-content:space-between; align-items:center; padding:10px 14px; background:var(--off-white); border-radius:11px; border:1px solid var(--border); font-size:0.84rem;">
            <div>
              <strong>${escapeHtml(g.full_name)}</strong> (${g.attendee_count} Kişi)
              <small style="display:block; color:var(--muted);">${escapeHtml(g.email)} ${g.note ? '• ' + escapeHtml(g.note) : ''}</small>
            </div>
            <span class="badge-status st-hazir">✓ ${escapeHtml(g.attendance_status)}</span>
          </div>
        `).join('');
      }
    }
    showToast(`${ev.event_code} davetiyesi açıldı.`);
  } catch (e) {
    showToast('Davetiye yüklenirken hata oluştu.');
  }
}

async function submitInvitationPageRsvp(e) {
  e.preventDefault();
  const code = document.getElementById('pageRsvpCode').value;
  const payload = {
    full_name: document.getElementById('pageGuestName').value.trim(),
    email: document.getElementById('pageGuestEmail').value.trim(),
    attendee_count: Number(document.getElementById('pageGuestCount').value || 1),
    note: document.getElementById('pageGuestNote').value.trim(),
    attendance_status: 'Katılıyor',
  };
  const res = await fetch(`/api/events/${encodeURIComponent(code)}/rsvp`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    document.getElementById('pageGuestName').value = '';
    document.getElementById('pageGuestEmail').value = '';
    document.getElementById('pageGuestNote').value = '';
    await loadInvitationPageEvent(code);
    showToast('LCV katılım kaydınız başarıyla eklendi!');
  }
}

/* ---------------- 4. SMART PLANNER PAGE (/planla) ---------------- */
function setPlannerCategory(catId, catSlug, catTitle, btnEl = null, preferredPkgId = null) {
  plannerState.categoryId = catId;
  plannerState.categorySlug = catSlug;
  plannerState.categoryTitle = catTitle;

  document.querySelectorAll('#plannerCatPills .cat-sel-btn').forEach(b => {
    b.classList.toggle('active', btnEl ? b === btnEl : b.dataset.catSlug === catSlug);
  });

  const select = document.getElementById('plannerPackageSelect');
  if (!select) return;
  const filtered = allPackages.filter(p => p.category_slug === catSlug);
  select.innerHTML = '';

  filtered.forEach(p => {
    const opt = document.createElement('option');
    opt.value = p.id;
    opt.textContent = `${p.name} (${formatTL(p.base_price)})`;
    opt.dataset.base = p.base_price;
    opt.dataset.perGuest = p.per_guest_price;
    opt.dataset.venue = p.venue_type;
    opt.dataset.name = p.name;
    if (preferredPkgId && Number(preferredPkgId) === p.id) {
      opt.selected = true;
    }
    select.appendChild(opt);
  });

  const customOpt = document.createElement('option');
  customOpt.value = '';
  customOpt.textContent = 'Özel Tasarım Konsept (75.000 ₺ taban)';
  customOpt.dataset.base = '75000';
  customOpt.dataset.perGuest = '650';
  customOpt.dataset.venue = 'Ahm İmza Etkinlik & Davet Salonu';
  customOpt.dataset.name = 'Özel Tasarım Konsept';
  select.appendChild(customOpt);

  const qTitle = document.getElementById('quoteCatTitle');
  if (qTitle) qTitle.textContent = catTitle;
  onPackageDropdownChange();
}

function onPackageDropdownChange() {
  const select = document.getElementById('plannerPackageSelect');
  if (!select) return;
  const sel = select.options[select.selectedIndex];
  if (!sel) return;

  plannerState.packageId = sel.value ? Number(sel.value) : null;
  plannerState.basePrice = Number(sel.dataset.base || 75000);
  plannerState.perGuestPrice = Number(sel.dataset.perGuest || 650);

  const venueInput = document.getElementById('evVenue');
  if (venueInput) venueInput.value = sel.dataset.venue || '';
  const pkgLabel = document.getElementById('quotePkgName');
  if (pkgLabel) pkgLabel.textContent = sel.dataset.name || '';
  recalculateQuote();
}

function onGuestSliderChange(val) {
  plannerState.guestCapacity = Number(val);
  document.getElementById('evGuestsDisplay').textContent = `${val} Kişi`;
  recalculateQuote();
}

function getSelectedAddons() {
  return Array.from(document.querySelectorAll('#plannerAddonsGrid input[type="checkbox"]:checked')).map(cb => cb.value);
}

async function recalculateQuote() {
  if (!document.getElementById('qTotalBudget')) return;
  const addons = getSelectedAddons();
  try {
    const res = await fetch('/api/calculate-quote', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        base_price: plannerState.basePrice,
        per_guest_price: plannerState.perGuestPrice,
        guest_capacity: plannerState.guestCapacity,
        addons: addons,
      }),
    });
    if (!res.ok) return;
    const q = await res.json();
    document.getElementById('qBasePrice').textContent = formatTL(q.base_price);
    document.getElementById('qGuestLabel').textContent = `Katılımcı Maliyeti (${q.guest_capacity} Kişi)`;
    document.getElementById('qGuestCost').textContent = formatTL(q.guest_cost);

    const discRow = document.getElementById('qDiscountRow');
    if (q.volume_discount > 0) {
      discRow.style.display = 'flex';
      document.getElementById('qDiscountVal').textContent = `-${formatTL(q.volume_discount)}`;
    } else {
      discRow.style.display = 'none';
    }
    document.getElementById('qAddonsCost').textContent = formatTL(q.addons_total);
    const wheelRow = document.getElementById('qWheelDiscountRow');
    if (wheelRow) {
      if (q.first_order_discount && q.first_order_discount > 0) {
        wheelRow.style.display = 'flex';
        document.getElementById('qWheelDiscountLabel').textContent = `🎁 İlk Alışveriş Çark İndirimi (%${q.first_order_discount_pct})`;
        document.getElementById('qWheelDiscountVal').textContent = `-${formatTL(q.first_order_discount)}`;
      } else {
        wheelRow.style.display = 'none';
      }
    }
    document.getElementById('qTotalBudget').textContent = formatTL(q.estimated_budget);
  } catch (e) {
    console.error(e);
  }
}

async function submitNewEvent(e) {
  e.preventDefault();
  const contactRaw = document.getElementById('evOrgPhone').value.trim();
  const parts = contactRaw.split('•').map(s => s.trim());
  const phone = parts[0] || contactRaw;
  const email = parts[1] || 'iletisim@ahmorganizasyon.com';

  const payload = {
    title: document.getElementById('evTitle').value.trim(),
    category_id: plannerState.categoryId,
    package_id: plannerState.packageId,
    organizer_name: document.getElementById('evOrgName').value.trim(),
    organizer_phone: phone,
    organizer_email: email,
    event_date: document.getElementById('evDate').value,
    venue_name: document.getElementById('evVenue').value.trim(),
    guest_capacity: plannerState.guestCapacity,
    addons: getSelectedAddons(),
    notes: document.getElementById('evNotes').value.trim(),
  };

  const res = await fetch('/api/events', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || 'Kayıt sırasında hata oluştu.');
    return;
  }

  const banner = document.getElementById('createdSuccessBanner');
  if (banner) {
    document.getElementById('createdBannerTitle').textContent = `${data.event_code} • ${data.title}`;
    document.getElementById('createdBannerMeta').textContent = `${data.category_title} | 📅 ${data.event_date} | 📍 ${data.venue_name} | Tahmini Bütçe: ${formatTL(data.estimated_budget)}`;
    document.getElementById('createdGoInvitation').href = `/davetiye?kod=${encodeURIComponent(data.event_code)}`;
    banner.style.display = 'block';
    banner.scrollIntoView({ behavior: 'smooth' });
  }
  document.getElementById('evTitle').value = '';
  document.getElementById('evNotes').value = '';
  showToast(`Etkinlik kaydedildi! Takip Kodunuz: ${data.event_code}`);
}

/* ---------------- 5. DASHBOARD CRUD PAGE (/yonetim) ---------------- */
function setCrudStatusFilter(status, btn) {
  crudFilterState.status = status;
  document.querySelectorAll('#crudStatusPills .st-pill').forEach(b => b.classList.toggle('active', b === btn));
  refreshEventsTable();
}

function statusBadgeClass(st) {
  if (st === 'Kutlamaya Hazır') return 'st-hazir';
  if (st === 'Mekan Onaylı') return 'st-onayli';
  if (st === 'Tamamlandı') return 'st-tamam';
  return 'st-planlamada';
}

function renderEventsRows(eventsList) {
  const tbody = document.getElementById('eventsTableBody');
  if (!tbody) return;
  cachedEvents = eventsList;
  if (!eventsList.length) {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; padding:32px; color:var(--muted); font-weight:700;">Filtreye uygun organizasyon kaydı bulunamadı.</td></tr>`;
    return;
  }

  tbody.innerHTML = eventsList.map(ev => {
    const pct = Math.min(100, Math.round((ev.rsvp_confirmed / Math.max(1, ev.guest_capacity)) * 100));
    return `
      <tr>
        <td><a href="/davetiye?kod=${encodeURIComponent(ev.event_code)}" class="code-tag" style="text-decoration:none;">${escapeHtml(ev.event_code)}</a></td>
        <td style="font-weight:700; color:var(--burgundy-dark);">${escapeHtml(ev.category_title)}</td>
        <td>
          <strong style="display:block; color:var(--ink);">${escapeHtml(ev.title)}</strong>
          <small style="color:var(--muted);">📍 ${escapeHtml(ev.venue_name)}</small>
        </td>
        <td>
          <strong style="display:block;">${escapeHtml(ev.event_date)}</strong>
          <small style="color:var(--muted);">${escapeHtml(ev.organizer_name)}</small>
        </td>
        <td>
          <strong>${ev.rsvp_confirmed} / ${ev.guest_capacity}</strong>
          <div class="rsvp-bar-wrap"><div class="rsvp-bar-fill" style="width:${pct}%"></div></div>
        </td>
        <td style="font-weight:800; color:var(--burgundy-dark);">${formatTL(ev.estimated_budget)}</td>
        <td><span class="badge-status ${statusBadgeClass(ev.status)}">● ${escapeHtml(ev.status)}</span></td>
        <td>
          <div class="row-actions">
            <button class="act-btn" onclick="openEventDetailsModal('${escapeHtml(ev.event_code)}')">LCV / Detay</button>
            <button class="act-btn" onclick="openEditModal(${ev.id})">Düzenle</button>
            <button class="act-btn danger" onclick="removeEvent(${ev.id}, '${escapeHtml(ev.event_code)}')">Sil</button>
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

async function refreshEventsTable() {
  if (!document.getElementById('eventsTableBody')) return;
  const cat = document.getElementById('crudCatFilter').value;
  const q = document.getElementById('crudSearchInput').value.trim();
  const params = new URLSearchParams();
  if (cat && cat !== 'all') params.set('category', cat);
  if (crudFilterState.status !== 'all') params.set('status', crudFilterState.status);
  if (q) params.set('q', q);

  const res = await fetch(`/api/events?${params.toString()}`);
  if (res.ok) renderEventsRows(await res.json());
}

async function openEventDetailsModal(eventCode) {
  const res = await fetch(`/api/events/${encodeURIComponent(eventCode)}`);
  if (!res.ok) return;
  const ev = await res.json();

  document.getElementById('rsvpEventCode').value = ev.event_code;
  document.getElementById('rsvpModalTitle').textContent = `${ev.event_code} • ${ev.title}`;
  document.getElementById('rsvpModalMeta').textContent = `${ev.category_title} | 📅 ${ev.event_date} | 📍 ${ev.venue_name} | LCV: ${ev.rsvp_confirmed}/${ev.guest_capacity}`;
  document.getElementById('rsvpModalOrg').textContent = `${ev.organizer_name} (${ev.organizer_phone})`;
  document.getElementById('rsvpModalBudget').textContent = formatTL(ev.estimated_budget);
  document.getElementById('rsvpModalAddons').textContent = (ev.addons && ev.addons.length) ? ev.addons.join(', ') : 'Standart Paket';
  document.getElementById('rsvpModalNotes').textContent = ev.notes || 'Belirtilmedi';

  const listEl = document.getElementById('rsvpGuestList');
  if (!ev.guests || !ev.guests.length) {
    listEl.innerHTML = `<div style="font-size:0.84rem; color:var(--muted); padding:10px; background:var(--off-white); border-radius:10px;">Henüz LCV kaydı yok.</div>`;
  } else {
    listEl.innerHTML = ev.guests.map(g => `
      <div style="display:flex; justify-content:space-between; align-items:center; padding:10px 14px; background:var(--off-white); border-radius:11px; border:1px solid var(--border); font-size:0.84rem;">
        <div>
          <strong>${escapeHtml(g.full_name)}</strong> (${g.attendee_count} Kişi)
          <small style="display:block; color:var(--muted);">${escapeHtml(g.email)} ${g.note ? '• ' + escapeHtml(g.note) : ''}</small>
        </div>
        <span class="badge-status st-hazir">✓ ${escapeHtml(g.attendance_status)}</span>
      </div>
    `).join('');
  }
  document.getElementById('rsvpModal').classList.add('open');
}

async function submitRsvpGuest(e) {
  e.preventDefault();
  const code = document.getElementById('rsvpEventCode').value;
  const payload = {
    full_name: document.getElementById('guestName').value.trim(),
    email: document.getElementById('guestEmail').value.trim(),
    attendee_count: Number(document.getElementById('guestCount').value || 1),
    note: document.getElementById('guestNote').value.trim(),
    attendance_status: 'Katılıyor',
  };
  const res = await fetch(`/api/events/${encodeURIComponent(code)}/rsvp`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    document.getElementById('guestName').value = '';
    document.getElementById('guestEmail').value = '';
    document.getElementById('guestNote').value = '';
    await openEventDetailsModal(code);
    await refreshEventsTable();
    showToast('LCV kaydı eklendi!');
  }
}

function openEditModal(eventId) {
  const ev = cachedEvents.find(item => item.id === eventId);
  if (!ev) return;
  document.getElementById('editEvId').value = ev.id;
  document.getElementById('editEvTitle').value = ev.title;
  document.getElementById('editEvVenue').value = ev.venue_name;
  document.getElementById('editEvDate').value = ev.event_date;
  document.getElementById('editEvCap').value = ev.guest_capacity;
  document.getElementById('editEvRsvp').value = ev.rsvp_confirmed;
  document.getElementById('editEvStatus').value = ev.status;
  document.getElementById('editEvNotes').value = ev.notes || '';
  document.getElementById('editModal').classList.add('open');
}

async function submitEditEvent(e) {
  e.preventDefault();
  const id = Number(document.getElementById('editEvId').value);
  const payload = {
    title: document.getElementById('editEvTitle').value.trim(),
    venue_name: document.getElementById('editEvVenue').value.trim(),
    event_date: document.getElementById('editEvDate').value,
    guest_capacity: Number(document.getElementById('editEvCap').value),
    rsvp_confirmed: Number(document.getElementById('editEvRsvp').value),
    status: document.getElementById('editEvStatus').value,
    notes: document.getElementById('editEvNotes').value.trim(),
  };
  const res = await fetch(`/api/events/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    closeModal('editModal');
    await refreshEventsTable();
    showToast('Organizasyon güncellendi!');
  }
}

async function removeEvent(eventId, code) {
  if (!confirm(`${code} kodlu etkinliği silmek istediğinize emin misiniz?`)) return;
  const res = await fetch(`/api/events/${eventId}`, { method: 'DELETE' });
  if (res.ok) {
    await refreshEventsTable();
    showToast(`${code} kaydı silindi.`);
  }
}

function closeModal(id) {
  const m = document.getElementById(id);
  if (m) m.classList.remove('open');
}

function openVideoModal() {
  document.getElementById('videoModal').classList.add('open');
  const vid = document.getElementById('promoVideoPlayer');
  if (vid) vid.play().catch(() => {});
}

function closeVideoModal() {
  const vid = document.getElementById('promoVideoPlayer');
  if (vid) vid.pause();
  closeModal('videoModal');
}

/* ---------------- 6. AUTHENTICATION & ADMIN PROFILE (/giris, /kayit, /hesabim) ---------------- */
function switchAuthTab(tab) {
  const isReg = tab === 'register';
  const btnLogin = document.getElementById('tabBtnLogin');
  const btnReg = document.getElementById('tabBtnRegister');
  const formLogin = document.getElementById('loginForm');
  const formReg = document.getElementById('registerForm');
  const alertBox = document.getElementById('authAlertBox');
  if (alertBox) alertBox.style.display = 'none';
  if (btnLogin) btnLogin.classList.toggle('active', !isReg);
  if (btnReg) btnReg.classList.toggle('active', isReg);
  if (formLogin) formLogin.classList.toggle('active', !isReg);
  if (formReg) formReg.classList.toggle('active', isReg);
}

function showAuthAlert(msg) {
  const alertBox = document.getElementById('authAlertBox');
  if (!alertBox) {
    showToast(msg);
    return;
  }
  alertBox.textContent = msg;
  alertBox.style.display = 'block';
}

function fillAdminQuickLogin() {
  switchAuthTab('login');
  const idInput = document.getElementById('loginIdentifier');
  const pwInput = document.getElementById('loginPassword');
  if (idInput) idInput.value = 'hamza';
  if (pwInput) pwInput.value = 'hamza123';
  showToast('Yönetici giriş bilgileri dolduruldu. Giriş Yap butonuna tıklayabilirsiniz.');
}

async function submitLoginForm(e) {
  e.preventDefault();
  const identifier = document.getElementById('loginIdentifier').value.trim();
  const password = document.getElementById('loginPassword').value;

  const res = await fetch('/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ identifier, password }),
  });
  const data = await res.json();
  if (!res.ok) {
    showAuthAlert(data.error || 'Giriş yapılamadı.');
    return;
  }
  const roleLabel = data.user && data.user.is_admin ? '👑 Kurucu & Yönetici' : 'Üye';
  showToast(`Hoş geldiniz, ${data.user.full_name} (${roleLabel})!`);
  setTimeout(() => {
    window.location.href = '/';
  }, 350);
}

async function submitRegisterForm(e) {
  e.preventDefault();
  const pw = document.getElementById('regPassword').value;
  const pw2 = document.getElementById('regPasswordConfirm').value;
  if (pw !== pw2) {
    showAuthAlert('Girdiğiniz şifreler birbiriyle eşleşmiyor.');
    return;
  }

  const payload = {
    full_name: document.getElementById('regFullName').value.trim(),
    username: document.getElementById('regUsername').value.trim(),
    email: document.getElementById('regEmail').value.trim(),
    phone: document.getElementById('regPhone').value.trim(),
    password: pw,
  };

  const res = await fetch('/api/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    showAuthAlert(data.error || 'Kayıt işlemi tamamlanamadı.');
    return;
  }
  showToast(`Üyeliğiniz oluşturuldu, hoş geldiniz ${data.user.full_name}!`);
  setTimeout(() => {
    window.location.href = '/hesabim';
  }, 500);
}

async function submitProfileUpdate(e) {
  e.preventDefault();
  const payload = {
    full_name: document.getElementById('profFullName').value.trim(),
    username: document.getElementById('profUsername').value.trim(),
    email: document.getElementById('profEmail').value.trim(),
    phone: document.getElementById('profPhone').value.trim(),
    new_password: document.getElementById('profNewPassword').value.trim(),
  };

  const res = await fetch('/api/auth/profile', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || 'Güncelleme sırasında hata oluştu.');
    return;
  }
  document.getElementById('profNewPassword').value = '';
  showToast('Hesap bilgileriniz başarıyla güncellendi!');
  setTimeout(() => window.location.reload(), 650);
}

/* ---------------- 7. CLOSED ENVELOPE -> SPINNING EXTRACTION DIGITAL WEDDING INVITATION ---------------- */
let weddingStudioState = {
  theme: 'ivory',
  visual: 'wedding',
  dirty: false,
};

const WEDDING_VISUAL_MAP = {
  wedding: '/static/images/social_wedding.jpg',
  rings: '/static/images/invitation.jpg',
  ballroom: '/static/images/gala_dinner.jpg',
};

function playSpinEnvelope(stageId) {
  const el = document.getElementById(stageId);
  if (!el || el.classList.contains('is-open')) return;
  el.classList.add('is-open');
}

function resetSpinEnvelope(stageId) {
  const el = document.getElementById(stageId);
  if (!el) return;
  el.classList.remove('is-open');
}

function toggleSpinEnvelope(stageId) {
  const el = document.getElementById(stageId);
  if (!el) return;
  if (!el.classList.contains('is-open')) {
    el.classList.add('is-open');
  }
}

function replaySpinEnvelope(stageId) {
  const el = document.getElementById(stageId);
  if (!el) return;
  el.classList.remove('is-open');
  void el.offsetWidth;
  setTimeout(() => {
    el.classList.add('is-open');
  }, 180);
}

function triggerStudioEnvelopeOpen() {
  playSpinEnvelope('studioEnvelopeScene');
}

function updateLiveWeddingCard() {
  weddingStudioState.dirty = true;
  const bride = (document.getElementById('wedBrideInput')?.value || '').trim() || 'Gelin';
  const groom = (document.getElementById('wedGroomInput')?.value || '').trim() || 'Damat';
  const dateText = (document.getElementById('wedDateInput')?.value || '').trim() || 'Tarih Belirtilecek';
  const venue = (document.getElementById('wedVenueInput')?.value || '').trim() || 'Düğün Salonu';
  const msg = (document.getElementById('wedMessageInput')?.value || '').trim()
    || 'Hayatımızın en mutlu gününü sevdiklerimizle paylaşmaktan onur duyarız.';

  document.querySelectorAll('.js-wed-bride').forEach(el => { el.textContent = bride; });
  document.querySelectorAll('.js-wed-groom').forEach(el => { el.textContent = groom; });
  document.querySelectorAll('.js-wed-couple-preview').forEach(el => { el.textContent = `${bride} ♥ ${groom}`; });
  document.querySelectorAll('.js-wed-date').forEach(el => { el.textContent = dateText; });
  document.querySelectorAll('.js-wed-venue').forEach(el => { el.textContent = venue; });
  document.querySelectorAll('.js-wed-msg').forEach(el => { el.textContent = msg; });
}

function setWeddingTheme(themeKey, clickedBtn = null) {
  weddingStudioState.theme = themeKey;
  weddingStudioState.dirty = true;
  document.querySelectorAll('#wedThemePills [data-theme]').forEach(b => {
    b.classList.toggle('active', clickedBtn ? b === clickedBtn : b.dataset.theme === themeKey);
  });
  document.querySelectorAll('.js-wed-card').forEach(card => {
    card.classList.remove('theme-ivory', 'theme-burgundy', 'theme-champagne');
    card.classList.add(`theme-${themeKey}`);
  });
  playSpinEnvelope('studioEnvelopeScene');
}

function setWeddingVisual(visualKey, clickedBtn = null) {
  weddingStudioState.visual = visualKey;
  weddingStudioState.dirty = true;
  document.querySelectorAll('#wedVisualPills [data-visual]').forEach(b => {
    b.classList.toggle('active', clickedBtn ? b === clickedBtn : b.dataset.visual === visualKey);
  });

  const isMin = visualKey === 'minimal';
  const imgSrc = WEDDING_VISUAL_MAP[visualKey] || WEDDING_VISUAL_MAP.wedding;

  document.querySelectorAll('.js-wed-card').forEach(card => {
    card.classList.toggle('minimal-mode', isMin);
  });
  document.querySelectorAll('.js-wed-visual-box').forEach(box => {
    box.classList.toggle('is-minimal', isMin);
  });
  if (!isMin) {
    document.querySelectorAll('.js-wed-photo').forEach(img => {
      img.src = imgSrc;
    });
  }
  playSpinEnvelope('studioEnvelopeScene');
}

async function saveDigitalWeddingInvitation(e) {
  e.preventDefault();
  const payload = {
    bride_name: document.getElementById('wedBrideInput').value.trim(),
    groom_name: document.getElementById('wedGroomInput').value.trim(),
    wedding_date_text: document.getElementById('wedDateInput').value.trim(),
    venue_name: document.getElementById('wedVenueInput').value.trim(),
    message_text: document.getElementById('wedMessageInput').value.trim(),
    theme_key: weddingStudioState.theme,
    visual_key: weddingStudioState.visual,
  };

  const res = await fetch('/api/wedding-invitations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || 'Davetiye kaydedilemedi.');
    return;
  }

  const codeField = document.getElementById('currentWeddingCode');
  if (codeField) codeField.value = data.invite_code;
  weddingStudioState.dirty = false;

  const bar = document.getElementById('wedSavedResultBar');
  if (bar) {
    bar.innerHTML = `✓ Davetiye linkiniz hazır (<strong>${escapeHtml(data.invite_code)}</strong>)! <a href="/?davet=${encodeURIComponent(data.invite_code)}" target="_blank" style="color:#14532D; text-decoration:underline; margin-left:6px;">Davetiyeyi Aç</a>`;
    bar.style.display = 'block';
  }

  const pills = document.getElementById('savedWeddingPills');
  if (pills) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'code-chip';
    btn.textContent = `♥ ${data.invite_code} • ${data.bride_name} & ${data.groom_name}`;
    btn.onclick = () => loadSavedWeddingInvitation(data.invite_code);
    pills.prepend(btn);
  }

  replaySpinEnvelope('studioEnvelopeScene');
  showToast(`♥ ${data.bride_name} & ${data.groom_name} davetiyesi hazır! Paylaşım ekranı açılıyor...`);
  setTimeout(() => {
    openWeddingShareModal(
      data.invite_code,
      data.bride_name,
      data.groom_name,
      data.wedding_date_text,
      data.venue_name
    );
  }, 900);
}

async function loadSavedWeddingInvitation(code) {
  const res = await fetch(`/api/wedding-invitations/${encodeURIComponent(code)}`);
  if (!res.ok) {
    showToast('Düğün davetiyesi bulunamadı.');
    return;
  }
  const w = await res.json();
  const codeField = document.getElementById('currentWeddingCode');
  if (codeField) codeField.value = w.invite_code;
  const bIn = document.getElementById('wedBrideInput');
  const gIn = document.getElementById('wedGroomInput');
  const dIn = document.getElementById('wedDateInput');
  const vIn = document.getElementById('wedVenueInput');
  const mIn = document.getElementById('wedMessageInput');
  if (bIn) bIn.value = w.bride_name;
  if (gIn) gIn.value = w.groom_name;
  if (dIn) dIn.value = w.wedding_date_text;
  if (vIn) vIn.value = w.venue_name;
  if (mIn) mIn.value = w.message_text;

  updateLiveWeddingCard();
  setWeddingTheme(w.theme_key || 'ivory');
  setWeddingVisual(w.visual_key || 'wedding');
  weddingStudioState.dirty = false;
  replaySpinEnvelope('studioEnvelopeScene');
  showToast(`${w.invite_code} (${w.bride_name} ♥ ${w.groom_name}) yüklendi.`);
}

/* ---------------- 7B. DAVETİYE PAYLAŞMA, İSME ÖZEL GÖNDERİM VE MİSAFİR LCV ---------------- */
let activeShareInvite = {
  code: 'DUGUN-204',
  bride: 'Selin',
  groom: 'Mert',
  dateText: '24 Ağustos 2027 • Saat 19:30',
  venue: 'Tarihi Kemerli Bordo Düğün Salonu',
};

async function openCurrentWeddingShareModal(openGuestTabDirectly = false) {
  const bEl = document.getElementById('wedBrideInput');
  const gEl = document.getElementById('wedGroomInput');
  if (bEl && gEl && weddingStudioState.dirty) {
    // Yazılan yeni isim ve zarf yazısı kaybolmasın diye otomatik kaydet!
    const payload = {
      bride_name: bEl.value.trim() || 'Selin',
      groom_name: gEl.value.trim() || 'Mert',
      wedding_date_text: document.getElementById('wedDateInput')?.value.trim() || '',
      venue_name: document.getElementById('wedVenueInput')?.value.trim() || '',
      message_text: document.getElementById('wedMessageInput')?.value.trim() || '',
      theme_key: weddingStudioState.theme,
      visual_key: weddingStudioState.visual,
    };
    const res = await fetch('/api/wedding-invitations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (res.ok) {
      const saved = await res.json();
      const cf = document.getElementById('currentWeddingCode');
      if (cf) cf.value = saved.invite_code;
      weddingStudioState.dirty = false;
    }
  }

  const code = document.getElementById('currentWeddingCode')?.value || 'DUGUN-204';
  const bride = bEl?.value.trim() || 'Selin';
  const groom = gEl?.value.trim() || 'Mert';
  const dateText = document.getElementById('wedDateInput')?.value.trim() || '';
  const venue = document.getElementById('wedVenueInput')?.value.trim() || '';

  if (openGuestTabDirectly) {
    window.open(`/?davet=${encodeURIComponent(code)}`, '_blank');
    return;
  }
  openWeddingShareModal(code, bride, groom, dateText, venue);
}

function openWeddingShareModal(code, bride, groom, dateText, venue) {
  activeShareInvite = { code, bride, groom, dateText, venue };
  const titleEl = document.getElementById('shareModalCoupleTitle');
  if (titleEl) titleEl.textContent = `${bride} & ${groom} — Davetiye Linki`;
  refreshWeddingShareLinks();
  const modal = document.getElementById('weddingShareModal');
  if (modal) modal.classList.add('open');
}

function getBestShareOrigin() {
  const host = window.location.hostname;
  const port = window.location.port ? `:${window.location.port}` : '';
  if ((host === '127.0.0.1' || host === 'localhost') && window.AHM_LAN_IP) {
    return `${window.location.protocol}//${window.AHM_LAN_IP}${port}`;
  }
  return window.location.origin;
}

function refreshWeddingShareLinks() {
  const baseOrigin = getBestShareOrigin();
  const relUrl = `/?davet=${encodeURIComponent(activeShareInvite.code)}`;
  const fullUrl = `${baseOrigin}${relUrl}`;

  const urlInput = document.getElementById('shareGeneratedUrlInput');
  if (urlInput) urlInput.value = fullUrl;

  // WhatsApp'a hiçbir ek metin veya bozuk emoji eklemeden SADECE temiz link gönderilir!
  const waBtn = document.getElementById('shareWhatsappBtn');
  if (waBtn) waBtn.href = `https://wa.me/?text=${encodeURIComponent(fullUrl)}`;

  const openBtn = document.getElementById('shareOpenGuestPageBtn');
  if (openBtn) openBtn.href = relUrl;

  const qrUrl = `/api/qr?data=${encodeURIComponent(fullUrl)}`;
  const qrImg = document.getElementById('shareQrImg');
  if (qrImg) qrImg.src = qrUrl;
  const qrDl = document.getElementById('shareQrDownloadBtn');
  if (qrDl) qrDl.href = qrUrl;
}

function copyWeddingShareUrl() {
  const urlInput = document.getElementById('shareGeneratedUrlInput');
  if (!urlInput) return;
  navigator.clipboard?.writeText(urlInput.value).catch(() => {
    urlInput.select();
    document.execCommand('copy');
  });
  showToast('📋 Özel davetiye linki kopyalandı! İstediğiniz kişiye gönderebilirsiniz.');
}

async function triggerNativeWeddingShare() {
  const url = document.getElementById('shareGeneratedUrlInput')?.value || window.location.href;
  const title = `${activeShareInvite.bride} ♥ ${activeShareInvite.groom} Düğün Davetiyesi`;
  if (navigator.share) {
    try {
      await navigator.share({ title, text: `${title} — Mühürlü davetiyenizi açın:`, url });
      return;
    } catch (e) {}
  }
  copyWeddingShareUrl();
}

async function submitSharedWeddingRsvp(e, inviteCode) {
  e.preventDefault();
  const payload = {
    guest_name: document.getElementById('wGuestFullName').value.trim(),
    attendee_count: Number(document.getElementById('wGuestCount').value || 2),
    attendance_status: document.getElementById('wGuestStatus').value,
    wish_note: document.getElementById('wGuestWish').value.trim(),
  };
  const res = await fetch(`/api/wedding-invitations/${encodeURIComponent(inviteCode)}/rsvp`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || 'Yanıt gönderilemedi.');
    return;
  }
  document.getElementById('wGuestWish').value = '';
  const totalEl = document.getElementById('wGuestTotalCount');
  if (totalEl) totalEl.textContent = data.total_attending;
  const listEl = document.getElementById('wGuestRsvpList');
  if (listEl && Array.isArray(data.rsvps)) {
    listEl.innerHTML = data.rsvps.map(r => `
      <div style="padding:10px 14px; border-radius:12px; background:var(--off-white); border:1px solid var(--border); font-size:0.84rem; display:flex; justify-content:space-between; align-items:center;">
        <div>
          <strong>${escapeHtml(r.guest_name)}</strong> (${r.attendee_count} Kişi)
          ${r.wish_note ? `<small style="display:block; color:var(--muted);">“${escapeHtml(r.wish_note)}”</small>` : ''}
        </div>
        <span class="badge-status ${r.attendance_status === 'Katılıyor' ? 'st-hazir' : 'st-iptal'}">${escapeHtml(r.attendance_status)}</span>
      </div>
    `).join('');
  }
  showToast('💌 Katılım ve tebrik mesajınız çifte iletildi!');
}

/* ---------------- 7C. PROFİL ALT ALTA AÇILIR BÖLME & ÜST BÖLGE İLK GİRİŞ ŞANS ÇARKI ---------------- */
function toggleNavProfileDropdown() {
  const dd = document.getElementById('navProfileDropdown');
  if (!dd) return;
  closeTopWheelPanel();
  dd.classList.toggle('open');
}

function closeNavProfileDropdown() {
  const dd = document.getElementById('navProfileDropdown');
  if (dd) dd.classList.remove('open');
}

const TOP_WHEEL_SLICES = [
  { label: '%10 İndirim', pct: 10, bg: '#5E1123', fg: '#FAF6F0' },
  { label: '%25 İndirim', pct: 25, bg: '#DFC3A0', fg: '#26050E' },
  { label: '%15 İndirim', pct: 15, bg: '#7E1730', fg: '#FAF6F0' },
  { label: '%50 ÖDÜL!',  pct: 50, bg: '#C99B5B', fg: '#1E030A' },
  { label: '%20 İndirim', pct: 20, bg: '#470B19', fg: '#FAF6F0' },
  { label: '%35 İndirim', pct: 35, bg: '#951E3A', fg: '#FAF6F0' },
];

function drawTopWelcomeWheel() {
  const canvas = document.getElementById('topWelcomeWheelCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const cx = 118, cy = 118, r = 114;
  const arc = (2 * Math.PI) / TOP_WHEEL_SLICES.length;
  ctx.clearRect(0, 0, 236, 236);

  TOP_WHEEL_SLICES.forEach((s, i) => {
    const start = i * arc - Math.PI / 2;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, r, start, start + arc);
    ctx.closePath();
    ctx.fillStyle = s.bg;
    ctx.fill();
    ctx.strokeStyle = '#DFC3A0';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(start + arc / 2);
    ctx.textAlign = 'right';
    ctx.fillStyle = s.fg;
    ctx.font = 'bold 12px Plus Jakarta Sans, Segoe UI, sans-serif';
    ctx.fillText(s.label, r - 14, 4);
    ctx.restore();
  });

  ctx.beginPath();
  ctx.arc(cx, cy, 22, 0, 2 * Math.PI);
  ctx.fillStyle = '#23050D';
  ctx.fill();
  ctx.strokeStyle = '#DFC3A0';
  ctx.lineWidth = 2.5;
  ctx.stroke();
  ctx.fillStyle = '#DFC3A0';
  ctx.font = 'bold 10px Georgia, serif';
  ctx.textAlign = 'center';
  ctx.fillText('AHM', cx, cy + 3.5);
}

function openTopWheelPanel() {
  closeNavProfileDropdown();
  const dd = document.getElementById('topWheelDropdown');
  if (!dd) return;
  drawTopWelcomeWheel();
  dd.classList.add('open');
}

function closeTopWheelPanel() {
  const dd = document.getElementById('topWheelDropdown');
  if (dd) dd.classList.remove('open');
}

function toggleTopWheelPanel() {
  const dd = document.getElementById('topWheelDropdown');
  if (!dd) return;
  if (dd.classList.contains('open')) {
    closeTopWheelPanel();
  } else {
    openTopWheelPanel();
  }
}

async function spinTopWelcomeWheel() {
  const btn = document.getElementById('topWheelSpinActionBtn');
  if (!btn || btn.disabled) return;
  btn.disabled = true;
  btn.textContent = '🎡 Çark Dönüyor...';

  const res = await fetch('/api/my/spin-wheel', { method: 'POST' });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || 'Çark çevrilemedi.');
    btn.textContent = 'Hakkınız Kullanıldı';
    return;
  }

  const winIndex = Number(data.slice_index || 0);
  const sliceDeg = 360 / TOP_WHEEL_SLICES.length;
  const targetDeg = 360 * 6 + (360 - (winIndex * sliceDeg + sliceDeg / 2));
  const canvas = document.getElementById('topWelcomeWheelCanvas');
  if (canvas) canvas.style.transform = `rotate(${targetDeg}deg)`;

  setTimeout(() => {
    const msgBox = document.getElementById('topWheelResultMsg');
    if (msgBox) {
      msgBox.innerHTML = `🎉 Tebrikler! İlk siparişinize özel <strong>%${data.discount_percent} İNDİRİM</strong> kazandınız! (Kupon: ${escapeHtml(data.discount_code)})`;
      msgBox.style.display = 'block';
    }
    const alertBar = document.getElementById('topWheelAlertBar');
    if (alertBar) alertBar.style.display = 'none';

    const topBtn = document.getElementById('topWheelTriggerBtn');
    if (topBtn) {
      topBtn.classList.add('is-coupon');
      topBtn.innerHTML = `<span>🎁</span><span>%${data.discount_percent} İndirimim</span>`;
    }
    const psdDisc = document.getElementById('psdDiscountStatus');
    if (psdDisc) {
      psdDisc.textContent = `%${data.discount_percent} Aktif (${data.discount_code})`;
    }
    btn.textContent = `✓ %${data.discount_percent} İndiriminiz Hesabınıza Tanımlandı`;
    showToast(`🎉 İlk alışverişinize özel %${data.discount_percent} indirim kazandınız!`);
    recalculateQuote();
  }, 4200);
}

/* ---------------- 8. DARK MODE / LIGHT MODE (SOFT BLACK & BURGUNDY) ---------------- */
function syncThemeButtonUI() {
  const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
  const iconEl = document.getElementById('themeToggleIcon');
  const textEl = document.getElementById('themeToggleText');
  if (iconEl) iconEl.textContent = isDark ? '☀️' : '🌙';
  if (textEl) textEl.textContent = isDark ? 'Açık Mod' : 'Koyu Mod';
}

function toggleSiteTheme() {
  const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
  const nextTheme = isDark ? 'light' : 'dark';
  if (nextTheme === 'dark') {
    document.documentElement.setAttribute('data-theme', 'dark');
  } else {
    document.documentElement.removeAttribute('data-theme');
  }
  try {
    localStorage.setItem('ahm_theme', nextTheme);
  } catch (e) {}
  syncThemeButtonUI();
  showToast(nextTheme === 'dark' ? '🌙 Koyu Mod (Siyah & Bordo) aktif edildi.' : '☀️ Açık Mod aktif edildi.');
}

/* ---------------- 9. PERSONAL ACCOUNT SECTIONS (ORDERS, TICKETS, RSVPS, INVITATIONS) ---------------- */
function switchAccountSection(tabKey) {
  document.querySelectorAll('#accountSectionTabs [data-acc-tab]').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.accTab === tabKey);
  });
  document.querySelectorAll('[id^="acc-panel-"]').forEach(panel => {
    panel.classList.toggle('active', panel.id === `acc-panel-${tabKey}`);
  });
  try {
    const url = new URL(window.location.href);
    url.searchParams.set('sekme', tabKey);
    window.history.replaceState({}, '', url.toString());
  } catch (e) {}
}

function openMyOrderEditModal(ord) {
  document.getElementById('myOrdId').value = ord.id;
  document.getElementById('myOrdTitle').value = ord.title || '';
  document.getElementById('myOrdVenue').value = ord.venue_name || '';
  document.getElementById('myOrdDate').value = ord.event_date || '';
  document.getElementById('myOrdCap').value = ord.guest_capacity || 100;
  document.getElementById('myOrdStatus').value = ord.status || 'Planlamada';
  document.getElementById('myOrdNotes').value = ord.notes || '';
  document.getElementById('myOrderEditModal').classList.add('open');
}

async function submitMyOrderEdit(e) {
  e.preventDefault();
  const id = Number(document.getElementById('myOrdId').value);
  const payload = {
    title: document.getElementById('myOrdTitle').value.trim(),
    venue_name: document.getElementById('myOrdVenue').value.trim(),
    event_date: document.getElementById('myOrdDate').value,
    guest_capacity: Number(document.getElementById('myOrdCap').value),
    status: document.getElementById('myOrdStatus').value,
    notes: document.getElementById('myOrdNotes').value.trim(),
  };
  const res = await fetch(`/api/my/orders/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || 'Sipariş güncellenemedi.');
    return;
  }
  closeModal('myOrderEditModal');
  showToast('Siparişiniz ve tahmini bütçeniz güncellendi!');
  setTimeout(() => { window.location.href = '/hesabim?sekme=siparisler'; }, 550);
}

async function cancelMyOrder(eventId, code) {
  if (!confirm(`${code} kodlu organizasyon siparişinizi iptal etmek istediğinize emin misiniz?`)) return;
  const res = await fetch(`/api/my/orders/${eventId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ status: 'İptal Edildi' }),
  });
  if (res.ok) {
    showToast(`${code} siparişiniz iptal edildi.`);
    setTimeout(() => { window.location.href = '/hesabim?sekme=siparisler'; }, 500);
  }
}

async function deleteMyOrderPermanently(eventId, code) {
  if (!confirm(`${code} sipariş kaydını kalıcı olarak silmek istiyor musunuz?`)) return;
  const res = await fetch(`/api/my/orders/${eventId}`, { method: 'DELETE' });
  if (res.ok) {
    showToast(`${code} kaydı silindi.`);
    setTimeout(() => { window.location.href = '/hesabim?sekme=siparisler'; }, 500);
  }
}

async function submitNewUserTicket(e) {
  e.preventDefault();
  const payload = {
    event_id: Number(document.getElementById('newTicketEventId').value),
    ticket_tier: document.getElementById('newTicketTier').value,
    holder_name: document.getElementById('newTicketHolder').value.trim(),
    seat_count: Number(document.getElementById('newTicketSeats').value || 1),
    seat_note: document.getElementById('newTicketNote').value.trim(),
  };
  const res = await fetch('/api/my/tickets', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || 'Bilet oluşturulamadı.');
    return;
  }
  showToast(`🎟️ ${data.ticket_code} numaralı dijital biletiniz oluşturuldu!`);
  setTimeout(() => { window.location.href = '/hesabim?sekme=biletler'; }, 600);
}

function openMyTicketEditModal(tk) {
  document.getElementById('myTkId').value = tk.id;
  document.getElementById('myTkHolder').value = tk.holder_name || '';
  document.getElementById('myTkSeats').value = tk.seat_count || 1;
  document.getElementById('myTkTier').value = tk.ticket_tier || 'VIP Protokol & Sahne Önü';
  document.getElementById('myTkStatus').value = tk.status || 'Aktif';
  document.getElementById('myTkNote').value = tk.seat_note || '';
  document.getElementById('myTicketEditModal').classList.add('open');
}

async function submitMyTicketEdit(e) {
  e.preventDefault();
  const id = Number(document.getElementById('myTkId').value);
  const payload = {
    holder_name: document.getElementById('myTkHolder').value.trim(),
    seat_count: Number(document.getElementById('myTkSeats').value),
    ticket_tier: document.getElementById('myTkTier').value,
    status: document.getElementById('myTkStatus').value,
    seat_note: document.getElementById('myTkNote').value.trim(),
  };
  const res = await fetch(`/api/my/tickets/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    closeModal('myTicketEditModal');
    showToast('Dijital bilet bilgileriniz güncellendi!');
    setTimeout(() => { window.location.href = '/hesabim?sekme=biletler'; }, 550);
  }
}

async function deleteMyTicket(ticketId, code) {
  if (!confirm(`${code} kodlu biletinizi silmek/iptal etmek istediğinize emin misiniz?`)) return;
  const res = await fetch(`/api/my/tickets/${ticketId}`, { method: 'DELETE' });
  if (res.ok) {
    showToast(`${code} biletiniz silindi.`);
    setTimeout(() => { window.location.href = '/hesabim?sekme=biletler'; }, 500);
  }
}

function openMyRsvpEditModal(rv) {
  document.getElementById('myRvId').value = rv.id;
  document.getElementById('myRvCount').value = rv.attendee_count || 1;
  document.getElementById('myRvStatus').value = rv.attendance_status || 'Katılıyor';
  document.getElementById('myRvNote').value = rv.note || '';
  document.getElementById('myRsvpEditModal').classList.add('open');
}

async function submitMyRsvpEdit(e) {
  e.preventDefault();
  const id = Number(document.getElementById('myRvId').value);
  const payload = {
    attendee_count: Number(document.getElementById('myRvCount').value),
    attendance_status: document.getElementById('myRvStatus').value,
    note: document.getElementById('myRvNote').value.trim(),
  };
  const res = await fetch(`/api/my/rsvps/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    closeModal('myRsvpEditModal');
    showToast('LCV katılım bilgileriniz güncellendi!');
    setTimeout(() => { window.location.href = '/hesabim?sekme=biletler'; }, 550);
  }
}

async function deleteMyRsvp(rsvpId) {
  if (!confirm('Bu LCV davet katılım kaydını silmek istiyor musunuz?')) return;
  const res = await fetch(`/api/my/rsvps/${rsvpId}`, { method: 'DELETE' });
  if (res.ok) {
    showToast('LCV katılım kaydınız silindi.');
    setTimeout(() => { window.location.href = '/hesabim?sekme=biletler'; }, 500);
  }
}

function openMyWeddingEditModal(wi) {
  document.getElementById('myWedId').value = wi.id;
  document.getElementById('myWedBride').value = wi.bride_name || '';
  document.getElementById('myWedGroom').value = wi.groom_name || '';
  document.getElementById('myWedDate').value = wi.wedding_date_text || '';
  document.getElementById('myWedVenue').value = wi.venue_name || '';
  document.getElementById('myWedTheme').value = wi.theme_key || 'ivory';
  document.getElementById('myWedMsg').value = wi.message_text || '';
  document.getElementById('myWeddingEditModal').classList.add('open');
}

async function submitMyWeddingEdit(e) {
  e.preventDefault();
  const id = Number(document.getElementById('myWedId').value);
  const payload = {
    bride_name: document.getElementById('myWedBride').value.trim(),
    groom_name: document.getElementById('myWedGroom').value.trim(),
    wedding_date_text: document.getElementById('myWedDate').value.trim(),
    venue_name: document.getElementById('myWedVenue').value.trim(),
    theme_key: document.getElementById('myWedTheme').value,
    message_text: document.getElementById('myWedMsg').value.trim(),
  };
  const res = await fetch(`/api/my/wedding-invitations/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    closeModal('myWeddingEditModal');
    showToast('Dijital düğün davetiyeniz güncellendi!');
    setTimeout(() => { window.location.href = '/hesabim?sekme=davetiyeler'; }, 550);
  }
}

async function deleteMyWeddingInvitation(invId, code) {
  if (!confirm(`${code} kodlu düğün davetiyesini silmek istiyor musunuz?`)) return;
  const res = await fetch(`/api/my/wedding-invitations/${invId}`, { method: 'DELETE' });
  if (res.ok) {
    showToast(`${code} davetiyesi silindi.`);
    setTimeout(() => { window.location.href = '/hesabim?sekme=davetiyeler'; }, 500);
  }
}

/* ---------------- PAGE INITIALIZATION ---------------- */
document.addEventListener('DOMContentLoaded', () => {
  // Planner initialization if on /planla
  if (document.getElementById('plannerPackageSelect')) {
    const preSlug = window.PRE_SELECTED_CAT_SLUG || 'dugun-nisan';
    const prePkg = window.PRE_SELECTED_PKG_ID || null;
    const btn = document.querySelector(`#plannerCatPills .cat-sel-btn[data-cat-slug="${preSlug}"]`)
      || document.querySelector('#plannerCatPills .cat-sel-btn');
    if (btn) {
      setPlannerCategory(
        Number(btn.dataset.catId),
        btn.dataset.catSlug,
        btn.dataset.catTitle,
        btn,
        prePkg
      );
    }
  }

  // Dashboard table initialization if on /yonetim
  if (document.getElementById('eventsTableBody')) {
    if (Array.isArray(window.INITIAL_EVENTS) && window.INITIAL_EVENTS.length) {
      renderEventsRows(window.INITIAL_EVENTS);
    } else {
      refreshEventsTable();
    }
  }

  // Initialize wedding studio active theme/visual state if present
  const activeThemeBtn = document.querySelector('#wedThemePills .concept-pill-btn.active');
  if (activeThemeBtn) weddingStudioState.theme = activeThemeBtn.dataset.theme;
  const activeVisBtn = document.querySelector('#wedVisualPills .concept-pill-btn.active');
  if (activeVisBtn) weddingStudioState.visual = activeVisBtn.dataset.visual;

  // Sync Dark / Light theme toggle button text & icon
  syncThemeButtonUI();

  // Draw top-bar welcome wheel if present for logged-in user
  drawTopWelcomeWheel();
  if (window.AUTO_ALERT_FIRST_LOGIN_WHEEL) {
    showToast('🎡 Hoş geldiniz! İlk alışverişinize özel Şans Çarkı üst menüde hazır!');
  }

  // Close profile & top wheel dropdowns when clicking outside
  document.addEventListener('click', (ev) => {
    const profWrap = document.getElementById('navProfileWrap');
    if (profWrap && !profWrap.contains(ev.target)) {
      closeNavProfileDropdown();
    }
    const wheelWrap = document.getElementById('topWheelAnchor');
    const alertBar = document.getElementById('topWheelAlertBar');
    if (wheelWrap && !wheelWrap.contains(ev.target) && (!alertBar || !alertBar.contains(ev.target))) {
      closeTopWheelPanel();
    }
  });
});
