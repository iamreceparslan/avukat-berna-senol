const PHONE = '905074961389';
const wa = text => window.open('https://wa.me/' + PHONE + '?text=' + encodeURIComponent(text), '_blank', 'noopener');
// Türkiye telefon numarası: 05xx xxx xx xx (boşluk, tire, +90 kabul edilir)
const validPhone = t => /^(\+?90|0)?5\d{9}$/.test(t.replace(/[\s\-()]/g, '')) || /^(\+?90|0)?[2-4]\d{9}$/.test(t.replace(/[\s\-()]/g, ''));

// Mobil menü
const toggle = document.querySelector('.nav-toggle');
const nav = document.querySelector('.nav');
if (toggle && nav) {
  toggle.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    toggle.setAttribute('aria-expanded', open);
  });
  nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
    nav.classList.remove('open');
    toggle.setAttribute('aria-expanded', 'false');
  }));
}

// Yıl
const y = document.getElementById('year');
if (y) y.textContent = new Date().getFullYear();

// Ana sayfa: hızlı yönlendirme kartı -> ilgili alanın ön değerlendirme bölümüne gider
const quick = document.getElementById('quick-form');
if (quick) quick.addEventListener('submit', e => {
  e.preventDefault();
  const v = quick.querySelector('select').value;
  if (v) location.href = 'calisma-alanlari/' + v + '.html#degerlendirme';
});

// Ana sayfa iletişim formu -> WhatsApp
const form = document.getElementById('contact-form');
if (form) form.addEventListener('submit', e => {
  e.preventDefault();
  const d = new FormData(form);
  const msg = form.querySelector('.form__msg');
  const ad = (d.get('ad') || '').trim(), tel = (d.get('telefon') || '').trim();
  msg.className = 'form__msg';
  if (!ad || !tel) { msg.textContent = 'Lütfen ad soyad ve telefon alanlarını doldurun.'; msg.classList.add('error'); return; }
  if (!validPhone(tel)) { msg.textContent = 'Lütfen geçerli bir telefon numarası girin (ör. 0532 123 45 67).'; msg.classList.add('error'); return; }
  if (!d.get('konu')) { msg.textContent = 'Lütfen hukuki konuyu seçin.'; msg.classList.add('error'); return; }
  if (!d.get('kvkk')) { msg.textContent = 'Devam etmek için KVKK metnini onaylayın.'; msg.classList.add('error'); return; }
  wa(`Merhaba, web sitesi üzerinden ön görüşme talebi:\nAd Soyad: ${ad}\nTelefon: ${tel}\nKonu: ${d.get('konu')}\nMesaj: ${(d.get('mesaj') || '-').trim()}`);
  msg.textContent = 'Talebiniz WhatsApp üzerinden iletilmek üzere hazırlandı. Teşekkürler!';
  msg.classList.add('ok');
  form.reset();
});

