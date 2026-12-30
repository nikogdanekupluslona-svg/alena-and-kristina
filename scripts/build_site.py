"""Builds index.html (Spanish, the main page), ca, en and ru from one template.
es/ is a copy of the main page, so that links sent earlier keep working.
Run from the site root: python3 scripts/build_site.py
Edit texts in T, contacts in PEOPLE. An empty contact is not shown."""
import hashlib, pathlib, re
from html import escape
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://chat-downloader.com/alena-and-kristina/"
PEOPLE = {
    "alena": dict(phone="+34 743 001 843", whatsapp=True, telegram="amumladze", socials=[  # from mumladze.ru/contacts
        ("Instagram", "https://www.instagram.com/alena.mumladze/"), ("Facebook", "https://www.facebook.com/alena.mumladze"),
        ("LinkedIn", "https://www.linkedin.com/in/alenamumladze/"), ("YouTube", "https://www.youtube.com/@alena_mumladze")]),
    "kristina": dict(phone="+34 743 002 214", whatsapp=True, telegram="", socials=[]),
}
# First photo: file, size, CSS class. A language listed here has its own one.
HERO = {"": ("photo-theatre.webp", 1000, 1098, "family")}
HERO["ru"] = ("photo-together.jpg", 720, 1280, "family tall")
# Languages with the liquid-glass look (glass.css)
GLASS = ["ru"]
# Contact photos taken from Telegram profiles, by language and person
AVATARS = {"ru": {"alena": "avatar-alena-2.jpg", "kristina": "avatar-kristina.jpg"}}
# Contacts shown only in some languages so far
EXTRA = {"ru": {"kristina": dict(telegram="smmfedorova", socials=[
    ("Instagram", "https://www.instagram.com/fedorova.guru/"), ("Facebook", "https://www.facebook.com/kris.fedorova")])}}
# Languages where Kristina comes first in the contacts
KRISTINA_FIRST = ["ru"]
# Whose card also has a Telegram icon
CARD_TELEGRAM = {"ru": ["kristina"]}
# Own menu: link and text
MENU = {"ru": [("about", "Кто мы"), ("contact", "Контакты")]}
LANGS = [("es", "", "Español"), ("ca", "ca/", "Català"), ("en", "en/", "English"), ("ru", "ru/", "Русский")]

