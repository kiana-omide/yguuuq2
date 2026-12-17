(() => {
  'use strict';
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const state = { page: 'home', lang: 'fa', ticketCount: 1, filter: 'all', category: 'all' };
  const tg = window.Telegram?.WebApp;
  const demoUser = { first_name: 'کاربر عزیز', username: 'telegram_user' };

  const translations = {
    fa: {
      brandCaption:'اتصال هوشمند، تجربه روان',preview:'پیش‌نمایش',welcomeEyebrow:'پنل اختصاصی شما',hello:'سلام،',welcomeSub:'همه سرویس‌ها و خریدها، یک‌جا و همیشه در دسترس.',heroStatus:'مدیریت سرویس‌های VIVA',heroTitle:'اتصال پایدار،<br>مدیریت ساده‌تر.',heroText:'سرویس خودت را انتخاب کن، وضعیتش را ببین و هر زمان لازم بود تمدیدش کن.',buyNow:'مشاهده سرویس‌ها',overview:'نمای کلی',accountSummary:'خلاصه حساب',demoData:'داده نمونه',activeServices:'سرویس فعال',activeServiceHint:'در این پیش‌نمایش',walletBalance:'موجودی کیف پول',walletHint:'پس از اتصال به Backend',yourService:'سرویس شما',activePlan:'سرویس فعال اخیر',seeAll:'مشاهده همه',demoActive:'نمونه فعال',traffic:'حجم',validity:'اعتبار',sampleUsage:'مصرف نمونه',notSynced:'هنوز به پنل واقعی متصل نیست',myServices:'سرویس‌های من',manageConnections:'مدیریت اتصال‌ها',supportTitle:'پشتیبانی',weAreHere:'کنارت هستیم',yourServices:'اشتراک‌های شما',servicesTitle:'سرویس‌ها',servicesDescription:'وضعیت، حجم و زمان اعتبار سرویس‌ها را مدیریت کن.',all:'همه',active:'فعال',expired:'منقضی',remaining:'باقی‌مانده',used:'مصرف‌شده',demoServiceInfo:'جزئیات نمایشی — بدون اتصال پنل',serviceDemoNote:'این سرویس فقط برای نمایش ظاهر برنامه است. اطلاعات واقعی باید از پنل سرویس دریافت شود.',storeEyebrow:'فروشگاه VIVA',buyTitle:'خرید سرویس',buyDescription:'پلن مناسب خودت را انتخاب یا حجم دلخواهت را مشخص کن.',allPlans:'همه پلن‌ها',popular:'محبوب',economic:'اقتصادی',starterPlan:'شروع',starterDesc:'برای استفاده روزمره',thirtyDays:'۳۰ روز',priceFromServer:'قیمت از سرور دریافت می‌شود',choosePlan:'انتخاب پلن',proPlan:'پیشرفته',proDesc:'برای چند دستگاه شخصی',customVolume:'انتخاب منعطف',customGBTitle:'حجم دلخواه',customGBDesc:'حجم مورد نیازت را وارد کن؛ تعرفه نهایی پس از اتصال کاتالوگ نمایش داده می‌شود.',volumeLabel:'حجم موردنظر',configName:'نام دلخواه سرویس',estimatedPrice:'مبلغ نهایی',pendingPrice:'پس از دریافت تعرفه',continue:'ادامه سفارش',secureCheckout:'قیمت‌گذاری و ثبت سفارش نهایی باید در Backend انجام شود.',personalArea:'فضای شخصی',accountTitle:'حساب کاربری',accountDescription:'تنظیمات و اطلاعات حساب تلگرام شما.',telegramProfile:'پروفایل نمایشی تلگرام',language:'زبان برنامه',contactSupport:'ارتباط با تیم پشتیبانی',privacy:'حریم خصوصی',privacySub:'اطلاعات و شرایط استفاده',accountFooter:'EMAD × VIVA StoreBot · پیش‌نمایش رابط کاربری',helpCenter:'مرکز راهنمایی',supportDescription:'برای پیگیری درخواست‌ها یا ثبت سؤال جدید از این بخش استفاده کن.',newTicket:'＋ ایجاد تیکت جدید',requests:'درخواست‌ها',myTickets:'تیکت‌های من',answered:'پاسخ داده‌شده',demoTicketTitle:'راهنمای اتصال سرویس',demoTicketDescription:'این یک نمونه نمایشی از کارت تیکت است.',sampleTicket:'تیکت نمونه',needHelp:'کمک بیشتری لازم داری؟',contactTeam:'از طریق پشتیبانی رسمی با ما در ارتباط باش.',home:'خانه',buyTab:'خرید',filterEmpty:'در این فیلتر، سرویسی وجود ندارد.',detailTitle:'جزئیات سرویس نمونه',detailBody:'این صفحه فقط نمای رابط کاربری است. لینک اشتراک، QR، میزان مصرف و تاریخ انقضا باید از API پنل واقعی دریافت و مالکیت آن سمت Backend بررسی شود.',copyLink:'کپی لینک نمونه',renew:'تمدید سرویس',buyMore:'افزایش حجم',close:'بستن',demoAction:'این عملیات در پیش‌نمایش شبیه‌سازی شده است و هنوز به پرداخت یا پنل واقعی متصل نیست.',planSelected:'پلن انتخاب شد؛ برای سفارش واقعی باید Backend و درگاه مجاز متصل باشد.',customSelected:'درخواست حجم دلخواه آماده شد؛ مبلغ باید از کاتالوگ سرور محاسبه شود.',ticketCreated:'تیکت نمونه ثبت شد؛ در نسخه متصل، درخواست به سرور ارسال می‌شود.',ticketSubject:'موضوع تیکت',ticketMessage:'متن درخواست',submitTicket:'ثبت تیکت',selectSubject:'موضوع را انتخاب کن',technical:'مشکل فنی',purchase:'خرید و پرداخت',accountIssue:'حساب کاربری',other:'سایر',ticketPlaceholder:'سؤالت را بنویس...',languageChanged:'زبان رابط تغییر کرد.',privacyTitle:'حریم خصوصی و امنیت',privacyBody:'در نسخه نهایی، احراز هویت Mini App باید با اعتبارسنجی initData در Backend انجام شود. اطلاعات حساب، کیف پول و لینک اشتراک نباید فقط بر اساس داده‌های سمت مرورگر نمایش داده شوند.',contactUnavailable:'نشانی پشتیبانی از تنظیمات برنامه دریافت نشده است.',topupDemo:'شارژ کیف پول در این نسخه فقط نمایشی است؛ اتصال پرداخت باید در Backend انجام شود.',nameRequired:'لطفاً نام دلخواه سرویس را وارد کن.',volumeSelected:'حجم انتخاب‌شده',fa:'فارسی',en:'English',ru:'Русский',dataNote:'اطلاعات نمایشی است و از دیتابیس یا پنل سرویس دریافت نشده است.'
    },
    en: {
      brandCaption:'Smart connection, smooth experience',preview:'Preview',welcomeEyebrow:'YOUR PERSONAL DASHBOARD',hello:'Hello,',welcomeSub:'All your services and purchases, in one place.',heroStatus:'VIVA service management',heroTitle:'Stable connection,<br>simpler control.',heroText:'Choose a service, check its status and manage it whenever you need.',buyNow:'Explore services',overview:'OVERVIEW',accountSummary:'Account summary',demoData:'Sample data',activeServices:'Active services',activeServiceHint:'In this preview',walletBalance:'Wallet balance',walletHint:'Available after backend connection',yourService:'YOUR SERVICE',activePlan:'Recent active service',seeAll:'View all',demoActive:'Sample active',traffic:'Traffic',validity:'Validity',sampleUsage:'Sample usage',notSynced:'Not connected to a real panel',myServices:'My services',manageConnections:'Manage connections',supportTitle:'Support',weAreHere:'We are here to help',yourServices:'YOUR SUBSCRIPTIONS',servicesTitle:'Services',servicesDescription:'Manage service status, traffic and validity.',all:'All',active:'Active',expired:'Expired',remaining:'Remaining',used:'Used',demoServiceInfo:'Demo details — no panel connection',serviceDemoNote:'This service is only a UI sample. Real information must come from the service panel.',storeEyebrow:'VIVA STORE',buyTitle:'Buy a service',buyDescription:'Choose a plan or set a custom traffic amount.',allPlans:'All plans',popular:'Popular',economic:'Economy',starterPlan:'Starter',starterDesc:'For everyday use',thirtyDays:'30 days',priceFromServer:'Price will be loaded from server',choosePlan:'Select plan',proPlan:'Advanced',proDesc:'For multiple personal devices',customVolume:'FLEXIBLE OPTION',customGBTitle:'Custom traffic',customGBDesc:'Choose the traffic you need. Final pricing comes from the connected catalog.',volumeLabel:'Traffic amount',configName:'Custom service name',estimatedPrice:'Final amount',pendingPrice:'Waiting for pricing',continue:'Continue',secureCheckout:'Final pricing and order creation must run on the backend.',personalArea:'PERSONAL SPACE',accountTitle:'Account',accountDescription:'Your Telegram account settings and information.',telegramProfile:'Telegram profile preview',language:'App language',contactSupport:'Contact the support team',privacy:'Privacy',privacySub:'Information and terms of use',accountFooter:'EMAD × VIVA StoreBot · UI preview',helpCenter:'HELP CENTER',supportDescription:'Track requests or send a new support question.',newTicket:'＋ Create a ticket',requests:'REQUESTS',myTickets:'My tickets',answered:'Answered',demoTicketTitle:'Service connection guide',demoTicketDescription:'This is a sample support ticket.',sampleTicket:'Sample ticket',needHelp:'Need more help?',contactTeam:'Reach us through official support.',home:'Home',buyTab:'Buy',filterEmpty:'No service found in this filter.',detailTitle:'Demo service details',detailBody:'This is a UI preview only. Subscription URL, QR, usage and expiry must come from the real panel API, with ownership checked by the backend.',copyLink:'Copy sample link',renew:'Renew service',buyMore:'Add traffic',close:'Close',demoAction:'This action is simulated in preview mode and is not connected to payment or a real panel.',planSelected:'Plan selected. Backend and an eligible payment flow are required for real orders.',customSelected:'Custom traffic request prepared. Price must be calculated by the server catalog.',ticketCreated:'Sample ticket added. Connected mode will send it to the server.',ticketSubject:'Ticket subject',ticketMessage:'Message',submitTicket:'Submit ticket',selectSubject:'Choose a subject',technical:'Technical issue',purchase:'Purchase and payment',accountIssue:'Account',other:'Other',ticketPlaceholder:'Write your question...',languageChanged:'Interface language changed.',privacyTitle:'Privacy and security',privacyBody:'In production, Mini App authentication must validate initData on the backend. Account, wallet and subscription links must never rely only on browser data.',contactUnavailable:'Support address is not configured.',topupDemo:'Wallet top-up is preview-only. Payment must be handled by the backend.',nameRequired:'Please enter a custom service name.',volumeSelected:'Selected traffic',fa:'فارسی',en:'English',ru:'Русский',dataNote:'Demo information; not retrieved from the database or service panel.'
    },
    ru: {
      brandCaption:'Умное подключение, удобный опыт',preview:'Предпросмотр',welcomeEyebrow:'ВАША ПАНЕЛЬ',hello:'Здравствуйте,',welcomeSub:'Все ваши сервисы и покупки — в одном месте.',heroStatus:'Управление сервисами VIVA',heroTitle:'Стабильное соединение,<br>простой контроль.',heroText:'Выберите сервис, проверьте статус и управляйте им в любое время.',buyNow:'Посмотреть сервисы',overview:'ОБЗОР',accountSummary:'Сводка аккаунта',demoData:'Пример данных',activeServices:'Активные сервисы',activeServiceHint:'В этом предпросмотре',walletBalance:'Баланс кошелька',walletHint:'После подключения Backend',yourService:'ВАШ СЕРВИС',activePlan:'Последний активный сервис',seeAll:'Все сервисы',demoActive:'Пример активности',traffic:'Трафик',validity:'Срок',sampleUsage:'Пример использования',notSynced:'Нет связи с реальной панелью',myServices:'Мои сервисы',manageConnections:'Управление подключениями',supportTitle:'Поддержка',weAreHere:'Мы поможем',yourServices:'ВАШИ ПОДПИСКИ',servicesTitle:'Сервисы',servicesDescription:'Управляйте статусом, трафиком и сроком действия.',all:'Все',active:'Активные',expired:'Истекшие',remaining:'Осталось',used:'Использовано',demoServiceInfo:'Демо-данные — без подключения панели',serviceDemoNote:'Этот сервис показан только для демонстрации интерфейса. Реальные данные должны поступать из панели.',storeEyebrow:'МАГАЗИН VIVA',buyTitle:'Покупка сервиса',buyDescription:'Выберите тариф или укажите свой объём трафика.',allPlans:'Все тарифы',popular:'Популярный',economic:'Эконом',starterPlan:'Старт',starterDesc:'Для повседневного использования',thirtyDays:'30 дней',priceFromServer:'Цена будет получена с сервера',choosePlan:'Выбрать тариф',proPlan:'Продвинутый',proDesc:'Для нескольких личных устройств',customVolume:'ГИБКИЙ ВАРИАНТ',customGBTitle:'Свой объём',customGBDesc:'Укажите нужный объём. Итоговая цена поступит из каталога.',volumeLabel:'Объём трафика',configName:'Название сервиса',estimatedPrice:'Итоговая сумма',pendingPrice:'Ожидание цены',continue:'Продолжить',secureCheckout:'Цена и создание заказа должны выполняться на Backend.',personalArea:'ЛИЧНЫЙ РАЗДЕЛ',accountTitle:'Аккаунт',accountDescription:'Настройки и данные вашего Telegram-аккаунта.',telegramProfile:'Предпросмотр профиля Telegram',language:'Язык приложения',contactSupport:'Связаться с поддержкой',privacy:'Конфиденциальность',privacySub:'Информация и условия использования',accountFooter:'EMAD × VIVA StoreBot · предпросмотр интерфейса',helpCenter:'ЦЕНТР ПОМОЩИ',supportDescription:'Проверяйте обращения или создайте новый запрос.',newTicket:'＋ Создать обращение',requests:'ОБРАЩЕНИЯ',myTickets:'Мои обращения',answered:'Есть ответ',demoTicketTitle:'Инструкция по подключению',demoTicketDescription:'Это пример карточки обращения.',sampleTicket:'Демо-обращение',needHelp:'Нужна помощь?',contactTeam:'Свяжитесь с нами через официальную поддержку.',home:'Главная',buyTab:'Купить',filterEmpty:'В этом фильтре сервисов нет.',detailTitle:'Детали демо-сервиса',detailBody:'Это только предпросмотр интерфейса. Ссылка подписки, QR, трафик и срок должны поступать из API панели, а Backend должен проверить владельца.',copyLink:'Копировать пример ссылки',renew:'Продлить сервис',buyMore:'Добавить трафик',close:'Закрыть',demoAction:'Действие имитируется в режиме предпросмотра и не связано с оплатой или реальной панелью.',planSelected:'Тариф выбран. Для реального заказа нужны Backend и подходящий платёжный сценарий.',customSelected:'Запрос объёма подготовлен. Цена должна рассчитываться серверным каталогом.',ticketCreated:'Демо-обращение добавлено. В подключённой версии запрос отправится на сервер.',ticketSubject:'Тема обращения',ticketMessage:'Текст обращения',submitTicket:'Отправить',selectSubject:'Выберите тему',technical:'Техническая проблема',purchase:'Покупка и оплата',accountIssue:'Аккаунт',other:'Другое',ticketPlaceholder:'Опишите вопрос...',languageChanged:'Язык интерфейса изменён.',privacyTitle:'Конфиденциальность и безопасность',privacyBody:'В рабочей версии Mini App Backend должен проверять initData. Данные аккаунта, кошелька и ссылки подписки не должны зависеть только от браузера.',contactUnavailable:'Адрес поддержки не настроен.',topupDemo:'Пополнение кошелька доступно только в демо. Оплата должна обрабатываться Backend.',nameRequired:'Введите название сервиса.',volumeSelected:'Выбранный трафик',fa:'فارسی',en:'English',ru:'Русский',dataNote:'Демо-информация; данные не получены из базы или панели сервиса.'
    }
  };

  function t(key) { return translations[state.lang]?.[key] ?? translations.fa[key] ?? key; }
  function showToast(message) {
    const toast = $('#toast'); toast.textContent = message; toast.classList.add('show');
    window.clearTimeout(showToast.timer); showToast.timer = window.setTimeout(() => toast.classList.remove('show'), 2600);
  }
  function showModal(html) {
    $('#modalContent').innerHTML = html;
    const backdrop = $('#modalBackdrop'); backdrop.classList.add('open'); backdrop.setAttribute('aria-hidden', 'false');
  }
  function closeModal() { $('#modalBackdrop').classList.remove('open'); $('#modalBackdrop').setAttribute('aria-hidden', 'true'); }
  function setPage(page) {
    if (!['home','services','buy','account','support'].includes(page)) page = 'home';
    state.page = page;
    $$('.page').forEach(el => el.classList.toggle('active', el.dataset.page === page));
    $$('.tab').forEach(el => el.classList.toggle('selected', el.dataset.tab === page));
    const tabIndex = ['support','services','home','buy','account'].indexOf(page);
    const indicator = $('.tab-indicator');
    indicator.style.transform = `translateX(${tabIndex * -100}%)`;
    window.scrollTo({ top: 0, behavior: 'smooth' });
    try { history.replaceState(null, '', `?tab=${page}`); } catch (_) { /* file:// preview */ }
  }
  function applyLanguage(lang) {
    if (!translations[lang]) return;
    state.lang = lang;
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'fa' ? 'rtl' : 'ltr';
    $$('[data-i18n]').forEach(el => {
      const key = el.dataset.i18n; if (translations[lang][key]) el.innerHTML = translations[lang][key];
    });
    $('#languageValue').textContent = t(lang);
    showToast(t('languageChanged'));
  }
  function chooseLanguage() {
    showModal(`<h2>${t('language')}</h2><p>${t('languageChanged')}</p><div class="modal-actions">${['fa','en','ru'].map(lang => `<button class="outline-btn lang-choice" data-lang="${lang}">${t(lang)}</button>`).join('')}</div>`);
    $$('.lang-choice').forEach(btn => btn.addEventListener('click', () => { closeModal(); applyLanguage(btn.dataset.lang); }));
  }
  function openService() {
    showModal(`<p class="eyebrow">VIVA DEMO</p><h2>${t('detailTitle')}</h2><p>${t('detailBody')}</p><div class="notice-box">${t('dataNote')}</div><div class="modal-actions"><button class="outline-btn" id="copyDemoLink">${t('copyLink')}</button><button class="primary-btn" id="closeServiceModal">${t('close')}</button></div><div class="modal-actions"><button class="outline-btn" data-demo-action>${t('renew')}</button><button class="outline-btn" data-demo-action>${t('buyMore')}</button></div>`);
    $('#copyDemoLink').addEventListener('click', async () => {
      const sample = 'DEMO_ONLY_NOT_A_REAL_SUBSCRIPTION';
      try { await navigator.clipboard.writeText(sample); showToast(t('demoAction')); }
      catch (_) { showToast(t('demoAction')); }
    });
    $('#closeServiceModal').addEventListener('click', closeModal);
    $$('[data-demo-action]').forEach(b => b.addEventListener('click', () => showToast(t('demoAction'))));
  }
  function openTicketForm() {
    showModal(`<p class="eyebrow">VIVA SUPPORT</p><h2>${t('newTicket')}</h2><form class="ticket-form" id="ticketForm"><label class="field-label">${t('ticketSubject')}</label><select id="ticketSubject"><option value="">${t('selectSubject')}</option><option>${t('technical')}</option><option>${t('purchase')}</option><option>${t('accountIssue')}</option><option>${t('other')}</option></select><label class="field-label">${t('ticketMessage')}</label><textarea class="text-field" id="ticketMessage" placeholder="${t('ticketPlaceholder')}" required></textarea><button class="primary-btn full-btn" type="submit">${t('submitTicket')}</button></form><div class="notice-box">${t('demoAction')}</div>`);
    $('#ticketForm').addEventListener('submit', event => {
      event.preventDefault();
      const subject = $('#ticketSubject').value; const message = $('#ticketMessage').value.trim();
      if (!subject || !message) { showToast(t('ticketPlaceholder')); return; }
      state.ticketCount += 1; closeModal(); showToast(t('ticketCreated'));
    });
  }
  function demoOrder(plan) {
    showModal(`<p class="eyebrow">VIVA CHECKOUT</p><h2>${t('planSelected')}</h2><p>${t('demoAction')}</p><div class="notice-box">${t('dataNote')}</div><div class="modal-actions"><button class="primary-btn" id="orderConfirm">${t('close')}</button></div>`);
    $('#orderConfirm').addEventListener('click', closeModal);
  }
  function applyUser() {
    let user = demoUser;
    try {
      if (tg?.initDataUnsafe?.user) user = { ...demoUser, ...tg.initDataUnsafe.user };
    } catch (_) { /* use safe preview identity */ }
    const name = user.first_name || user.username || 'کاربر عزیز';
    $('#userName').textContent = name; $('#profileName').textContent = name;
    $('#profileUsername').textContent = user.username ? `@${user.username}` : t('telegramProfile');
    const initial = [...name][0] || 'V'; $('#userAvatar').textContent = initial; $('#profileAvatar').textContent = initial;
  }

  $$('.tab').forEach(btn => btn.addEventListener('click', () => setPage(btn.dataset.tab)));
  $$('[data-go]').forEach(btn => btn.addEventListener('click', () => setPage(btn.dataset.go)));
  $$('[data-open-service="demo"]').forEach(card => card.addEventListener('click', openService));
  $('#modalClose').addEventListener('click', closeModal);
  $('#modalBackdrop').addEventListener('click', e => { if (e.target === $('#modalBackdrop')) closeModal(); });
  $('#languageButton').addEventListener('click', chooseLanguage);
  $('#languageRow').addEventListener('click', chooseLanguage);
  $('#newTicketButton').addEventListener('click', openTicketForm);
  $('#contactButton').addEventListener('click', () => showToast(t('contactUnavailable')));
  $('#topupButton').addEventListener('click', () => showToast(t('topupDemo')));
  $('#privacyButton').addEventListener('click', () => showModal(`<h2>${t('privacyTitle')}</h2><p>${t('privacyBody')}</p><div class="modal-actions"><button class="primary-btn" id="privacyClose">${t('close')}</button></div>`));
  $('#volumeRange').addEventListener('input', e => { $('#volumeValue').textContent = Number(e.target.value).toLocaleString(state.lang === 'fa' ? 'fa-IR' : state.lang === 'ru' ? 'ru-RU' : 'en-US'); });
  $('#customOrderButton').addEventListener('click', () => {
    const name = $('#configName').value.trim();
    if (!name) { showToast(t('nameRequired')); $('#configName').focus(); return; }
    const gb = $('#volumeRange').value;
    showModal(`<p class="eyebrow">VIVA CUSTOM PLAN</p><h2>${t('volumeSelected')}: ${gb} GB</h2><p>${t('configName')}: <b>${escapeHtml(name)}</b></p><p>${t('customSelected')}</p><div class="notice-box">${t('dataNote')}</div><div class="modal-actions"><button class="primary-btn" id="customClose">${t('close')}</button></div>`);
    $('#customClose').addEventListener('click', closeModal);
  });
  $$('.choose-plan').forEach(btn => btn.addEventListener('click', () => demoOrder(btn.dataset.plan)));
  $$('.filter-chip').forEach(btn => btn.addEventListener('click', () => {
    $$('.filter-chip').forEach(b => b.classList.toggle('selected', b === btn)); state.filter = btn.dataset.filter;
    const card = $('.service-list-card'); card.style.display = state.filter === 'expired' ? 'none' : '';
    const empty = $('.empty-note'); empty.style.display = state.filter === 'expired' ? 'flex' : 'none';
    if (state.filter === 'expired') empty.querySelector('p').textContent = t('filterEmpty'); else empty.querySelector('p').textContent = t('serviceDemoNote');
  }));
  $$('.category-chip').forEach(btn => btn.addEventListener('click', () => {
    $$('.category-chip').forEach(b => b.classList.toggle('selected', b === btn));
    state.category = btn.dataset.category;
    $$('.product-card').forEach(card => card.style.display = state.category === 'all' || card.dataset.category === state.category ? '' : 'none');
  }));
  $('#demoTicket').addEventListener('click', () => showToast(t('demoAction')));
  document.addEventListener('click', event => {
    const close = event.target.closest('#privacyClose'); if (close) closeModal();
  });
  function escapeHtml(value) { return value.replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char])); }

  try {
    if (tg) { tg.ready(); tg.expand(); if (tg.setHeaderColor) tg.setHeaderColor('#0b1020'); if (tg.setBackgroundColor) tg.setBackgroundColor('#0b1020'); }
  } catch (_) { /* Browser simulator fallback */ }
  applyUser();
  const initialTab = new URLSearchParams(location.search).get('tab') || tg?.initDataUnsafe?.start_param || 'home';
  setPage(initialTab);
})();