// Ana sayfa: Hukuki Bilgi Rehberi modal okuyucu
const GUIDES = {
  anlasmali: {
    tag: 'Aile Hukuku · TMK 166/3',
    title: 'Anlaşmalı Boşanmada Protokol Hazırlarken Nelere Dikkat Edilmeli?',
    href: 'calisma-alanlari/bosanma-ve-aile-hukuku.html#degerlendirme',
    cta: 'Aile Hukuku Ön Değerlendirmesi →',
    body: `
      <p>Türk Medeni Kanunu m. 166/3 uyarınca anlaşmalı boşanma yoluna gidebilmek için evliliğin en az bir yıl sürmüş olması ve eşlerin boşanmanın tüm mali ve çocuklara ilişkin sonuçlarında anlaşmış olması gerekir.</p>
      <ul>
        <li><strong>Velayet ve kişisel ilişki:</strong> Müşterek çocuk varsa velayetin kimde kalacağı ile diğer ebeveynin görüş gün ve saatleri açıkça yazılmalıdır.</li>
        <li><strong>Nafaka ve tazminat:</strong> İştirak nafakası, yoksulluk nafakası ve maddi-manevi tazminat taleplerinin tutarları veya karşılıklı feragat beyanları net olmalıdır.</li>
        <li><strong>Mal paylaşımı:</strong> Taşınmaz, araç veya banka birikimlerine ilişkin anlaşma maddeleri ileride yeni bir dava doğurmayacak şekilde düzenlenmelidir.</li>
      </ul>
      <p>Belirsiz veya eksik ifadeler içeren protokoller hakimin müdahalesine ya da kesinleşme sonrası yeni uyuşmazlıklara yol açabilir.</p>
    `
  },
  izale: {
    tag: 'Gayrimenkul · TMK 698',
    title: 'Hisseli Tapuda Ortaklığın Giderilmesi ve Zorunlu Arabuluculuk',
    href: 'calisma-alanlari/ortakligin-giderilmesi-izale-i-suyu.html#degerlendirme',
    cta: 'İzale-i Şuyu Ön Değerlendirmesi →',
    body: `
      <p>Paylı veya elbirliği mülkiyetine konu bir taşınmazda paydaşlar anlaşarak satış veya paylaşım yapamıyorsa ortaklığın giderilmesi (izale-i şuyu) gündeme gelir.</p>
      <ul>
        <li><strong>Zorunlu arabuluculuk:</strong> 1 Eylül 2023 itibarıyla ortaklığın giderilmesi davası açılmadan önce arabuluculuğa başvurmak dava şartıdır.</li>
        <li><strong>Muhdesat iddiası:</strong> Taşınmaz üzerinde belirli bir paydaş tarafından yapılmış bina, tesis veya dikilmiş ağaç varsa bunun tespiti ayrıca önem taşır.</li>
        <li><strong>Paydaşların tamamı:</strong> Tüm tapu malikleri ve vefat etmiş paydaşların mirasçıları taraf olarak yer almalıdır.</li>
      </ul>
      <p>Hazırlık aşamasında tapu kaydı ve veraset belgelerinin eksiksiz incelenmesi hak kaybı yaşanmasını önler.</p>
    `
  },
  icra: {
    tag: 'İcra Hukuku · İİK 62, 168',
    title: 'Ödeme Emri Tebliğ Edildiğinde Kritik Süreler',
    href: 'calisma-alanlari/icra-ve-iflas-hukuku.html#degerlendirme',
    cta: 'İcra Hukuku Ön Değerlendirmesi →',
    body: `
      <p>İcra dairesinden ödeme emri tebliğ alındığında sürenin başlangıcı tebligat tarihidir ve bu süreler hak düşürücü niteliktedir.</p>
      <ul>
        <li><strong>İlamsız takip (Genel haciz):</strong> Ödeme emrinin tebliğinden itibaren 7 gün içinde icra dairesine itiraz edilebilir.</li>
        <li><strong>Kambiyo senedi (Çek / Bono):</strong> Ödeme emrine itiraz süresi tebliğden itibaren 5 gündür ve itiraz icra mahkemesine yapılır.</li>
        <li><strong>Süre kaçırılırsa:</strong> Takip kesinleşir; maaş, banka hesabı, araç ve taşınmazlar üzerinde haciz işlemi uygulanabilir.</li>
      </ul>
      <p>Tebligat zarfı üzerindeki teslim tarihini mutlaka saklayarak gecikmeden hukuki değerlendirme almanız önemlidir.</p>
    `
  },
  is: {
    tag: 'İş Hukuku · İş K. 20',
    title: 'İşten Çıkarıldıktan Sonra İlk 1 Ay Neden Önemli?',
    href: 'calisma-alanlari/is-hukuku.html#degerlendirme',
    cta: 'İş Hukuku Ön Değerlendirmesi →',
    body: `
      <p>İş sözleşmesi feshedilen işçi, feshin geçersizliğini ileri sürerek işe iade talep etmek istiyorsa öncelikle zorunlu arabuluculuğa başvurmalıdır.</p>
      <ul>
        <li><strong>1 aylık süre:</strong> Fesih bildiriminin tebliğinden itibaren 1 ay içinde arabulucuya başvurulmalıdır.</li>
        <li><strong>2 haftalık dava süresi:</strong> Arabuluculukta anlaşma sağlanamazsa son tutanaktan itibaren 2 hafta içinde iş mahkemesinde dava açılabilir.</li>
        <li><strong>Temel şartlar:</strong> İşyerinde en az 30 işçi çalışması, en az 6 aylık kıdem ve belirsiz süreli iş sözleşmesi aranır.</li>
      </ul>
      <p>Kıdem, ihbar, fazla mesai ve yıllık izin alacakları için de dava öncesi arabuluculuk zorunludur. Bu alacaklarda zamanaşımı süresi 5 yıldır.</p>
    `
  },
  kira: {
    tag: 'Kira Hukuku · TBK 315',
    title: 'Kirayı Ödemeyen Kiracıya Karşı İzlenebilecek Yollar',
    href: 'calisma-alanlari/kira-hukuku.html#degerlendirme',
    cta: 'Kira Hukuku Ön Değerlendirmesi →',
    body: `
      <p>Kira bedelinin ödenmemesi, kiraya veren açısından hem alacak tahsili hem de tahliye imkânı doğurabilir.</p>
      <ul>
        <li><strong>Örnek 13 ödeme emri:</strong> Tahliye talepli icra takibinde kiracıya ödeme için 30 gün süre verilir. Ödeme yapılmazsa icra mahkemesinden tahliye istenebilir.</li>
        <li><strong>İki haklı ihtar:</strong> Aynı kira yılı içinde kirayı ödemediği için iki kez haklı ihtara neden olan kiracıya karşı, süre sonunda tahliye davası açılabilir.</li>
        <li><strong>Arabuluculuk:</strong> 1 Eylül 2023'ten itibaren kira uyuşmazlıklarında dava açmadan önce arabuluculuk zorunludur. İlamsız icra yoluyla tahliye bunun dışındadır.</li>
      </ul>
      <p>Kira sözleşmesi, ödeme dekontları ve ihtarnameler sürecin temel belgeleridir.</p>
    `
  },
  sigorta: {
    tag: 'Sigorta Hukuku · KTK 97',
    title: 'Trafik Kazası Sonrası Araç Değer Kaybı Nasıl Talep Edilir?',
    href: 'calisma-alanlari/sigorta-hukuku.html#degerlendirme',
    cta: 'Sigorta Hukuku Ön Değerlendirmesi →',
    body: `
      <p>Trafik kazasında aracı hasar gören taraf, onarımdan sonra aracın piyasa değerinde oluşan düşüşü karşı tarafın zorunlu trafik sigortasından talep edebilir.</p>
      <ul>
        <li><strong>Yazılı başvuru:</strong> Dava açmadan veya Sigorta Tahkim Komisyonu'na gitmeden önce sigorta şirketine yazılı başvuru yapılması zorunludur (KTK 97).</li>
        <li><strong>15 günlük süre:</strong> Şirket 15 gün içinde yanıt vermez veya talebi kısmen ya da tamamen reddederse tahkim veya dava yoluna gidilebilir.</li>
        <li><strong>Belgeler:</strong> Kaza tespit tutanağı, ekspertiz raporu, onarım faturaları, ruhsat ve poliçe bilgileri hazırlanmalıdır.</li>
      </ul>
      <p>Trafik kazasından doğan tazminat talepleri, zararın ve sorumlunun öğrenilmesinden itibaren 2 yıl, her halde kaza tarihinden itibaren 10 yıl içinde zamanaşımına uğrar (KTK 109).</p>
    `
  }
};