T = {}
T["en"] = dict(
 title="Alena & Kristina · A home in Spain",
 desc="Meet Alena and Kristina: two established professionals with a high, stable income and a quiet, considerate approach to looking after a home in Spain.",
 ogdesc="Our careers, our life at home, and how to get in touch. A personal introduction for prospective hosts.",
 skip="Skip to introduction", names="Alena <i>&amp;</i> Kristina", top="Back to top",
 navlabel="Main navigation", langlabel="Language", nav=["Our work", "At home", "Contact"],
 h1="Your apartment, in careful hands",
 lead="We’re Alena and Kristina. We’ve been together for 20 years, we run an IT business, and we’ve moved to Spain to make our life here. We’d love to rent a furnished apartment in or around Barcelona and look after it as if it were our own.",
 cta="Arrange a viewing", meet="Meet Freya",
 famalt="Alena and Kristina smiling in their seats at a theatre",
 sheet="Us at a glance",
 facts=[("Who we are","A couple, together for 20 years, both 39"),("Income","High and stable, with proof on request"),("Work","IT company owner and IT analyst for a US company"),
        ("Looking for","A furnished apartment in or around Barcelona"),("At home","No smoking, no drinking, no parties"),("Move-in","Flexible, whenever suits you")],
 workh="Work you can rely on",
 workp="Alena owns an IT company, and Kristina works as an IT analyst for a US company. We have a high, stable household income and are happy to provide proof of employment and income on request.",
 a=dict(name="Alena", role="IT business owner, consultant, educator", alt="Portrait of Alena", ps=[
  "I’m Alena Mumladze. I own an IT company and have at least 15 years of experience in digital marketing and business. I founded HotHeads Band, the digital agency I have led together with Kristina, and have advised major Russian and international brands.",
  "I help business owners understand their results, improve their marketing and grow more systematically.",
  "I have lectured at HSE University, Saint Petersburg State University, Netology and Skillbox, and I speak at industry conferences including SMM-Day, Prodexpo and Stachka."],
  links=[("https://mumladze.ru/","Alena’s personal website"),("https://hot-head.ru/","HotHeads Band")]),
 k=dict(name="Kristina", role="IT analyst, agency co-founder", alt="Portrait of Kristina", ps=[
  "I’m Kristina Fedorova. I work as an IT analyst for NBSE Consulting, a US company that helps businesses connect their systems, improve their processes and make better use of their data.",
  "I bring at least 15 years of experience in business, marketing consulting and agency leadership. I co-founded HotHeads Band and ran the agency together with Alena.",
  "I also have a professional background in dance. At home, I value a calm, organised place to work and rest."],
  links=[("https://www.nbseconsulting.com/","NBSE Consulting"),("https://hot-head.ru/","HotHeads Band")]),
 homeh="How we’ll look after your home",
 homep="We’re calm, tidy people who love our work and love animals. In our free time we go to museums and exhibitions and meet up with friends.",
 home=[("Clean and organised","We clean regularly, keep the kitchen and bathroom tidy, and take care of the little everyday things that help a home stay in good condition."),
  ("Careful with your property","We’re careful with furniture, floors and appliances, follow care instructions, and will let you know promptly if anything needs attention."),
  ("Quiet by nature","We work during the day and sleep at night. We keep noise down and respect the building’s quiet hours."),
  ("Easy on the neighbours","Neither of us smokes or drinks. We don’t host parties, and we follow the rules of the building.")],
 freyah="Meet Freya", freyalead="She’s the little one in our arms.",
 freyap="We adopted Freya from a shelter. She weighs just 8 kg and is very sweet: gentle, quiet and well behaved at home. She stays calm when we go out, doesn’t bark or disturb the neighbours, and leaves the furniture alone. We make sure the apartment stays clean and well cared for.",
 freyaes=("Os presentamos a Freya","Es la pequeña que llevamos en brazos. La adoptamos en una protectora. Pesa solo 8 kg y es muy tranquila, limpia y educada. Cuando salimos, se queda en casa sin ladrar ni molestar a los vecinos. No estropea los muebles y nosotras nos ocupamos de que el piso esté siempre limpio y cuidado."),
 together="The three of us by the sea, Freya in a pink harness",
 freyaalt="Freya, our small black and tan dog, held in front of a bright blue door",
 conth="Let’s arrange a viewing",
 contp="We’d love to see the apartment and meet you. Call or write to either of us in English or Russian. Our move-in date is flexible, and we’re happy to discuss the details of our stay.",
 call="Call {n} at {p}", sms="SMS", hint="The WhatsApp button opens a chat with a short greeting already written. You can edit it before sending.",
 msg="Hello {n}! I’ve seen your page and would like to talk to you about renting an apartment.", voc=dict(alena="Alena",kristina="Kristina"),
)
T["ru"] = dict(
 title="Алёна и Кристина · Дом в Испании",
 desc="Алёна и Кристина ищут квартиру в Барселоне на долгий срок, с 15 февраля, до 1 800 € в месяц. Высокий стабильный доход и спокойный образ жизни.",
 ogdesc="О нашей работе, о том, как мы живём, и как с нами связаться. Личное знакомство для владельцев жилья.",
 skip="Перейти к знакомству", names="Ищем квартиру в&nbsp;Барселоне", top="Наверх",
 navlabel="Основная навигация", langlabel="Язык", nav=["Работа", "Дома", "Контакты"],
 h1="Привет, мы&nbsp;Алёна и&nbsp;Кристина",
 sub="Ищем жильё в&nbsp;Барселоне, которое сможем назвать своим домом.",
 lead="Мы вместе 20 лет, у нас успешный IT-⁠бизнес в России, и мы переехали в Испанию, чтобы здесь жить и работать. Ищем долгосрочную квартиру в Барселоне (с&nbsp;15&nbsp;февраля). Рассмотрим любые варианты. Бюджет — до 1 800 €.",
 cta="Связаться с нами", meet="",
 famalt="Алёна и Кристина улыбаются, прижавшись друг к другу",
 sheet="Коротко о нас",
 facts=[("Кто мы","Пара, вместе 20 лет, обеим по 39"),("Что ищем","Квартиру с мебелью в Барселоне, преимущественно центр"),("Срок","От 11 месяцев, готовы и на темпораду"),("Заезд","С 15 февраля"),("Бюджет","До 1 800 € в месяц"),
        ("Работа","Владелица российской IT-⁠компании и управляющий партнёр этой компании, а также IT-⁠аналитик в компании из США"),("Доход","Высокий и стабильный"),("Документы","Предоставим все бумаги и подтверждение дохода"),("Дома","Не курим, не пьём, вечеринок не устраиваем. Всё время работаем 👩‍💻")],
 workh="Работа, на которую можно положиться",
 workp="У нас высокий стабильный доход, и мы готовы по запросу подтвердить занятость и заработок.",
 a=dict(name="Алёна", role="Владелица IT-⁠бизнеса, консультант, преподаватель", alt="Портрет Алёны", ps=[
  "Я Алёна Мумладзе. Владею IT-⁠компанией и более 15 лет работаю в интернет-маркетинге и бизнесе. Основала диджитал-агентство <a href='https://hot-head.ru/' target='_blank' rel='noopener noreferrer'>HotHeads Band</a>, которым мы руководим вместе с Кристиной, и консультирую крупные российские и международные бренды по маркетингу, бизнесу, AI.",
  "Помогаю владельцам бизнеса разбираться в результатах, улучшать маркетинг и расти системно.",
  "Читала лекции в российских вузах (НИУ ВШЭ, СПбГУ), онлайн-школах «Нетология» и Skillbox, выступаю на отраслевых конференциях."],
  links=[("https://mumladze.ru/","Личный сайт Алёны"),("https://hot-head.ru/","HotHeads Band")]),
 k=dict(name="Кристина", role="IT-⁠аналитик, сооснователь агентства", alt="Портрет Кристины", ps=[
  "Я Кристина Федорова. Руковожу агентством <a href='https://hot-head.ru/' target='_blank' rel='noopener noreferrer'>HotHeads Band</a> и работаю IT-⁠аналитиком в американской компании <a href='https://www.nbseconsulting.com/' target='_blank' rel='noopener noreferrer'>NBSE Consulting</a>. Она помогает бизнесу связывать системы, улучшать процессы и лучше использовать данные.",
  "За плечами не менее 15 лет опыта в бизнесе, маркетинговом консалтинге и управлении агентством. Кроме того, развиваю свой проект по веб- и мобильной разработке.",
  "Ещё я профессионально занималась танцами. 💃"],
  links=[("https://www.nbseconsulting.com/","NBSE Consulting"),("https://hot-head.ru/","HotHeads Band")]),
 homeh="Как мы живём",
 homep="Мы спокойные и аккуратные, любим свою работу и животных. В свободное время ходим по музеям и выставкам, гуляем, встречаемся с друзьями.",
 home=[("Чистота и порядок","Регулярно убираем, следим за кухней и ванной и не забываем о мелочах, благодаря которым квартира остаётся в хорошем состоянии. Даже возим за собой свой робот-пылесос 🤖"),
  ("Бережно к вашим вещам","Аккуратно обращаемся с мебелью, полами и техникой, соблюдаем правила ухода.")],
 freyah="Знакомьтесь, Фрея", freyalead="Это малышка у нас на руках.",
 freyap="Мы взяли Фрею из приюта. Она была запуганной и травмированной, а сейчас довольная, весёлая и упитанная собака, член нашей семьи.</p><p>Она очень маленькая, весит всего 8 кг, милая, спокойная и воспитанная. Когда мы уходим, остаётся спокойной: не лает, не мешает соседям и не портит мебель, просто спит, как старая бабка, на своей лежанке 👵 Ещё она совершенно ничем не пахнет — нам досталась единственная в мире собака вообще без запаха 🙂",
 freyaes=None,
 together="Мы втроём у моря, Фрея на руках",
 freyaalt="Фрея, наша небольшая чёрно-рыжая собака, на руках у ярко-синей двери",
 conth="Давайте договоримся о просмотре",
 contp="Звоните или пишите любой из нас (говорим по-русски и по-английски, по-испански — пока с переводчиком).",
 call="Позвонить: {n}, {p}", sms="SMS", hint="Кнопки <span class='onwide'>справа </span>WhatsApp и Telegram открывают чат с готовым приветствием. Перед отправкой его можно изменить.",
 msg="¡Hola, {n}! Me gustaría hablar sobre el alquiler de un piso.", voc=dict(alena="Alena",kristina="Kristina"),
)
T["ca"] = dict(
 title="Alena i Kristina · Una llar a Espanya",
 desc="Us presentem l’Alena i la Kristina: dues professionals consolidades, amb ingressos alts i estables, tranquil·les i curoses amb la casa on viuen.",
 ogdesc="La nostra feina, la nostra vida a casa i com contactar amb nosaltres. Una presentació personal per a propietaris.",
 skip="Ves a la presentació", names="Alena <i>i</i> Kristina", top="Torna a dalt",
 navlabel="Navegació principal", langlabel="Idioma", nav=["La feina", "A casa", "Contacte"],
 h1="El vostre pis, en bones mans",
 lead="Som l’Alena i la Kristina. Fa 20 anys que estem juntes, tenim una empresa informàtica i ens hem mudat a Espanya per viure-hi. Ens agradaria llogar un pis moblat a Barcelona o als voltants i cuidar-lo com si fos nostre.",
 cta="Concertem una visita", meet="Coneixeu la Freya",
 famalt="L’Alena i la Kristina, somrients a la platea d’un teatre",
 sheet="Qui som, en poques paraules",
 facts=[("Qui som","Una parella, juntes des de fa 20 anys, totes dues de 39"),("Ingressos","Alts i estables, amb justificants si ens els demaneu"),("Feina","Propietària d’una empresa informàtica i analista informàtica en una empresa dels EUA"),
        ("Què busquem","Un pis moblat a Barcelona o als voltants"),("A casa","No fumem, no bevem i no fem festes"),("Entrada","Flexible, quan us vagi bé")],
 workh="Una feina que dona confiança",
 workp="L’Alena és propietària d’una empresa informàtica i la Kristina treballa com a analista informàtica per a una empresa dels Estats Units. Tenim uns ingressos alts i estables i, si ens ho demaneu, us facilitarem justificants de feina i d’ingressos.",
 a=dict(name="Alena", role="Empresària informàtica, consultora i formadora", alt="Retrat de l’Alena", ps=[
  "Soc l’Alena Mumladze. Tinc una empresa informàtica i com a mínim 15 anys d’experiència en màrqueting digital i negocis. Vaig fundar HotHeads Band, l’agència digital que he dirigit amb la Kristina, i he assessorat grans marques russes i internacionals.",
  "Ajudo empresaris a entendre els seus resultats, millorar el màrqueting i créixer de manera més sistemàtica.",
  "He fet classes a la Universitat HSE, a la Universitat Estatal de Sant Petersburg, a Netology i a Skillbox, i participo com a ponent en congressos del sector com SMM-Day, Prodexpo i Stachka."],
  links=[("https://mumladze.ru/","Web personal de l’Alena"),("https://hot-head.ru/","HotHeads Band")]),
 k=dict(name="Kristina", role="Analista informàtica i cofundadora d’una agència", alt="Retrat de la Kristina", ps=[
  "Soc la Kristina Fedorova. Treballo com a analista informàtica a NBSE Consulting, una empresa dels Estats Units que ajuda altres empreses a connectar els seus sistemes, millorar els processos i aprofitar millor les dades.",
  "Tinc com a mínim 15 anys d’experiència en negocis, consultoria de màrqueting i direcció d’agències. Soc cofundadora de HotHeads Band, que vaig dirigir amb l’Alena.",
  "També tinc formació professional en dansa. A casa valoro la calma i l’ordre, tant per treballar com per descansar."],
  links=[("https://www.nbseconsulting.com/","NBSE Consulting"),("https://hot-head.ru/","HotHeads Band")]),
 homeh="Com cuidarem casa vostra",
 homep="Som tranquil·les i endreçades, ens agrada la nostra feina i estimem els animals. En el temps lliure anem a museus i exposicions i quedem amb els amics.",
 home=[("Neta i endreçada","Netegem sovint, mantenim la cuina i el bany en ordre i estem pendents dels petits detalls que conserven bé un pis."),
  ("Cura amb les vostres coses","Tractem amb cura els mobles, el terra i els electrodomèstics, seguim les instruccions i us avisarem de seguida si cal revisar res."),
  ("Tranquil·les de mena","De dia treballem i de nit dormim. No fem soroll i respectem les hores de descans."),
  ("Bones veïnes","Cap de les dues no fuma ni beu. No fem festes i respectem les normes de la comunitat.")],
 freyah="Us presentem la Freya", freyalead="És la petita que portem a coll.",
 freyap="Vam adoptar la Freya en una protectora. Només pesa 8 kg i és molt dolça, tranquil·la i ben educada. Quan sortim, es queda a casa sense bordar ni molestar els veïns, i no fa malbé els mobles. Nosaltres ens encarreguem que el pis estigui sempre net i ben cuidat.",
 freyaes=None,
 together="Totes tres a la vora del mar, amb la Freya a coll",
 freyaalt="La Freya, la nostra gosseta negra i marró, a coll davant d’una porta blava",
 conth="Quedem per veure el pis?",
 contp="Ens encantaria veure el pis i conèixer-vos. Truqueu o escriviu a qualsevol de les dues en anglès o en rus. La data d’entrada és flexible i podem parlar de tots els detalls de l’estada.",
 call="Truca a {n}: {p}", sms="SMS", hint="El botó de WhatsApp obre un xat amb una salutació ja escrita. La podeu canviar abans d’enviar-la.",
 msg="Hola, {n}! He vist la vostra pàgina i m’agradaria parlar amb vosaltres sobre el lloguer d’un pis.", voc=dict(alena="Alena",kristina="Kristina"),
)

