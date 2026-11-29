#!/usr/bin/env python3
"""Builds en/index.html from index.html (the Russian page is the source).
After any edit to index.html run:  python3 tools/build_en.py
If a Russian phrase was changed, update its pair below; the script stops on anything it can't find
and refuses to write a page that still contains Cyrillic."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
s = (root / 'index.html').read_text(encoding='utf-8')

BR = '<span class="ln">_____</span>beyond<span class="ln">_</span>'
PAIRS = [
 # head
 ('<html lang="ru">', '<html lang="en">'),
 ('<title>_____beyond_ · Елена Шадрина</title>', '<title>_____beyond_ · Elena Shadrina</title>'),
 ('content="Елена Шадрина — фотограф в Таиланде. Свадьбы, пары, женские портреты, семьи. Цифра и плёнка. Паттайя, Бангкок, Пхукет, острова."',
  'content="Elena Shadrina is a photographer in Thailand. Weddings, couples, women\'s portraits, families. Digital and film. Pattaya, Bangkok, Phuket and the islands."'),
 ('content="_____beyond_ · фотограф Елена Шадрина"', 'content="_____beyond_ · photographer Elena Shadrina"'),
 ('content="Свадьбы, пары, женские и семейные съёмки в Таиланде. Цифра и плёнка."', 'content="Weddings, couples, women\'s and family photo sessions in Thailand. Digital and film."'),
 # header
 ('aria-label="Разделы"', 'aria-label="Sections"'),
 ('<a href="#about">Обо мне</a>', '<a href="#about">About</a>'),
 ('<a href="#portfolio">Портфолио</a>', '<a href="#portfolio">Portfolio</a>'),
 ('<a href="#prices">Услуги и цены</a>', '<a href="#prices">Services &amp; prices</a>'),
 ('<a href="#reviews">Отзывы</a>', '<a href="#reviews">Reviews</a>'),
 ('<a href="#contact">Контакты</a>', '<a href="#contact">Contact</a>'),
 ('<a href="/" lang="ru" hreflang="ru" aria-current="page">RU</a><a href="/en/" lang="en" hreflang="en">EN</a>',
  '<a href="/" lang="ru" hreflang="ru">RU</a><a href="/en/" lang="en" hreflang="en" aria-current="page">EN</a>'),
 ('<a class="btn" href="#contact">Записаться</a>', '<a class="btn" href="#contact">Book</a>'),
 ('aria-controls="nav">Меню</button>', 'aria-controls="nav">Menu</button>'),
 # hero
 ('<span>Фотограф</span><span>Таиланд</span><span>Цифра + плёнка</span>', '<span>Photographer</span><span>Thailand</span><span>Digital + film</span>'),
 ('aria-label="Елена Шадрина"><span>Е</span><span>Л</span><span>Е</span><span>Н</span><span>А</span><i></i><span>Ш</span><span>А</span><span>Д</span><span>Р</span><span>И</span><span>Н</span><span>А</span>',
  'aria-label="Elena Shadrina"><span>E</span><span>L</span><span>E</span><span>N</span><span>A</span><i></i><span>S</span><span>H</span><span>A</span><span>D</span><span>R</span><span>I</span><span>N</span><span>A</span>'),
 ('Разные истории. Один взгляд.', 'Different stories. One vision.'),
 ('Снимаю на цифру и плёнку, работаю с разными историями и людьми. Мне важно показать не только то, как вы выглядите, но и сохранить то, какие вы.',
  'I shoot on digital and film and work with all kinds of stories and people. What matters to me is showing not only how you look, but keeping who you are.'),
 ('</b> всегда немного больше, чем просто фотография.', '</b> is always a little more than just a photograph.'),
 ('>Забронировать дату<', '>Book a date<'),
 ('>Смотреть работы<', '>See my work<'),
 # strip
 ('<span>Свадьбы</span><b>•</b><span>Пары</span><b>•</b><span>Женские портреты</span><b>•</b><span>Семьи</span><b>•</b><span>Беременные</span><b>•</b><span>Плёнка</span><b>•</b><span>Паттайя · Бангкок · Пхукет · Ко Лан · Самет</span>',
  '<span>Weddings</span><b>•</b><span>Couples</span><b>•</b><span>Women\'s portraits</span><b>•</b><span>Families</span><b>•</b><span>Maternity</span><b>•</b><span>Film</span><b>•</b><span>Pattaya · Bangkok · Phuket · Koh Larn · Koh Samet</span>'),
 # about
 ('<span class="mono">Обо мне</span><h2>Привет, я Лена</h2>', '<span class="mono">About me</span><h2>Hi, I\'m Lena</h2>'),
 ('alt="Елена Шадрина, фотограф"', 'alt="Elena Shadrina, photographer"'),
 ('Мне важна не идеальность, а искренность.', 'Sincerity matters to me more than perfection.'),
 ('В 2023 году мы переехали в Таиланд, и здесь началась моя история с фотографией. Я изучала цифровую и плёночную съёмку, пробовала разные направления и постепенно нашла собственный стиль.',
  'In 2023 we moved to Thailand, and that is where my story with photography began. I studied digital and film photography, tried different genres and gradually found my own style.'),
 (BR + ' для меня про отсутствие границ и рамок. Я не ограничиваю себя одним жанром: снимаю свадебные истории, женские портреты, пары, семьи и моменты из повседневной жизни, на цифру и на плёнку.',
  'To me, ' + BR + ' is about having no borders and no frames. I don\'t limit myself to one genre: I shoot weddings, women\'s portraits, couples, families and everyday moments, on digital and on film.'),
 ('Чаще всего я работаю в Паттайе, Бангкоке и на островах Ко Лан и Самет. Открыта к съёмкам в других городах и странах.',
  'Most often I work in Pattaya, Bangkok and on the islands of Koh Larn and Koh Samet. I\'m open to shoots in other cities and countries.'),
 ('<b>2 формата</b><span>цифра и плёнка</span>', '<b>2 formats</b><span>digital and film</span>'),
 ('<b>14 дней</b><span>до готовой галереи</span>', '<b>14 days</b><span>to your finished gallery</span>'),
 ('<h3>Вы остаётесь собой</h3><p>Я не пытаюсь вас изменить. Показываю такими, какие вы есть: с характером, эмоциями и привычками.</p>',
  '<h3>You stay yourself</h3><p>I don\'t try to change you. I show you as you are: with your character, emotions and habits.</p>'),
 ('<h3>История, а не позы</h3><p>Съёмка строится от вас. Одежда и образы такие, в которых вам удобно, без попытки сыграть чужую роль.</p>',
  '<h3>Stories, not poses</h3><p>The shoot is built around you. Clothes and looks you feel comfortable in, with no need to play someone else\'s role.</p>'),
 ('<h3>Честная обработка</h3><p>Авторский цвет и лёгкая ретушь. Без пластики и изменения черт, чтобы через годы вы узнавали себя.</p>',
  '<h3>Honest editing</h3><p>Signature colour and light retouching. No reshaping and no changing your features, so years from now you still recognise yourself.</p>'),
 # portfolio
 ('<span class="mono">Контактный лист · 2025–2026</span><h2>Портфолио</h2>', '<span class="mono">Contact sheet · 2025–2026</span><h2>Portfolio</h2>'),
 # prices
 ('<span class="mono">Услуги и цены · в батах</span><h2>Съёмки</h2>', '<span class="mono">Services &amp; prices · in baht</span><h2>Sessions</h2>'),
 ('Выезд за пределы Паттайи оплачивается отдельно. Оплатить можно и в рублях по курсу.', 'Travel outside Pattaya is charged separately. Payment in rubles at the current rate is also possible.'),
 ('<h3>Цифра + плёнка</h3><span class="tag mono">1,5 часа</span>', '<h3>Digital + film</h3><span class="tag mono">1.5 hours</span>'),
 ('<h3>Цифра</h3><span class="tag mono">1 час</span>', '<h3>Digital</h3><span class="tag mono">1 hour</span>'),
 ('<h3>Плёнка</h3><span class="tag mono">1 час</span>', '<h3>Film</h3><span class="tag mono">1 hour</span>'),
 ('<h3>Экспресс · цифра</h3>', '<h3>Express · digital</h3>'),
 ('<h3>Экспресс · плёнка</h3>', '<h3>Express · film</h3>'),
 ('30–40 минут · только Паттайя', '30–40 minutes · Pattaya only'),
 ('<h3>Свадьба</h3><span class="tag mono">от 2 часов · весь день</span>', '<h3>Wedding</h3><span class="tag mono">from 2 hours · full day</span>'),
 ('<li>консультация и подготовка</li>', '<li>consultation and preparation</li>'),
 ('<li>подбор локаций</li>', '<li>location scouting</li>'),
 ('<li>подбор локации</li>', '<li>choosing a location</li>'),
 ('<li>авторская обработка</li>', '<li>signature editing</li>'),
 ('<li>от 50 фотографий</li>', '<li>50+ photos</li>'),
 ('<li>от 30 плёночных кадров</li>', '<li>30+ film frames</li>'),
 ('<li>от 50 цифровых и 10–15 плёночных</li>', '<li>50+ digital and 10–15 film frames</li>'),
 ('<li>от 30 фотографий</li>', '<li>30+ photos</li>'),
 ('<li>от 15 плёночных кадров</li>', '<li>15+ film frames</li>'),
 ('<li>помощь с локациями и таймингом</li>', '<li>help with locations and timing</li>'),
 ('<li>авторский отбор и цвет</li>', '<li>curated selection and colour</li>'),
 ('<li>онлайн-галерея</li>', '<li>online gallery</li>'),
 ('<li>плёнку можно добавить отдельно</li>', '<li>film can be added separately</li>'),
 ('<small>฿ / час</small>', '<small>฿ / hour</small>'),
 ('Дата бронируется после предоплаты 2 000 ฿.', 'Your date is booked once a 2,000 ฿ deposit is paid.'),
 ('Готовые фото приходят в личной онлайн-галерее через 14 рабочих дней, свадьбы до 1 месяца.', 'Finished photos arrive in a private online gallery within 14 working days, weddings within 1 month.'),
 ('Итоговую серию отбираю сама. Кадр будет цветным или чёрно-белым по моему видению, без дублей.', 'I select the final series myself. Each frame is colour or black and white as I see it, with no duplicates.'),
 ('RAW-файлы (исходники) не передаются.', 'RAW files (originals) are not provided.'),
 # steps
 ('<span class="mono">Как проходит запись</span><h2>Четыре шага</h2>', '<span class="mono">How booking works</span><h2>Four steps</h2>'),
 ('<span class="mono">Шаг 1</span><h3>Пишете мне</h3><p>В Telegram, WhatsApp или директ. Расскажите дату, город и какую съёмку хотите.</p>',
  '<span class="mono">Step 1</span><h3>Message me</h3><p>On Telegram, WhatsApp or Instagram. Tell me the date, the city and what kind of shoot you\'d like.</p>'),
 ('<span class="mono">Шаг 2</span><h3>Бронь даты</h3><p>Предоплата 2 000 ฿, можно в рублях. После этого дата закреплена за вами.</p>',
  '<span class="mono">Step 2</span><h3>Book the date</h3><p>A 2,000 ฿ deposit, rubles are fine too. After that the date is yours.</p>'),
 ('<span class="mono">Шаг 3</span><h3>Подготовка</h3><p>Обсуждаем идеи, образы и локацию, подбираем время под мягкий свет.</p>',
  '<span class="mono">Step 3</span><h3>Preparation</h3><p>We talk through ideas, looks and the location, and pick a time with soft light.</p>'),
 ('<span class="mono">Шаг 4</span><h3>Галерея</h3><p>Через 14 рабочих дней присылаю ссылку на вашу личную онлайн-галерею.</p>',
  '<span class="mono">Step 4</span><h3>Gallery</h3><p>Within 14 working days I send you a link to your private online gallery.</p>'),
 # reviews
 ('<span class="mono">Отзывы</span><h2>Что говорят</h2>', '<span class="mono">Reviews</span><h2>Kind words</h2>'),
 ('Это была моя мечта: прилететь в Таиланд и побывать на съёмке у Лены. Результат превзошёл ожидания. До сих пор смотрю на фотографии и не верю, что я такая красивая.',
  'It was my dream to fly to Thailand and have a shoot with Lena. The result exceeded my expectations. I still look at the photos and can\'t believe I\'m that beautiful.'),
 ('Лика · портрет', 'Lika · portrait'),
 ('Мне очень понравилось совмещение цифры и плёнки. Лёгкие, эмоциональные фотографии, которые я буду пересматривать снова и снова.',
  'I loved the mix of digital and film. Light, emotional photos I\'ll come back to again and again.'),
 ('Анастасия · свадьба', 'Anastasia · wedding'),
 ('Получилось по-нашему, по-настоящему, душевно, без постановки. Ровно так, как мы хотели запечатлеть нашу историю.',
  'It turned out just like us: real, heartfelt, nothing staged. Exactly how we wanted our story to be captured.'),
 ('Инна · семья', 'Inna · family'),
 # places
 ('>Где снимаю<', '>Where I shoot<'),
 ('<span>Паттайя</span><span>Бангкок</span><span>Пхукет</span><span>Ко Лан</span><span>Самет</span>', '<span>Pattaya</span><span>Bangkok</span><span>Phuket</span><span>Koh Larn</span><span>Samet</span>'),
 ('И в других странах: пишите, если планируете поездку.', 'And in other countries: message me if you\'re planning a trip.'),
 # contact
 ('<span class="mono">Запись</span>', '<span class="mono">Booking</span>'),
 ('Давайте снимем вашу историю', 'Let\'s capture your story'),
 ('Напишите удобным способом. Отвечаю обычно в течение дня по времени Таиланда.', 'Message me whichever way suits you. I usually reply within a day, Thailand time.'),
 ('aria-label="Контакты"', 'aria-label="Contacts"'),
 ('>Канал <span>', '>Channel <span>'),
 ('<span class="mono">Заявка на съёмку</span>', '<span class="mono">Booking request</span>'),
 ('>Как вас зовут<input', '>Your name<input'),
 ('>Дата<input', '>Date<input'),
 ('>Город<select', '>City<select'),
 ('<option>Паттайя</option><option>Бангкок</option><option>Пхукет</option><option>Ко Лан / Самет</option><option>Другое</option>',
  '<option>Pattaya</option><option>Bangkok</option><option>Phuket</option><option>Koh Larn / Samet</option><option>Other</option>'),
 ('>Съёмка<select', '>Session<select'),
 ('<option>Цифра</option><option>Плёнка</option><option>Цифра + плёнка</option><option>Экспресс</option><option>Свадьба</option><option>Пока не знаю</option>',
  '<option>Digital</option><option>Film</option><option>Digital + film</option><option>Express</option><option>Wedding</option><option>Not sure yet</option>'),
 ('>Пара слов об идее<textarea', '>A few words about your idea<textarea'),
 ('placeholder="Кто будет в кадре, настроение, пожелания"', 'placeholder="Who will be in the photos, the mood, any wishes"'),
 ('>Отправить в WhatsApp<', '>Send via WhatsApp<'),
 ('>Отправить в Telegram<', '>Send via Telegram<'),
 # footer, lightbox
 ('</span> · Елена Шадрина</span><span>Фотограф в Таиланде</span>', '</span> · Elena Shadrina</span><span>Photographer in Thailand</span>'),
 ('aria-label="Просмотр фото"', 'aria-label="Photo viewer"'),
 ('aria-label="Закрыть"', 'aria-label="Close"'),
 ('aria-label="Предыдущее"', 'aria-label="Previous"'),
 ('aria-label="Следующее"', 'aria-label="Next"'),
 # script
 ("{all:'Все',wedding:'Свадьбы',couple:'Пары',women:'Женские',family:'Семьи',pregnancy:'Беременные'}",
  "{all:'All',wedding:'Weddings',couple:'Couples',women:'Portraits',family:'Families',pregnancy:'Maternity'}"),
 ('// Порядок кадров в контактном листе. Чтобы добавить фото: положите файлы img/<имя>.jpg и img/<имя>-s.jpg и допишите строку.',
  '// Generated from index.html by tools/build_en.py, do not edit by hand.'),
 ("', кадр '", "', frame '"),
 ("['Свадьбы','Бангкок, сады, пляж',", "['Weddings','Bangkok, gardens, beach',"),
 ("['Ещё свадьбы',", "['More weddings',"),
 ("['Пары и портреты',", "['Couples & portraits',"),
 ("['Семьи и беременные',", "['Families & maternity',"),
 ("phone:[['Свадьбы',", "phone:[['Weddings',"),
 ('aria-label="Назад"', 'aria-label="Back"'),
 ('aria-label="Вперёд"', 'aria-label="Forward"'),
 ("'Напишите, пожалуйста, как к вам обращаться.'", "'Please tell me your name.'"),
 ("toLocaleDateString('ru-RU'", "toLocaleDateString('en-GB'"),
 ("'пока не выбрана'", "'not chosen yet'"),
 ("'Здравствуйте, Елена! Меня зовут '+name+'.\\nСъёмка: '+d.get('type')+'\\nГород: '+d.get('city')+'\\nДата: '",
  "'Hi Elena! My name is '+name+'.\\nSession: '+d.get('type')+'\\nCity: '+d.get('city')+'\\nDate: '"),
 ("'Открываем WhatsApp с готовым сообщением. Если не открылся, напишите на +66 96 675 2306.'",
  "'Opening WhatsApp with your message ready. If it does not open, write to +66 96 675 2306.'"),
 ("'Открываем чат с Еленой в Telegram с готовым сообщением. Если поле окажется пустым, текст уже скопирован: вставьте его и отправьте.'",
  "'Opening a Telegram chat with Elena with your message ready. If the field is empty, the text is already copied: just paste it and send.'"),
 ('// След за курсором: тонкая линия, которая тянется за мышкой и тает. Только для мыши/тачпада.',
  '// Cursor trail: a thin line that follows the mouse and fades. Mouse/trackpad only.'),
]
missing = []
for ru, en in PAIRS:
    if ru not in s: missing.append(ru)
    s = s.replace(ru, en)
# numbers like "6 000" -> "6,000" in prices
s = re.sub(r'(\d) (000)', r'\1,\2', s)
# assets live one level up
s = re.sub(r'(?<=["\' ])img/', '../img/', s)
for f in ('favicon.ico', 'favicon-32.png', 'icon-192.png', 'apple-touch-icon.png'):
    s = s.replace('href="%s"' % f, 'href="../%s"' % f)
left = sorted(set(m.group(0) for m in re.finditer(r'[^<>\n]*[А-Яа-яЁё][^<>\n]*', s)))
if missing or left:
    for m in missing: print('NOT FOUND in index.html:', m[:120])
    for l in left: print('STILL RUSSIAN:', l.strip()[:120])
    sys.exit(1)
out = root / 'en' / 'index.html'
out.parent.mkdir(exist_ok=True)
out.write_text(s, encoding='utf-8')
print('wrote', out)