const modal = document.getElementById('guide-modal');
if (modal) {
  const mTag = document.getElementById('guide-modal-tag');
  const mTitle = document.getElementById('guide-modal-title');
  const mBody = document.getElementById('guide-modal-body');
  const mCta = document.getElementById('guide-modal-cta');
  const closeModal = () => modal.close();

  document.querySelectorAll('[data-guide]').forEach(btn => {
    btn.addEventListener('click', () => {
      const g = GUIDES[btn.dataset.guide];
      if (!g) return;
      mTag.textContent = g.tag;
      mTitle.textContent = g.title;
      mBody.innerHTML = g.body;
      mCta.href = g.href;
      mCta.textContent = g.cta;
      modal.showModal();
    });
  });

  modal.querySelector('.guide-modal__close').addEventListener('click', closeModal);
  modal.querySelector('.guide-modal__dismiss').addEventListener('click', closeModal);
  modal.addEventListener('click', e => { if (e.target === modal) closeModal(); });
}

// Ön değerlendirme sihirbazı
document.querySelectorAll('.wizard').forEach(w => {
  const steps = [...w.querySelectorAll('.wizard__step')];
  const bar = w.querySelector('.wizard__bar span');
  const back = w.querySelector('.wizard__back'), next = w.querySelector('.wizard__next'), send = w.querySelector('.wizard__send');
  const msg = w.querySelector('.form__msg');
  const warn = w.querySelector('.wizard__warn');
  let i = 0;

  const show = n => {
    i = n;
    steps.forEach((s, k) => s.hidden = k !== i);
    bar.style.width = ((i + 1) / steps.length * 100) + '%';
    back.hidden = i === 0;
    next.hidden = i === steps.length - 1;
    send.hidden = i !== steps.length - 1;
    msg.textContent = '';
  };
  const err = t => { msg.className = 'form__msg error'; msg.textContent = t; };
  const picked = () => steps[i].querySelector('input[type=radio]:checked');

  // Seçim yapılınca otomatik ilerle
  steps.forEach((s, k) => s.addEventListener('change', ev => {
    if (ev.target.type !== 'radio') return;
    if (ev.target.name === 'aciliyet') warn.hidden = ev.target.dataset.urgent !== 'true';
    if (k < steps.length - 1) setTimeout(() => show(k + 1), 220);
  }));
  next.addEventListener('click', () => { if (!picked()) return err('Lütfen bir seçenek işaretleyin.'); show(i + 1); });
  back.addEventListener('click', () => show(i - 1));

  w.addEventListener('submit', e => {
    e.preventDefault();
    const d = new FormData(w);
    const ad = (d.get('ad') || '').trim(), tel = (d.get('telefon') || '').trim();
    if (!ad || !tel) return err('Lütfen ad soyad ve telefon alanlarını doldurun.');
    if (!validPhone(tel)) return err('Lütfen geçerli bir telefon numarası girin (ör. 0532 123 45 67).');
    if (!d.get('kvkk')) return err('Devam etmek için KVKK metnini onaylayın.');
    wa(`Merhaba, web sitesi üzerinden ön değerlendirme talebi:\n` +
       `Alan: ${w.dataset.area}\nDurum: ${d.get('durum')}\nAşama: ${d.get('asama')}\nAciliyet: ${d.get('aciliyet')}\n` +
       `Ad Soyad: ${ad}\nTelefon: ${tel}\nNot: ${(d.get('mesaj') || '-').trim()}`);
    w.reset(); show(0);
    msg.className = 'form__msg ok';
    msg.textContent = 'Talebiniz WhatsApp üzerinden iletilmek üzere hazırlandı. Teşekkürler!';
  });
});