# Our story and business. Sources: Alena's own words, hot-head.ru (clients, awards, cases), wildfire-map.org, chat-downloader.com
T["en"].update(
 sup="Freya on a paddleboard, held close, with reeds behind",
 stageh="On stage and at industry events",
 stage=[('A talk with a microphone in hand', 'Surovy Piter Forum'), ('A talk in front of a slide', 'Stachka conference'), ('A full hall during a talk', 'Surovy Piter Forum, the audience'), ('A talk beside the forum screen', 'EFEA, the Eurasian Event Forum'), ('A group of seven at the event’s press wall', 'Surovy Piter SMM')],
 steps="With Freya in our arms on a flight of steps above the city", evening="An evening at the theatre", cafe="Coffee and a pastry in a café",
 storyh="Twenty years together, now in Spain",
 story=["We’ve been together for 20 years and built our IT business in Russia. Now we’ve moved to Spain to live here and grow it here.",
  "We also work with the US: Kristina is an IT analyst for an American company."],
 bizh="What we do", bizp="We make apps and content, bring companies traffic and run their advertising. Here are a few examples.",
 ex=[("app-wildfire","https://wildfire-map.org/","US Wildfire Tracker","An app and website with a live map of wildfires in the United States."),
  ("app-pik","https://chat-downloader.com/","Pik","A Chrome extension that saves Claude chats and projects as files.")],
 work2=[("Advertising and traffic","Campaigns for shops, universities, hotels and theatres, with the results published as case studies.","https://hot-head.ru/keisi","See our case studies"),
  ("Content","Articles and search promotion, including a blog on marketing and AI.","https://hot-head.ru/blog","Read our blog")],
 clih="Some of our clients", cli="TVOE, CIAN, Tutu, HSE University, Unisender, Lakra, VitaMeal",
 awh="Runet Rating awards, 2026", awp="Our agency HotHeads Band in Russia’s ranking of targeted advertising agencies:",
 aw=[("20","20th overall"),("3","3rd in commercial education"),("4","4th in education")], awalt="Runet Rating 2026 diploma: ")