// 3D eğilme (tilt) efekti: yalnızca fareli cihazlarda ve hareket azaltma kapalıyken
if (matchMedia('(hover: hover) and (pointer: fine)').matches && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.querySelectorAll('.card, .post, .pillar, .stat').forEach(el => {
    el.classList.add('tilt');
    let frame = 0;
    el.addEventListener('pointermove', e => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const r = el.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
        el.style.transition = 'transform .08s linear, box-shadow .24s ease, border-color .24s ease';
        el.style.transform = `perspective(900px) rotateX(${(-y * 7).toFixed(2)}deg) rotateY(${(x * 9).toFixed(2)}deg) translateY(-4px)`;
        el.style.setProperty('--mx', ((x + 0.5) * 100).toFixed(1) + '%');
        el.style.setProperty('--my', ((y + 0.5) * 100).toFixed(1) + '%');
      });
    });
    el.addEventListener('pointerleave', () => {
      cancelAnimationFrame(frame);
      el.style.transition = '';
      el.style.transform = '';
    });
  });
}

// ---------- Okuma ilerleme çubuğu + kaydırınca küçülen başlık ----------
(() => {
  const bar = document.querySelector('.progress span');
  const header = document.querySelector('.header');
  let ticking = false;
  const update = () => {
    ticking = false;
    const max = document.documentElement.scrollHeight - innerHeight;
    if (bar) bar.style.transform = `scaleX(${max > 0 ? Math.min(1, scrollY / max) : 0})`;
    if (header) header.classList.toggle('is-scrolled', scrollY > 40);
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  update();
})();

const calmMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---------- Kaydırınca beliren öğeler ----------
if (!calmMotion && 'IntersectionObserver' in window) {
  const sel = '.section__head, .card, .post, .pillar, .gavel-panel, .stat, .trust-item, .faq details, .checklist li, .deadlines tr, .contact__info, .form, .approach__sticky > *, .others, .sources';
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target;
    el.classList.add('rv-in');
    io.unobserve(el);
    // Animasyon bitince geçişleri temizle: kartların hover/tilt tepkisi hızlı kalsın
    setTimeout(() => { el.classList.remove('rv', 'rv-in'); el.style.transitionDelay = ''; }, 1400);
  }), { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });

  const groups = new Map();
  document.querySelectorAll(sel).forEach(el => {
    if (el.getBoundingClientRect().top < innerHeight * 0.92) return; // ilk ekranda görünenleri gizleme
    const i = groups.get(el.parentElement) || 0;
    groups.set(el.parentElement, i + 1);
    el.style.transitionDelay = `${Math.min(i, 6) * 80}ms`;
    el.classList.add('rv');
    io.observe(el);
  });
}