T["ru"].update(
 sup="Фрея на сапборде, на руках, позади камыши",
 stageh="На сцене и на отраслевых событиях",
 stage=[('Выступление с микрофоном', '«Суровый Питерский Форум»'), ('Выступление у слайда', 'Конференция «Стачка»'), ('Полный зал во время выступления', '«Суровый Питерский Форум», зал'), ('Выступление у экрана форума', 'EFEA, Евразийский ивент-форум'), ('Группа из семи человек у пресс-волла', '«Суровый Питерский SMM», наша команда')],
 steps="С Фреей на руках на лестнице над городом", evening="Вечер в театре", cafe="Кофе с выпечкой в кафе",
 storyh="Двадцать лет вместе, теперь в Испании",
 story=["Мы вместе 20 лет и построили IT-бизнес в России. Теперь переехали в Испанию, чтобы жить здесь и развивать его здесь.",
  "Работаем и с США: Кристина IT-аналитик в американской компании."],
 bizh="Чем мы занимаемся", bizp="Делаем приложения и контент, приводим компаниям трафик и ведём рекламу. Вот несколько примеров.",
 ex=[("app-wildfire","https://wildfire-map.org/","US Wildfire Tracker","Приложение и сайт с живой картой лесных пожаров в США."),
  ("app-pik","https://chat-downloader.com/","Pik","Расширение для Chrome, которое сохраняет чаты и проекты Claude в файлы.")],
 work2=[("Реклама и трафик","Кампании для магазинов, вузов, отелей и театров. Результаты опубликованы в кейсах.","https://hot-head.ru/keisi","Посмотреть кейсы"),
  ("Контент","Статьи и продвижение в поиске, в том числе блог о маркетинге и ИИ.","https://hot-head.ru/blog","Читать блог")],
 clih="Некоторые наши клиенты", cli="ТВОЕ, ЦИАН, Туту, НИУ ВШЭ, Unisender, «Лакра», VitaMeal",
 awh="Награды «Рейтинга Рунета», 2026", awp="Наше агентство HotHeads Band среди агентств таргетированной рекламы России:",
 aw=[("20","20 место в общем рейтинге"),("3","3 место в коммерческом образовании"),("4","4 место в образовании")], awalt="Диплом «Рейтинга Рунета» 2026: ")
# Blocks that only the Russian page has so far
T["ru"].update(
 stats=dict(h="Наше агентство HotHeads Band", items=[("2019", "год основания"), ("10", "сотрудников"), ("50", "клиентов")]),
 reelsh="Наши рилсы", reelsmore=("https://www.instagram.com/alena.mumladze/reels/", "Все рилсы в Инстаграме Алёны"),
 reels=[("team", "C-fGcQFIQvZ", "Команда мечты"), ("talk", "DUTp4JPjMHC", "Анекдот про сквозную аналитику"), ("portrait", "C5Yrw2CISp8", "Рилс Алёны"), ("tbilisi", "C5gVlE5IfLL", "Рилс Алёны")],
 workimg=["work-keisi", "work-blog"],
 # sources: new-retail.ru 05.2024, corp.cian.ru 2025, career.habr.com/companies/tutu, figures.hse.ru, unisender.com/ru/about, kommersant.ru/doc/6904890
 clients=[("client-tvoe.svg", "ТВОЕ", "Сеть магазинов одежды: около 350 магазинов в России"), ("client-cian.svg", "Циан", "Сервис недвижимости: 20 млн посетителей в месяц"),
  ("client-tutu.svg", "Туту", "Билеты и путешествия: около 40 млн посетителей в месяц"), ("client-hse.svg", "НИУ ВШЭ", "Университет: 62 тысячи студентов, кампусы в четырёх городах"),
  ("client-unisender.svg", "Unisender", "Сервис рассылок: более 870 тысяч клиентов"), ("client-lakra.png", "Лакра", "Производитель красок: 65 тысяч тонн продукции в год"),
  ("", "VitaMeal", "Российский производитель БАДов")],
 awurl=["https://ratingruneta.ru/target/2026/", "https://ratingruneta.ru/target/2026/commercial-educational-services/", "https://ratingruneta.ru/target/2026/education-training/"],
 # photo gallery: file, width, height, description. New photos go here.
 galleryh="Наши фото", galleryui=("Открыть фото крупно", "Закрыть", "Назад", "Вперёд"),
 gallery=[
  ("photo-sunset.webp", 812, 1336, "Алёна и Кристина на скалах у моря на закате"),
  ("photo-theatre.webp", 1000, 1098, "Алёна и Кристина в театре"),
  ("photo-beach.webp", 812, 1336, "Кристина с Фреей на пляже"),
  ("photo-evening-walk.webp", 812, 1224, "Алёна и Кристина на вечерней прогулке"),
  ("photo-flowers.webp", 812, 1324, "Кристина с букетом на балконе в Барселоне"),
  ("photo-concert.webp", 812, 1336, "Алёна на концерте"),
  ("photo-seaside.webp", 484, 541, "Алёна и Кристина на набережной у моря"),
  ("photo-cafe.webp", 900, 1208, "Кофе с выпечкой в кафе"),
  ("photo-river.webp", 812, 1276, "Алёна на набережной"),
  ("photo-sofa.webp", 812, 1336, "Кристина на диване"),
  ("photo-forum-dress.webp", 812, 1238, "Алёна на «Суровом Питерском Форуме»"),
  ("photo-evening.webp", 900, 1250, "Вечер в театре"),
 ],
 # preview picture, width, height, description, video, video button label
 cardpic={"kristina": ("dance.webp", 812, 740, "Кристина танцует, вокруг стоят зрители", "dance.mp4", "Смотреть видео: Кристина танцует"),
  "alena": ("stage-stachka2.webp", 812, 609, "Алёна с микрофоном рассказывает об ошибках в рекламе в Telegram", "talk.mp4", "Смотреть видео: Алёна выступает на «Стачке»")},
 comic=dict(h="Что же насчёт шерсти...", pic=("comic.webp", 650, 974, "Комикс «Операция „Шубка“»: пушистая собачка ищет дом, её берут, а шубки почти нет. «Главное очаровать, а пушистость дело наживное»", "comic.mp4", "Оживить комикс про Фрею")),
 freyamore=["Фрея сидит в розовом свитере и смотрит в камеру", "Фрея в синем костюме на прогулке среди цветов и пальм", "Фрея улыбается и смотрит в камеру", "Алёна и Кристина с Фреей на улице старого города", "Фрея с высунутым языком на диванчике в торговом центре, надпись на фото: «Одна тут отдыхаешь?»"],
 nofoot=True)
T["ca"].update(
 sup="La Freya a coll sobre una taula de pàdel surf, amb canyes al fons",
 stageh="A l’escenari i en esdeveniments del sector",
 stage=[('Una ponència amb el micròfon a la mà', 'Surovy Piter Forum'), ('Una ponència davant d’una diapositiva', 'Congrés Stachka'), ('La sala plena durant una ponència', 'Surovy Piter Forum, el públic'), ('Una ponència al costat de la pantalla del fòrum', 'EFEA, Fòrum Eurasiàtic d’Esdeveniments'), ('Un grup de set persones al photocall', 'Surovy Piter SMM')],
 steps="Amb la Freya a coll en unes escales sobre la ciutat", evening="Un vespre al teatre", cafe="Cafè i pasta en una cafeteria",
 storyh="Vint anys juntes, ara a Espanya",
 story=["Fa 20 anys que estem juntes i vam crear la nostra empresa informàtica a Rússia. Ara ens hem mudat a Espanya per viure-hi i fer-la créixer aquí.",
  "També treballem amb els Estats Units: la Kristina és analista informàtica en una empresa nord-americana."],
 bizh="A què ens dediquem", bizp="Fem aplicacions i continguts, portem trànsit a les empreses i en gestionem la publicitat. Aquí en teniu alguns exemples.",
 ex=[("app-wildfire","https://wildfire-map.org/","US Wildfire Tracker","Una aplicació i un web amb un mapa en directe dels incendis forestals als Estats Units."),
  ("app-pik","https://chat-downloader.com/","Pik","Una extensió de Chrome que desa els xats i projectes de Claude en fitxers.")],
 work2=[("Publicitat i trànsit","Campanyes per a botigues, universitats, hotels i teatres, amb els resultats publicats com a casos d’èxit.","https://hot-head.ru/keisi","Mireu els casos"),
  ("Continguts","Articles i posicionament en cercadors, inclòs un blog sobre màrqueting i IA.","https://hot-head.ru/blog","Llegiu el blog")],
 clih="Alguns dels nostres clients", cli="TVOE, CIAN, Tutu, Universitat HSE, Unisender, Lakra, VitaMeal",
 awh="Premis Runet Rating 2026", awp="La nostra agència HotHeads Band en el rànquing d’agències de publicitat segmentada de Rússia:",
 aw=[("20","20è lloc general"),("3","3r lloc en formació comercial"),("4","4t lloc en educació")], awalt="Diploma Runet Rating 2026: ")

T["es"] = dict(
 title="Alena y Kristina · Un hogar en España",
 desc="Os presentamos a Alena y Kristina: dos profesionales consolidadas, con ingresos altos y estables, tranquilas y cuidadosas con la casa en la que viven.",
 ogdesc="Nuestro trabajo, nuestra vida en casa y cómo contactar con nosotras. Una presentación personal para propietarios.",
 skip="Ir a la presentación", names="Alena <i>y</i> Kristina", top="Volver arriba",
 navlabel="Navegación principal", langlabel="Idioma", nav=["Trabajo", "En casa", "Contacto"],
 h1="Vuestro piso, en buenas manos",
 lead="Somos Alena y Kristina. Llevamos 20 años juntas, tenemos una empresa informática y nos hemos mudado a España para vivir aquí. Nos encantaría alquilar un piso amueblado en Barcelona o alrededores y cuidarlo como si fuera nuestro.",
 cta="Concertar una visita", meet="Conoced a Freya",
 famalt="Alena y Kristina, sonrientes en el patio de butacas de un teatro",
 sheet="Quiénes somos, en pocas palabras",
 facts=[("Quiénes somos","Una pareja, juntas desde hace 20 años, las dos de 39"),("Ingresos","Altos y estables, con justificantes si los pedís"),("Trabajo","Dueña de una empresa informática y analista informática en una empresa de EE. UU."),
        ("Qué buscamos","Un piso amueblado en Barcelona o alrededores"),("En casa","No fumamos, no bebemos y no hacemos fiestas"),("Entrada","Flexible, cuando os venga bien")],
 workh="Un trabajo que da confianza",
 workp="Alena es dueña de una empresa informática y Kristina trabaja como analista informática para una empresa de Estados Unidos. Tenemos ingresos altos y estables y, si lo pedís, os facilitaremos justificantes de trabajo y de ingresos.",
 a=dict(name="Alena", role="Empresaria informática, consultora y formadora", alt="Retrato de Alena", ps=[
  "Soy Alena Mumladze. Tengo una empresa informática y al menos 15 años de experiencia en marketing digital y negocios. Fundé HotHeads Band, la agencia digital que he dirigido junto con Kristina, y he asesorado a grandes marcas rusas e internacionales.",
  "Ayudo a empresarios a entender sus resultados, mejorar su marketing y crecer de forma más sistemática.",
  "He dado clases en la Universidad HSE, la Universidad Estatal de San Petersburgo, Netology y Skillbox, y participo como ponente en congresos del sector como SMM-Day, Prodexpo y Stachka."],
  links=[("https://mumladze.ru/","Web personal de Alena"),("https://hot-head.ru/","HotHeads Band")]),
 k=dict(name="Kristina", role="Analista informática y cofundadora de una agencia", alt="Retrato de Kristina", ps=[
  "Soy Kristina Fedorova. Trabajo como analista informática en NBSE Consulting, una empresa de Estados Unidos que ayuda a otras empresas a conectar sus sistemas, mejorar sus procesos y aprovechar mejor sus datos.",
  "Tengo al menos 15 años de experiencia en negocios, consultoría de marketing y dirección de agencias. Soy cofundadora de HotHeads Band, que dirigí junto con Alena.",
  "También tengo formación profesional en danza. En casa valoro la calma y el orden, tanto para trabajar como para descansar."],
  links=[("https://www.nbseconsulting.com/","NBSE Consulting"),("https://hot-head.ru/","HotHeads Band")]),
 homeh="Cómo cuidaremos vuestra casa",
 homep="Somos tranquilas y ordenadas, nos gusta nuestro trabajo y queremos a los animales. En nuestro tiempo libre vamos a museos y exposiciones y quedamos con amigos.",
 home=[("Limpia y ordenada","Limpiamos con regularidad, mantenemos la cocina y el baño en orden y cuidamos los pequeños detalles que conservan bien un piso."),
  ("Cuidado con vuestras cosas","Tratamos con cuidado los muebles, los suelos y los electrodomésticos, seguimos las instrucciones y os avisaremos enseguida si algo necesita atención."),
  ("Tranquilas por naturaleza","De día trabajamos y de noche dormimos. No hacemos ruido y respetamos las horas de descanso."),
  ("Buenas vecinas","Ninguna de las dos fuma ni bebe. No hacemos fiestas y respetamos las normas de la comunidad.")],
 freyah="Os presentamos a Freya", freyalead="Es la pequeña que llevamos en brazos.",
 freyap="Adoptamos a Freya en una protectora. Pesa solo 8 kg y es muy dulce, tranquila y educada. Cuando salimos, se queda en casa sin ladrar ni molestar a los vecinos y no estropea los muebles. Nosotras nos ocupamos de que el piso esté siempre limpio y cuidado.",
 freyaes=None,
 together="Las tres junto al mar, con Freya en brazos",
 freyaalt="Freya, nuestra perrita negra y marrón, en brazos delante de una puerta azul",
 conth="¿Quedamos para ver el piso?",
 contp="Nos encantaría ver el piso y conoceros. Llamad o escribid a cualquiera de las dos en inglés o en ruso. La fecha de entrada es flexible y podemos hablar de todos los detalles de la estancia.",
 call="Llamar a {n}: {p}", sms="SMS", hint="El botón de WhatsApp abre un chat con un saludo ya escrito. Podéis cambiarlo antes de enviarlo.",
 msg="¡Hola, {n}! He visto vuestra página y me gustaría hablar con vosotras sobre el alquiler de un piso.", voc=dict(alena="Alena",kristina="Kristina"),
 steps="Con Freya en brazos en unas escaleras sobre la ciudad", evening="Una noche en el teatro", cafe="Café y bollería en una cafetería",
 sup="Freya en brazos sobre una tabla de paddle surf, con juncos al fondo",
 stageh="En el escenario y en eventos del sector",
 stage=[("Una ponencia con el micrófono en la mano","Surovy Piter Forum"),("Una ponencia delante de una diapositiva","Congreso Stachka"),("La sala llena durante una ponencia","Surovy Piter Forum, el público"),("Una ponencia junto a la pantalla del foro","EFEA, Foro Euroasiático de Eventos"),("Un grupo de siete personas en el photocall","Surovy Piter SMM")],
 storyh="Veinte años juntas, ahora en España",
 story=["Llevamos 20 años juntas y creamos nuestra empresa informática en Rusia. Ahora nos hemos mudado a España para vivir aquí y hacerla crecer aquí.",
  "También trabajamos con Estados Unidos: Kristina es analista informática en una empresa estadounidense."],
 bizh="A qué nos dedicamos", bizp="Hacemos aplicaciones y contenidos, llevamos tráfico a las empresas y gestionamos su publicidad. Aquí tenéis algunos ejemplos.",
 ex=[("app-wildfire","https://wildfire-map.org/","US Wildfire Tracker","Una aplicación y una web con un mapa en directo de los incendios forestales en Estados Unidos."),
  ("app-pik","https://chat-downloader.com/","Pik","Una extensión de Chrome que guarda los chats y proyectos de Claude en archivos.")],
 work2=[("Publicidad y tráfico","Campañas para tiendas, universidades, hoteles y teatros, con los resultados publicados como casos de éxito.","https://hot-head.ru/keisi","Ver los casos"),
  ("Contenidos","Artículos y posicionamiento en buscadores, incluido un blog sobre marketing e IA.","https://hot-head.ru/blog","Leer el blog")],
 clih="Algunos de nuestros clientes", cli="TVOE, CIAN, Tutu, Universidad HSE, Unisender, Lakra, VitaMeal",
 awh="Premios Runet Rating 2026", awp="Nuestra agencia HotHeads Band en la clasificación de agencias de publicidad segmentada de Rusia:",
 aw=[("20","20.º puesto general"),("3","3.er puesto en formación comercial"),("4","4.º puesto en educación")], awalt="Diploma Runet Rating 2026: ")