// ---------- Rakamların sayarak gelmesi (alan sayfaları) ----------
(() => {
  const stats = document.querySelectorAll('.stat strong');
  if (!stats.length || calmMotion || !('IntersectionObserver' in window)) return;
  const fmt = (n, dec) => n.toLocaleString('tr-TR', { minimumFractionDigits: dec, maximumFractionDigits: dec });
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    io.unobserve(e.target);
    const el = e.target, text = el.textContent.trim();
    const m = text.match(/^(%?)(\d{1,3}(?:\.\d{3})*|\d+)(?:,(\d+))?(.*)$/);
    if (!m || /\d/.test(m[4])) return; // "1 Eylül 2023" gibi metinlere dokunma
    const [, pre, intPart, decPart = '', post] = m;
    const target = parseFloat(intPart.replace(/\./g, '') + (decPart ? '.' + decPart : ''));
    const dec = decPart.length, start = performance.now(), dur = 1400;
    const step = now => {
      const k = Math.min(1, (now - start) / dur), eased = 1 - Math.pow(1 - k, 3);
      el.textContent = pre + fmt(target * eased, dec) + post;
      if (k < 1) requestAnimationFrame(step); else el.textContent = text;
    };
    requestAnimationFrame(step);
  }), { threshold: 0.6 });
  stats.forEach(s => io.observe(s));
})();