ICONS = {  # Simple Icons, 24x24
 "Instagram": "M12 0C8.74 0 8.333.015 7.053.072 5.775.132 4.905.333 4.14.63c-.789.306-1.459.717-2.126 1.384S.935 3.35.63 4.14C.333 4.905.131 5.775.072 7.053.012 8.333 0 8.74 0 12s.015 3.667.072 4.947c.06 1.277.261 2.148.558 2.913.306.788.717 1.459 1.384 2.126.667.666 1.336 1.079 2.126 1.384.766.296 1.636.499 2.913.558C8.333 23.988 8.74 24 12 24s3.667-.015 4.947-.072c1.277-.06 2.148-.262 2.913-.558.788-.306 1.459-.718 2.126-1.384.666-.667 1.079-1.335 1.384-2.126.296-.765.499-1.636.558-2.913.06-1.28.072-1.687.072-4.947s-.015-3.667-.072-4.947c-.06-1.277-.262-2.149-.558-2.913-.306-.789-.718-1.459-1.384-2.126C21.319 1.347 20.651.935 19.86.63c-.765-.297-1.636-.499-2.913-.558C15.667.012 15.26 0 12 0zm0 2.16c3.203 0 3.585.016 4.85.071 1.17.055 1.805.249 2.227.415.562.217.96.477 1.382.896.419.42.679.819.896 1.381.164.422.36 1.057.413 2.227.057 1.266.07 1.646.07 4.85s-.015 3.585-.074 4.85c-.061 1.17-.256 1.805-.421 2.227-.224.562-.479.96-.899 1.382-.419.419-.824.679-1.38.896-.42.164-1.065.36-2.235.413-1.274.057-1.649.07-4.859.07-3.211 0-3.586-.015-4.859-.074-1.171-.061-1.816-.256-2.236-.421-.569-.224-.96-.479-1.379-.899-.421-.419-.69-.824-.9-1.38-.165-.42-.359-1.065-.42-2.235-.045-1.26-.061-1.649-.061-4.844 0-3.196.016-3.586.061-4.861.061-1.17.255-1.814.42-2.234.21-.57.479-.96.9-1.381.419-.419.81-.689 1.379-.898.42-.166 1.051-.361 2.221-.421 1.275-.045 1.65-.06 4.859-.06l.045.03zm0 3.678c-3.405 0-6.162 2.76-6.162 6.162 0 3.405 2.76 6.162 6.162 6.162 3.405 0 6.162-2.76 6.162-6.162 0-3.405-2.76-6.162-6.162-6.162zM12 16c-2.21 0-4-1.79-4-4s1.79-4 4-4 4 1.79 4 4-1.79 4-4 4zm7.846-10.405c0 .795-.646 1.44-1.44 1.44-.795 0-1.44-.646-1.44-1.44 0-.794.646-1.439 1.44-1.439.793-.001 1.44.645 1.44 1.439z",
 "Facebook": "M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z",
 "Telegram": "M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z",
 "LinkedIn": "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z",
 "YouTube": "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z",
}

def contacts(key, code):
    return {**PEOPLE[key], **EXTRA.get(code, {}).get(key, {})}

def socials(key, n, code, card=False):
    items = list(contacts(key, code)["socials"])
    if card and key in CARD_TELEGRAM.get(code, []):
        items.insert(1, ("Telegram", "https://t.me/" + contacts(key, code)["telegram"]))
    a = "".join(f'<a href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{x}: {n}" title="{x}"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="{ICONS[x]}"/></svg></a>' for x, u in items)
    return f'<div class="soc">{a}</div>' if a else ""

STAGE = [("forum", 900, 1081), ("stachka", 1000, 667), ("hall", 1000, 667), ("efea", 1000, 667), ("team", 1000, 667)]

def business(t):
    ex = "".join(f'<a class="app" href="{u}" target="_blank" rel="noopener noreferrer"><img loading="lazy" src="@assets/{i}.webp" width="900" height="472" alt=""><h3>{n}</h3><p>{d}</p></a>' for i, u, n, d in t["ex"])
    imgs = t.get("workimg") or [""] * len(t["work2"])
    pic = lambda i, u, l: f'<a href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{l}"><img loading="lazy" src="@assets/{i}.webp" width="900" height="472" alt=""></a>' if i else ""
    w = "".join(f'<div{" class=shot" if i else ""}>{pic(i, u, l)}<h3>{a}</h3><p>{b}</p><div class="links"><a href="{u}" target="_blank" rel="noopener noreferrer">{l}</a></div></div>' for (a, b, u, l), i in zip(t["work2"], imgs))
    aw = "".join(f'<li><img loading="lazy" src="@assets/award-2026-{n}.webp" width="420" height="595" alt="{t["awalt"]}{x}"><span>{x}</span></li>' for n, x in t["aw"])
    if t.get("awurl"):
        aw = "".join(x.replace("<li>", f'<li><a href="{u}" target="_blank" rel="noopener noreferrer">').replace("</li>", "</a></li>") for x, u in zip(re.findall(r"<li>.*?</li>", aw), t["awurl"]))
    cli = f'<p class="lead">{t["cli"]}</p>'
    if t.get("clients"):
        logo = lambda f, n: f'<img loading="lazy" src="@assets/{f}" alt="{n}">' if f else f"<b>{n}</b>"
        cli = '<div class="clients">' + "".join(f'<div><span class="logo">{logo(f, n)}</span><p>{d}</p></div>' for f, n, d in t["clients"]) + "</div>"
    stats = reels = ""
    if t.get("stats"):
        stats = f'<div class="stats"><h3>{t["stats"]["h"]}</h3><dl>' + "".join(f"<div><dt>{b}</dt><dd>{a}</dd></div>" for a, b in t["stats"]["items"]) + "</dl></div>"
    if t.get("reels"):
        u, l = t["reelsmore"]
        reels = f'<div class="reels"><div class="reelsh"><h3>{t["reelsh"]}</h3><a href="{u}" target="_blank" rel="noopener noreferrer">{l}</a></div><div class="reel">' + "".join(
            f'<a href="https://www.instagram.com/reel/{c}/" target="_blank" rel="noopener noreferrer" aria-label="{x}, Instagram"><img loading="lazy" src="@assets/reel-{i}.webp" width="600" height="800" alt=""><i aria-hidden="true"></i></a>' for i, c, x in t["reels"]) + "</div></div>"
    st = "".join(f'<figure><img loading="lazy" src="@assets/stage-{i}.webp" width="{w}" height="{h}" alt="{a}"><figcaption>{c}</figcaption></figure>' for (i, w, h), (a, c) in zip(STAGE, t["stage"]))
    return f'''<section class="biz" id="business" aria-labelledby="biz-title"><div class="wrap">
      <div class="head"><h2 id="biz-title">{t["bizh"]}</h2><p>{t["bizp"]}</p></div>
      {stats}<div class="two">{ex}{reels}{w}</div>
      <div class="proof"><div><h3>{t["clih"]}</h3>{cli}</div>
      <div><h3>{t["awh"]}</h3><p>{t["awp"]}</p><ul>{aw}</ul></div></div>
      <h3 class="stageh">{t["stageh"]}</h3><div class="stage">{st}</div>
    </div></section>'''

def person(t, key, code):
    c, n = contacts(key, code), t["a" if key == "alena" else "k"]["name"]
    tel = c["phone"].replace(" ", "")
    msg = quote(t["msg"].format(n=t["voc"][key]))
    b = []
    if c["whatsapp"]:
        b.append(f'<a class="btn wa" href="https://wa.me/{tel[1:]}?text={msg}" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp: {n}">WhatsApp</a>')
    if c["telegram"]:
        b.append(f'<a class="btn line" href="https://t.me/{c["telegram"]}?text={msg}" target="_blank" rel="noopener noreferrer" aria-label="Telegram: {n}">Telegram</a>')
    b.append(f'<a class="btn line" href="sms:{tel}" aria-label="SMS: {n}">{t["sms"]}</a>')
    soc = socials(key, n, code)
    call = escape(t["call"].format(n=n, p=c["phone"]))
    img = f'<img loading="lazy" src="@assets/{key}.webp" width="96" height="96" alt="">'
    av = AVATARS.get(code, {}).get(key)
    if av:
        img = f'<span class="av {key}"><img loading="lazy" src="@assets/{av}" width="320" height="320" alt=""></span>'
    return f'''<div class="person">{img}<div>
          <h3>{n}</h3><a class="phone" href="tel:{tel}" aria-label="{call}">{c["phone"]}</a>
          <div class="btns">{"".join(b)}</div>{soc}</div></div>'''

def video(f, w, h, a, v, label, cls):
    return f'''<button type="button" class="vid {cls}" data-v="@assets/{v}" aria-label="{label}"><img loading="lazy" src="@assets/{f}" width="{w}" height="{h}" alt="{a}"><i aria-hidden="true"></i></button>'''

VBOX = '''
      <dialog class="box vbox" aria-label="Видео"><video controls playsinline></video><button type="button" class="x" aria-label="Закрыть"></button></dialog>
      <script>(function(){var d=document.querySelector(".vbox"),v=d.querySelector("video");
      document.querySelectorAll(".vid").forEach(function(e){e.addEventListener("click",function(){v.src=e.dataset.v;v.loop=e.classList.contains("comic");d.showModal();document.documentElement.style.overflow="hidden";v.play().catch(function(){})})});
      d.addEventListener("close",function(){v.pause();v.removeAttribute("src");v.load();document.documentElement.style.overflow=""});d.querySelector(".x").addEventListener("click",function(){d.close()});d.addEventListener("click",function(e){if(e.target===d)d.close()})})()</script>'''

def profile(d, key, code):
    size = 'width="670" height="619"' if key == "alena" else 'width="351" height="324"'
    ps = "".join(f"<p>{p}</p>" for p in d["ps"])
    ls = "".join(f'<a href="{u}" target="_blank" rel="noopener noreferrer">{x}</a>' for u, x in d["links"])
    pic = f'<img loading="lazy" src="@assets/{key}.webp" {size} alt="{d["alt"]}">'
    av = AVATARS.get(code, {}).get(key)
    if av:
        pic = f'<span class="av"><img loading="lazy" src="@assets/{av}" width="320" height="320" alt="{d["alt"]}"></span>'
    if key in T[code].get("cardpic", {}):
        ps += video(*T[code]["cardpic"][key], "act")
    return f'''<article class="profile" aria-labelledby="{key}-name">{pic}
        <h3 id="{key}-name">{d["name"]}</h3><p class="role">{d["role"]}</p>{ps}<div class="links">{ls}</div>{socials(key, d["name"], code, True)}</article>'''

def page(code, path, ver):
    gv = hashlib.sha1((ROOT / "glass.css").read_bytes()).hexdigest()[:7]
    glass = f'\n  <link rel="stylesheet" href="@glass.css?v={gv}">' if code in GLASS else ""
    photo, pw, ph, pc = HERO.get(code, HERO[""])
    t = T[code]; up = "../" if path else ""
    alts = "".join(f'<link rel="alternate" hreflang="{c}" href="{BASE}{p}">\n  ' for c, p, _ in LANGS)
    langs = "".join(f'<a href="{up}{p or "./"}" lang="{c}" hreflang="{c}"{" aria-current=page" if c == code else ""}>{n}</a>' for c, p, n in LANGS)
    facts = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in t["facts"])
    more = f'<a class="more" href="#freya">{t["meet"]}</a>' if t["meet"] else ""
    order = ("kristina", "alena") if code in KRISTINA_FIRST else ("alena", "kristina")
    people = "\n        ".join(person(t, k, code) for k in order)
    sub2 = f'<p class="sub">{t["sub"]}</p>\n      ' if t.get("sub") else ""
    foot = "<span></span>" if t.get("nofoot") else f'<span class="names">{t["names"]}</span>'
    photos = f'''<div class="photos">
        <div><img class="tall" loading="lazy" src="@assets/photo-freya-blue.webp" width="720" height="1140" alt="{t["freyaalt"]}">
        <img loading="lazy" src="@assets/photo-sea.webp" width="720" height="940" alt="{t["together"]}"></div>
        <div><img loading="lazy" src="@assets/photo-freya-steps.webp" width="900" height="1179" alt="{t["steps"]}">
        <img class="tall" loading="lazy" src="@assets/photo-freya-sup.webp" width="900" height="1133" alt="{t["sup"]}"></div>
      </div>'''
    comic = vbox = ""
    if t.get("comic"):
        comic = f'''<div class="fur"><h3>{t["comic"]["h"]}</h3>{video(*t["comic"]["pic"], "comic")}</div>'''
        vbox = VBOX
    if t.get("freyamore"):
        pics = [("photo-freya-alone", 1080, 1440, t["freyamore"][4]), ("photo-freya-portrait", 531, 722, t["freyamore"][0]), ("photo-freya-blue", 720, 1140, t["freyaalt"]), ("photo-freya-steps", 900, 1179, t["steps"]),
                ("photo-freya-walk", 528, 704, t["freyamore"][1]), ("photo-sea", 720, 940, t["together"]), ("photo-freya-sup", 900, 1133, t["sup"]),
                ("photo-freya-smile", 776, 916, t["freyamore"][2]), ("photo-old-town", 900, 1600, t["freyamore"][3])]
        photos = '<div class="photos six">' + "".join(f'<img loading="lazy" src="@assets/{f}.webp" width="{w}" height="{h}" alt="{a}">' for f, w, h, a in pics) + "</div>"
    pair = f'''<div class="pair"><img loading="lazy" src="@assets/photo-evening.webp" width="900" height="1250" alt="{t["evening"]}"><img loading="lazy" src="@assets/photo-cafe.webp" width="900" height="1208" alt="{t["cafe"]}"></div>'''
    gallery = ""
    if t.get("gallery"):
        pair = ""
        op, cl, bk, nx = t["galleryui"]
        ims = t["gallery"]
        strip = "".join(f'<button type="button" data-n="{n}" aria-label="{op}: {a}"><img loading="lazy" src="@assets/{f}" width="{w}" height="{h}" alt="{a}"></button>' for n, (f, w, h, a) in enumerate(ims))
        big = "".join(f'<div><img loading="lazy" src="@assets/{f}" width="{w}" height="{h}" alt="{a}"></div>' for f, w, h, a in ims)
        gallery = f'''
      <div class="gallery" id="photos"><h2>{t["galleryh"]}</h2><div class="strip">{strip}</div></div>
      <dialog class="box" aria-label="{t["galleryh"]}"><div class="big">{big}</div><button type="button" class="x" aria-label="{cl}"></button><button type="button" class="go bk" aria-label="{bk}"></button><button type="button" class="go nx" aria-label="{nx}"></button></dialog>''' + '''
      <script>(function(){var d=document.querySelector(".box"),b=d.querySelector(".big");function go(k){b.scrollBy({left:k*b.clientWidth,behavior:"smooth"})}
      document.querySelectorAll(".strip button").forEach(function(e){e.addEventListener("click",function(){d.showModal();document.documentElement.style.overflow="hidden";b.scrollTo({left:e.dataset.n*b.clientWidth,behavior:"instant"})})});
      d.addEventListener("close",function(){document.documentElement.style.overflow=""});d.querySelector(".x").addEventListener("click",function(){d.close()});d.querySelector(".bk").addEventListener("click",function(){go(-1)});d.querySelector(".nx").addEventListener("click",function(){go(1)});
      b.addEventListener("click",function(e){if(e.target.tagName!=="IMG")d.close()});d.addEventListener("keydown",function(e){if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();go(e.key==="ArrowLeft"?-1:1)}})})()</script>'''
    menu = MENU.get(code) or list(zip(("work", "home", "contact"), t["nav"]))
    nav = "".join(f'<a class="wide" href="#{i}">{x}</a>' for i, x in menu)
    about = ' id="about"' if code in MENU else ""
    home = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in t["home"])
    home = f"<ul>{home}</ul>" if home else ""
    es = f'<div class="es" lang="es"><h3>{t["freyaes"][0]}</h3><p>{t["freyaes"][1]}</p></div>' if t["freyaes"] else ""
    sub = "cyrillic" if code == "ru" else "latin"
    return f'''<!doctype html>
<html lang="{code}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#ffffff">
  <meta name="robots" content="noindex">
  <meta name="description" content="{escape(t["desc"])}">
  <meta property="og:title" content="{escape(t["title"])}">
  <meta property="og:description" content="{escape(t["ogdesc"])}">
  <meta property="og:image" content="{BASE}assets/{photo}">
  <title>{escape(t["title"])}</title>
  {alts}<link rel="icon" href="@assets/photo-theatre.webp">
  <link rel="preload" href="@assets/fonts/inter-{sub}-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="@style.css?v={ver}">{glass}
</head>
<body id="top">
  <a class="skip" href="#intro">{t["skip"]}</a>
  <header class="mast wrap">
    <a class="names" href="#top">{t["names"]}</a>
    <nav aria-label="{t["navlabel"]}">{nav}</nav>
    <div class="langs" role="group" aria-label="{t["langlabel"]}">{langs}</div>
  </header>
  <section class="hero wrap" id="intro" aria-labelledby="hero-title">
    <div><h1 id="hero-title">{t["h1"]}</h1>
      {sub2}<p class="lead">{t["lead"]}</p>
      <div class="actions"><a class="btn ink" href="#contact">{t["cta"]}</a>{more}</div></div>
    <div><img class="{pc}" src="@assets/{photo}" width="{pw}" height="{ph}" alt="{t["famalt"]}" fetchpriority="high"></div>
  </section>
  <main>
    <section class="sheet"{about} aria-labelledby="sheet-title"><div class="wrap"><h2 id="sheet-title">{t["sheet"]}</h2><dl>{facts}</dl>
      <div class="story"><div><h2>{t["storyh"]}</h2>{"".join(f"<p>{x}</p>" for x in t["story"])}</div>
      {pair}</div>{gallery}</div></section>
    <section class="work" id="work" aria-labelledby="work-title"><div class="wrap">
      <div class="head"><h2 id="work-title">{t["workh"]}</h2><p>{t["workp"]}</p></div>
      <div class="profiles">
        {profile(t["a"], "alena", code)}
        {profile(t["k"], "kristina", code)}
      </div>
    </div></section>
    {business(t)}
    <section class="home" id="home" aria-labelledby="home-title"><div class="wrap">
      <div class="head"><h2 id="home-title">{t["homeh"]}</h2><p>{t["homep"]}</p></div>
      {home}
    </div></section>
    <section class="freya wrap" id="freya" aria-labelledby="freya-title">
      <div class="freya-copy"><h2 id="freya-title">{t["freyah"]}</h2><p class="lead">{t["freyalead"]}</p><p>{t["freyap"]}</p>{es}</div>{comic}
      {photos}{vbox}
    </section>
    <section class="contact" id="contact" aria-labelledby="contact-title"><div class="wrap">
      <div><h2 id="contact-title">{t["conth"]}</h2><p>{t["contp"]}</p><p class="hint">{t["hint"]}</p></div>
      <div class="people">
        {people}
      </div>
    </div></section>
  </main>
  <footer class="wrap">{foot}<a href="#top">{t["top"]}</a></footer>
</body>
</html>
'''.replace("ИТ-", "ИТ\u2060-\u2060").replace("@assets/", up + "assets/").replace("@style.css", up + "style.css").replace("@glass.css", up + "glass.css")

if __name__ == "__main__":
    ver = hashlib.sha1((ROOT / "style.css").read_bytes()).hexdigest()[:7]
    for code, path, _ in LANGS + [("es", "es/", "")]:
        out = ROOT / path / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(code, path, ver), encoding="utf-8")
        print(out.relative_to(ROOT))
