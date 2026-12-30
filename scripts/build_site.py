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
    "kristina": dict(phone="+34 743 002 214", whatsapp=True, telegram="smmfedorova", socials=[
        ("Instagram", "https://www.instagram.com/fedorova.guru/"), ("Facebook", "https://www.facebook.com/kris.fedorova")]),
}
AVATARS = {"alena": "avatar-alena-2.jpg", "kristina": "avatar-kristina.jpg"}
# Whose card also has a Telegram icon
CARD_TELEGRAM = ["kristina"]
LANGS = [("es", "", "Español"), ("ca", "ca/", "Català"), ("en", "en/", "English"), ("ru", "ru/", "Русский")]

T = {}
# The Russian texts are the client's own words; the other languages follow them.
# Sources of the business part: Alena's own words, hot-head.ru (clients, awards, cases), wildfire-map.org, chat-downloader.com
T["ru"] = dict(
 title="Алена и Кристина · Дом в Испании",
 desc="Алена и Кристина ищут квартиру в Барселоне на долгий срок, с 14 февраля, до 1 800 € в месяц. Высокий стабильный доход и спокойный образ жизни.",
 ogdesc="О нашей работе, о том, как мы живем, и как с нами связаться. Личное знакомство для владельцев жилья.",
 skip="Перейти к знакомству", names="Ищем квартиру в&nbsp;Барселоне", top="Наверх",
 navlabel="Основная навигация", langlabel="Язык", nav=["Кто мы", "Контакты"],
 h1="Привет, мы&nbsp;Алена и&nbsp;Кристина",
 sub="Ищем жилье в&nbsp;Барселоне, которое сможем назвать своим домом.",
 lead="Мы вместе 20 лет, у нас успешный IT-⁠бизнес в России, и мы переехали в Испанию, чтобы здесь жить и работать. Ищем долгосрочную квартиру в Барселоне (с&nbsp;14&nbsp;февраля). Рассмотрим любые варианты. Бюджет — до 1 800 €.",
 cta="Связаться с нами",
 famalt="Алена и Кристина улыбаются, прижавшись друг к другу",
 sheet="Коротко о нас",
 facts=[("Кто мы","Пара, вместе 20 лет, обеим по 39"),("Что ищем","Квартиру с мебелью в Барселоне, преимущественно центр"),("Срок","От 11 месяцев, готовы и на темпораду"),("Заезд","С 14 февраля"),("Бюджет","До 1 800 € в месяц"),
        ("Работа","Владелица российской IT-⁠компании и управляющий партнер этой компании, а также IT-⁠аналитик в компании из США"),("Доход","Высокий и стабильный"),("Документы","Предоставим все бумаги и подтверждение дохода"),("Дома","Не курим, не пьем, вечеринок не устраиваем. Все время работаем 👩‍💻")],
 workh="Работа, на которую можно положиться",
 workp="У нас высокий стабильный доход, и мы готовы по запросу подтвердить занятость и заработок.",
 a=dict(name="Алена", role="Владелица IT-⁠бизнеса, консультант, преподаватель", alt="Портрет Алены", ps=[
  "Я Алена Мумладзе. Владею IT-⁠компанией и более 15 лет работаю в интернет-маркетинге и бизнесе. Основала диджитал-агентство <a href='https://hot-head.ru/' target='_blank' rel='noopener noreferrer'>HotHeads Band</a>, которым мы руководим вместе с Кристиной, и консультирую крупные российские и международные бренды по маркетингу, бизнесу, AI.",
  "Помогаю владельцам бизнеса разбираться в результатах, улучшать маркетинг и расти системно.",
  "Читала лекции в российских вузах (НИУ ВШЭ, СПбГУ), онлайн-школах «Нетология» и Skillbox, выступаю на отраслевых конференциях."],
  links=[("https://mumladze.ru/","Личный сайт Алены"),("https://hot-head.ru/","HotHeads Band")]),
 k=dict(name="Кристина", role="IT-⁠аналитик, сооснователь агентства", alt="Портрет Кристины", ps=[
  "Я Кристина Федорова. Руковожу агентством <a href='https://hot-head.ru/' target='_blank' rel='noopener noreferrer'>HotHeads Band</a> и работаю IT-⁠аналитиком в американской компании <a href='https://www.nbseconsulting.com/' target='_blank' rel='noopener noreferrer'>NBSE Consulting</a>. Она помогает бизнесу связывать системы, улучшать процессы и лучше использовать данные.",
  "За плечами не менее 15 лет опыта в бизнесе, маркетинговом консалтинге и управлении агентством. Кроме того, развиваю свой проект по веб- и мобильной разработке.",
  "Еще я профессионально занималась танцами. 💃"],
  links=[("https://www.nbseconsulting.com/","NBSE Consulting"),("https://hot-head.ru/","HotHeads Band")]),
 homeh="Как мы живем",
 homep="Мы спокойные и аккуратные, любим свою работу и животных. В свободное время ходим по музеям и выставкам, гуляем, встречаемся с друзьями.",
 home=[("Чистота и порядок","Регулярно убираем, следим за кухней и ванной и не забываем о мелочах, благодаря которым квартира остается в хорошем состоянии. Даже возим за собой свой робот-пылесос 🤖"),
  ("Бережно к вашим вещам","Аккуратно обращаемся с мебелью, полами и техникой, соблюдаем правила ухода.")],
 freyah="Знакомьтесь, Фрея", freyalead="Это малышка у нас на руках.",
 freyap="Мы взяли Фрею из приюта. Она была запуганной и травмированной, а сейчас довольная, веселая и упитанная собака, член нашей семьи.</p><p>Она очень маленькая, весит всего 8 кг, милая, спокойная и воспитанная. Когда мы уходим, остается спокойной: не лает, не мешает соседям и не портит мебель, просто спит, как старая бабка, на своей лежанке 👵 Еще она совершенно ничем не пахнет — нам досталась единственная в мире собака вообще без запаха 🙂",
 together="Мы втроем у моря, Фрея на руках",
 freyaalt="Фрея, наша небольшая черно-рыжая собака, на руках у ярко-синей двери",
 conth="Давайте договоримся о просмотре",
 contp="Звоните или пишите любой из нас (говорим по-русски и по-английски, по-испански — пока с переводчиком).",
 call="Позвонить: {n}, {p}", sms="SMS", hint="Кнопки <span class='onwide'>справа </span>WhatsApp и Telegram открывают чат с готовым приветствием. Перед отправкой его можно изменить.",
 msg="¡Hola, {n}! Me gustaría hablar sobre el alquiler de un piso.", voc=dict(alena="Alena",kristina="Kristina"),
)
T["ru"].update(
 sup="Фрея на сапборде, на руках, позади камыши",
 stageh="Наши выступления на конференциях",
 stage=[('Выступление с микрофоном', '«Суровый Питерский Форум»'), ('Выступление у слайда', 'Конференция «Стачка»'), ('Полный зал во время выступления', '«Суровый Питерский Форум», зал'), ('Выступление у экрана форума', 'EFEA, Евразийский ивент-форум'), ('Группа из семи человек у пресс-волла', '«Суровый Питерский SMM», наша команда')],
 steps="С Фреей на руках на лестнице над городом", 
 storyh="Двадцать лет вместе, теперь в Испании",
 story=["Мы вместе 20 лет и построили IT-бизнес в России. Теперь переехали в Испанию, чтобы жить здесь и развивать его здесь.",
  "Работаем и с США: Кристина IT-аналитик в американской компании."],
 bizh="Чем мы занимаемся", bizp="Делаем приложения и контент, приводим компаниям трафик и ведем рекламу. Вот несколько примеров.",
 ex=[("app-wildfire","https://wildfire-map.org/","US Wildfire Tracker","Приложение и сайт с живой картой лесных пожаров в США."),
  ("app-pik","https://chat-downloader.com/","Pik","Расширение для Chrome, которое сохраняет чаты и проекты Claude в файлы.")],
 work2=[("Реклама и трафик","Кампании для магазинов, вузов, отелей и театров. Результаты опубликованы в кейсах.","https://hot-head.ru/keisi","Посмотреть кейсы"),
  ("Контент","Статьи и продвижение в поиске, в том числе блог о маркетинге и ИИ.","https://hot-head.ru/blog","Читать блог")],
 clih="Некоторые наши клиенты",
 awh="Награды «Рейтинга Рунета», 2026", awp="Наше агентство HotHeads Band среди агентств таргетированной рекламы России:",
 aw=[("20","20 место в общем рейтинге"),("3","3 место в коммерческом образовании"),("4","4 место в образовании")], awalt="Диплом «Рейтинга Рунета» 2026: ")
T["ru"].update(
 statsh="Наше агентство", more50=("И еще более 50 ниш", "Реализовали более 6,1 млн евро рекламных бюджетов"), stats=["год основания", "сотрудников", "клиентов"],
 reelsh="Наши рилсы", reelsmore="Все рилсы в Инстаграме Алены", reels=["Проверяем рекламное агентство: стратег", "Проверяем рекламное агентство: процессы", "Проверяем рекламное агентство: один сотрудник на все", "Проверяем рекламное агентство: ниши", "Проверяем рекламное агентство: кейсы"],
 # sources: new-retail.ru 05.2024, corp.cian.ru 2025, career.habr.com/companies/tutu, figures.hse.ru, unisender.com/ru/about, kommersant.ru/doc/6904890
 clients=[("ТВОЕ", "Сеть магазинов одежды: около 350 магазинов в России"), ("Циан", "Сервис недвижимости: 20 млн посетителей в месяц"),
  ("Туту", "Билеты и путешествия: около 40 млн посетителей в месяц"), ("НИУ ВШЭ", "Университет: 62 тысячи студентов, кампусы в четырех городах"),
  ("Unisender", "Сервис рассылок: более 870 тысяч клиентов"), ("Лакра", "Производитель красок: 65 тысяч тонн продукции в год"), ("VitaMeal", "Российский производитель БАДов")],
 galleryh="Наши фото", galleryui=("Открыть фото крупно", "Закрыть", "Назад", "Вперед"), videoui="Видео",
 homealt="Кристина на диване",
 gallery=["Алена и Кристина на скалах у моря на закате", "Кристина с Фреей на пляже", "Алена и Кристина на вечерней прогулке", "Кристина с букетом на балконе в Барселоне", "Алена на концерте", "Алена и Кристина на набережной у моря", "Кофе с выпечкой в кафе", "Алена на набережной", "Алена на «Суровом Питерском Форуме»"],
 cardpic=dict(kristina=("Кристина танцует, вокруг стоят зрители", "Смотреть видео: Кристина танцует"), alena=("Алена с микрофоном рассказывает об ошибках в рекламе в Telegram", "Смотреть видео: Алена выступает на «Стачке»")),
 comic=dict(h="Что же насчет шерсти...", alt="Комикс «Операция „Шубка“»: пушистая собачка ищет дом, ее берут, а шубки почти нет. «Главное очаровать, а пушистость дело наживное»"),
 freyamore=["Фрея сидит в розовом свитере и смотрит в камеру", "Фрея в синем костюме на прогулке среди цветов и пальм", "Фрея улыбается и смотрит в камеру", "Алена и Кристина с Фреей на улице старого города", "Фрея с высунутым языком на диванчике в торговом центре"])
HH = "<a href='https://hot-head.ru/' target='_blank' rel='noopener noreferrer'>HotHeads Band</a>"
NBSE = "<a href='https://www.nbseconsulting.com/' target='_blank' rel='noopener noreferrer'>NBSE Consulting</a>"

T["es"] = dict(
 title="Alena y Kristina · Un hogar en España",
 desc="Alena y Kristina buscan piso en Barcelona para una estancia larga, desde el 14 de febrero, hasta 1.800 € al mes. Ingresos altos y estables y una vida tranquila.",
 ogdesc="Nuestro trabajo, cómo vivimos y cómo contactar con nosotras. Una presentación personal para propietarios.",
 skip="Ir a la presentación", names="Buscamos piso en&nbsp;Barcelona", top="Volver arriba",
 navlabel="Navegación principal", langlabel="Idioma", nav=["Quiénes somos", "Contacto"],
 h1="Hola, somos Alena y&nbsp;Kristina",
 sub="Buscamos en&nbsp;Barcelona un piso al que podamos llamar hogar.",
 lead="Llevamos 20 años juntas, tenemos una empresa de IT que va muy bien en Rusia y nos hemos mudado a España para vivir y trabajar aquí. Buscamos un piso de alquiler para una estancia larga en Barcelona (desde el&nbsp;14&nbsp;de&nbsp;febrero). Estamos abiertas a cualquier opción. Presupuesto: hasta 1.800&nbsp;€.",
 cta="Contactar con nosotras",
 famalt="Alena y Kristina sonríen abrazadas",
 sheet="Quiénes somos, en pocas palabras",
 facts=[("Quiénes somos","Una pareja, juntas desde hace 20 años, las dos de 39"),("Qué buscamos","Un piso amueblado en Barcelona, preferiblemente en el centro"),("Duración","Desde 11 meses; también nos encaja un contrato de temporada"),("Entrada","Desde el 14 de febrero"),("Presupuesto","Hasta 1.800 € al mes"),
        ("Trabajo","Dueña de una empresa rusa de IT y socia directora de esa misma empresa, que además es analista de IT en una compañía de EE. UU."),("Ingresos","Altos y estables"),("Documentación","Os daremos todos los papeles y justificantes de ingresos"),("En casa","No fumamos, no bebemos y no hacemos fiestas. Nos pasamos el día trabajando 👩‍💻")],
 workh="Un trabajo que da confianza",
 workp="Tenemos ingresos altos y estables y, si lo pedís, os facilitaremos justificantes de trabajo y de ingresos.",
 a=dict(name="Alena", role="Empresaria de IT, consultora y formadora", alt="Retrato de Alena", ps=[
  f"Soy Alena Mumladze. Tengo una empresa de IT y llevo más de 15 años en el marketing digital y los negocios. Fundé la agencia digital {HH}, que dirigimos Kristina y yo, y asesoro a grandes marcas rusas e internacionales en marketing, negocio e IA.",
  "Ayudo a empresarios a entender sus resultados, mejorar su marketing y crecer con método.",
  "He dado clases en universidades rusas (HSE y la Universidad Estatal de San Petersburgo) y en las escuelas online Netology y Skillbox, y doy charlas en congresos del sector."],
  links=[("https://mumladze.ru/","Web personal de Alena"),("https://hot-head.ru/","HotHeads Band")]),
 k=dict(name="Kristina", role="Analista de IT y cofundadora de la agencia", alt="Retrato de Kristina", ps=[
  f"Soy Kristina Fedorova. Dirijo la agencia {HH} y trabajo como analista de IT en la empresa estadounidense {NBSE}, que ayuda a otras compañías a conectar sus sistemas, mejorar sus procesos y aprovechar mejor sus datos.",
  "Tengo al menos 15 años de experiencia en negocios, consultoría de marketing y dirección de agencias. Además, desarrollo mi propio proyecto de aplicaciones web y móviles.",
  "También me dediqué profesionalmente al baile. 💃"],
  links=[("https://www.nbseconsulting.com/","NBSE Consulting"),("https://hot-head.ru/","HotHeads Band")]),
 homeh="Cómo vivimos",
 homep="Somos tranquilas y ordenadas, nos encantan nuestro trabajo y los animales. En nuestro tiempo libre vamos a museos y exposiciones, paseamos y quedamos con amigos.",
 home=[("Limpieza y orden","Limpiamos con regularidad, mantenemos la cocina y el baño en orden y no olvidamos los pequeños detalles que conservan bien un piso. Hasta viajamos con nuestro propio robot aspirador 🤖"),
  ("Cuidado con vuestras cosas","Tratamos con cuidado los muebles, los suelos y los electrodomésticos y seguimos las instrucciones de uso.")],
 freyah="Os presentamos a Freya", freyalead="Es la pequeña que llevamos en brazos.",
 freyap="Adoptamos a Freya en una protectora. Llegó asustada y traumatizada, y hoy es una perrita feliz, alegre y rellenita, una más de la familia.</p><p>Es muy pequeña, pesa solo 8 kg, y es dulce, tranquila y educada. Cuando salimos, se queda tranquila: no ladra, no molesta a los vecinos y no estropea los muebles. Duerme en su camita como una abuelita 👵 Y no huele a nada de nada: nos ha tocado el único perro del mundo sin olor 🙂",
 together="Las tres junto al mar, con Freya en brazos",
 freyaalt="Freya, nuestra perrita negra y marrón, en brazos delante de una puerta azul",
 conth="¿Quedamos para ver el piso?",
 contp="Llamad o escribid a cualquiera de las dos. Hablamos ruso e inglés; en español, de momento, nos ayuda un traductor.",
 call="Llamar a {n}: {p}", sms="SMS", hint="Los botones de WhatsApp y Telegram abren un chat con un saludo ya escrito. Podéis cambiarlo antes de enviarlo.",
 msg="¡Hola, {n}! Me gustaría hablar sobre el alquiler de un piso.", voc=dict(alena="Alena",kristina="Kristina"),
 steps="Con Freya en brazos en unas escaleras sobre la ciudad",
 sup="Freya en brazos sobre una tabla de paddle surf, con juncos al fondo",
 stageh="Nuestras ponencias en congresos",
 stage=[("Una ponencia con el micrófono en la mano","Surovy Piter Forum"),("Una ponencia delante de una diapositiva","Congreso Stachka"),("La sala llena durante una ponencia","Surovy Piter Forum, el público"),("Una ponencia junto a la pantalla del foro","EFEA, Foro Euroasiático de Eventos"),("Un grupo de siete personas en el photocall","Surovy Piter SMM, nuestro equipo")],
 storyh="Veinte años juntas, ahora en España",
 story=["Llevamos 20 años juntas y creamos nuestra empresa de IT en Rusia. Ahora nos hemos mudado a España para vivir aquí y hacerla crecer desde aquí.",
  "También trabajamos con Estados Unidos: Kristina es analista de IT en una empresa estadounidense."],
 bizh="A qué nos dedicamos", bizp="Hacemos aplicaciones y contenidos, llevamos tráfico a las empresas y gestionamos su publicidad. Aquí tenéis algunos ejemplos.",
 ex=[("app-wildfire","https://wildfire-map.org/","US Wildfire Tracker","Una aplicación y una web con un mapa en directo de los incendios forestales en Estados Unidos."),
  ("app-pik","https://chat-downloader.com/","Pik","Una extensión de Chrome que guarda los chats y proyectos de Claude en archivos.")],
 work2=[("Publicidad y tráfico","Campañas para tiendas, universidades, hoteles y teatros, con los resultados publicados como casos de éxito.","https://hot-head.ru/keisi","Ver los casos"),
  ("Contenidos","Artículos y posicionamiento en buscadores, incluido un blog sobre marketing e IA.","https://hot-head.ru/blog","Leer el blog")],
 clih="Algunos de nuestros clientes",
 awh="Premios Runet Rating 2026", awp="Nuestra agencia HotHeads Band en la clasificación de agencias de publicidad segmentada de Rusia:",
 aw=[("20","20.º puesto general"),("3","3.er puesto en formación comercial"),("4","4.º puesto en educación")], awalt="Diploma Runet Rating 2026: ",
 statsh="Nuestra agencia", more50=("Y más de 50 nichos más", "Hemos gestionado más de 6,1 millones de euros en presupuestos publicitarios"), stats=["año de fundación", "empleados", "clientes"],
 reelsh="Nuestros reels", reelsmore="Todos los reels en el Instagram de Alena", reels=["Cómo elegir una agencia de publicidad: el estratega", "Cómo elegir una agencia de publicidad: los procesos", "Cómo elegir una agencia de publicidad: una sola persona para todo", "Cómo elegir una agencia de publicidad: los nichos", "Cómo elegir una agencia de publicidad: los casos de éxito"],
 clients=[("TVOE", "Cadena de moda con unas 350 tiendas en Rusia"), ("Cian", "Portal inmobiliario con 20 millones de visitantes al mes"),
  ("Tutu", "Billetes y viajes: unos 40 millones de visitantes al mes"), ("Universidad HSE", "62.000 estudiantes y campus en cuatro ciudades"),
  ("Unisender", "Servicio de email marketing con más de 870.000 clientes"), ("Lakra", "Fabricante de pinturas: 65.000 toneladas al año"), ("VitaMeal", "Fabricante ruso de complementos alimenticios")],
 galleryh="Nuestras fotos", galleryui=("Ver la foto en grande", "Cerrar", "Anterior", "Siguiente"), videoui="Vídeo",
 homealt="Kristina en el sofá",
 gallery=["Alena y Kristina en unas rocas junto al mar, al atardecer", "Kristina con Freya en la playa", "Alena y Kristina en un paseo nocturno", "Kristina con un ramo de flores en un balcón de Barcelona", "Alena en un concierto", "Alena y Kristina en un paseo marítimo", "Café y bollería en una cafetería", "Alena junto al río", "Alena en el Surovy Piter Forum"],
 cardpic=dict(kristina=("Kristina baila rodeada de público", "Ver el vídeo: Kristina baila"), alena=("Alena, con el micrófono, habla de los errores en la publicidad en Telegram", "Ver el vídeo: Alena da una charla en Stachka")),
 cardnote=dict(alena="Congreso Stachka. En la pantalla: «4 errores en Telegram Ads que os cuestan la mitad del presupuesto».", kristina="En el vídeo pone: «A tope hasta las 8 de la tarde. Y después, a la cama»."),
 comic=dict(h="¿Y qué pasa con el pelo?", alt="Cómic «Operación Abrigo» sobre Freya, en ruso; la traducción está debajo",
  note="<b>«Operación Abrigo»</b><br>1. Anuncio: «Perrita cariñosa y peluda busca casa». Freya: «Lo importante es dar buena imagen».<br>2. «¡Qué mona! ¡Qué peludita!» «Je, je, el plan funciona».<br>3. «¡¿Y dónde está todo el pelo?!» «Oye, que el anuncio no decía nada de garantía de por vida».<br>4. El engaño ha funcionado. «Lo importante es enamorar; el pelo ya vendrá»."),
 freyamore=["Freya, sentada con un jersey rosa, mira a la cámara", "Freya con un traje azul, de paseo entre flores y palmeras", "Freya sonríe a la cámara", "Alena y Kristina con Freya en una calle del casco antiguo", "Freya con la lengua fuera en el sofá de un centro comercial"])

T["ca"] = dict(
 title="Alena i Kristina · Una llar a Espanya",
 desc="L’Alena i la Kristina busquen pis a Barcelona per a una estada llarga, a partir del 14 de febrer, fins a 1.800 € al mes. Ingressos alts i estables i una vida tranquil·la.",
 ogdesc="La nostra feina, com vivim i com contactar amb nosaltres. Una presentació personal per a propietaris.",
 skip="Ves a la presentació", names="Busquem pis a&nbsp;Barcelona", top="Torna a dalt",
 navlabel="Navegació principal", langlabel="Idioma", nav=["Qui som", "Contacte"],
 h1="Hola, som l’Alena i&nbsp;la&nbsp;Kristina",
 sub="Busquem a&nbsp;Barcelona un pis que puguem anomenar casa nostra.",
 lead="Fa 20 anys que estem juntes, tenim una empresa d’IT que va molt bé a Rússia i ens hem mudat a Espanya per viure-hi i treballar-hi. Busquem un pis de lloguer per a una estada llarga a Barcelona (a partir del&nbsp;14&nbsp;de&nbsp;febrer). Estem obertes a qualsevol opció. Pressupost: fins a 1.800&nbsp;€.",
 cta="Contacteu amb nosaltres",
 famalt="L’Alena i la Kristina somriuen abraçades",
 sheet="Qui som, en poques paraules",
 facts=[("Qui som","Una parella, juntes des de fa 20 anys, totes dues de 39"),("Què busquem","Un pis moblat a Barcelona, preferiblement al centre"),("Durada","A partir d’11 mesos; també ens va bé un contracte de temporada"),("Entrada","A partir del 14 de febrer"),("Pressupost","Fins a 1.800 € al mes"),
        ("Feina","Propietària d’una empresa russa d’IT i sòcia directora de la mateixa empresa, que a més és analista d’IT en una companyia dels EUA"),("Ingressos","Alts i estables"),("Documentació","Us donarem tots els papers i justificants d’ingressos"),("A casa","No fumem, no bevem i no fem festes. Ens passem el dia treballant 👩‍💻")],
 workh="Una feina que dona confiança",
 workp="Tenim uns ingressos alts i estables i, si ens ho demaneu, us facilitarem justificants de feina i d’ingressos.",
 a=dict(name="Alena", role="Empresària d’IT, consultora i formadora", alt="Retrat de l’Alena", ps=[
  f"Soc l’Alena Mumladze. Tinc una empresa d’IT i fa més de 15 anys que treballo en el màrqueting digital i els negocis. Vaig fundar l’agència digital {HH}, que dirigim la Kristina i jo, i assessoro grans marques russes i internacionals en màrqueting, negoci i IA.",
  "Ajudo empresaris a entendre els seus resultats, millorar el màrqueting i créixer amb mètode.",
  "He fet classes en universitats russes (HSE i la Universitat Estatal de Sant Petersburg) i a les escoles en línia Netology i Skillbox, i faig xerrades en congressos del sector."],
  links=[("https://mumladze.ru/","Web personal de l’Alena"),("https://hot-head.ru/","HotHeads Band")]),
 k=dict(name="Kristina", role="Analista d’IT i cofundadora de l’agència", alt="Retrat de la Kristina", ps=[
  f"Soc la Kristina Fedorova. Dirigeixo l’agència {HH} i treballo com a analista d’IT a l’empresa nord-americana {NBSE}, que ajuda altres companyies a connectar els seus sistemes, millorar els processos i aprofitar millor les dades.",
  "Tinc com a mínim 15 anys d’experiència en negocis, consultoria de màrqueting i direcció d’agències. A més, desenvolupo el meu propi projecte d’aplicacions web i mòbils.",
  "També em vaig dedicar professionalment al ball. 💃"],
  links=[("https://www.nbseconsulting.com/","NBSE Consulting"),("https://hot-head.ru/","HotHeads Band")]),
 homeh="Com vivim",
 homep="Som tranquil·les i endreçades, ens encanten la nostra feina i els animals. En el temps lliure anem a museus i exposicions, passegem i quedem amb els amics.",
 home=[("Neteja i ordre","Netegem sovint, mantenim la cuina i el bany en ordre i no oblidem els petits detalls que conserven bé un pis. Fins i tot viatgem amb el nostre propi robot aspirador 🤖"),
  ("Cura amb les vostres coses","Tractem amb cura els mobles, el terra i els electrodomèstics i seguim les instruccions d’ús.")],
 freyah="Us presentem la Freya", freyalead="És la petita que portem a coll.",
 freyap="Vam adoptar la Freya en una protectora. Va arribar espantada i traumatitzada, i avui és una gosseta feliç, alegre i grassoneta, una més de la família.</p><p>És molt petita, només pesa 8 kg, i és dolça, tranquil·la i ben educada. Quan sortim, es queda tranquil·la: no borda, no molesta els veïns i no fa malbé els mobles. Dorm al seu llitet com una iaia 👵 I no fa olor de res: ens ha tocat l’únic gos del món sense olor 🙂",
 together="Totes tres a la vora del mar, amb la Freya a coll",
 freyaalt="La Freya, la nostra gosseta negra i marró, a coll davant d’una porta blava",
 conth="Quedem per veure el pis?",
 contp="Truqueu o escriviu a qualsevol de les dues. Parlem rus i anglès; en espanyol, de moment, ens ajuda un traductor.",
 call="Truca a {n}: {p}", sms="SMS", hint="Els botons de WhatsApp i Telegram obren un xat amb una salutació ja escrita en espanyol. La podeu canviar abans d’enviar-la.",
 msg="¡Hola, {n}! Me gustaría hablar sobre el alquiler de un piso.", voc=dict(alena="Alena",kristina="Kristina"),
 steps="Amb la Freya a coll en unes escales sobre la ciutat",
 sup="La Freya a coll sobre una taula de pàdel surf, amb canyes al fons",
 stageh="Les nostres ponències en congressos",
 stage=[('Una ponència amb el micròfon a la mà', 'Surovy Piter Forum'), ('Una ponència davant d’una diapositiva', 'Congrés Stachka'), ('La sala plena durant una ponència', 'Surovy Piter Forum, el públic'), ('Una ponència al costat de la pantalla del fòrum', 'EFEA, Fòrum Eurasiàtic d’Esdeveniments'), ('Un grup de set persones al photocall', 'Surovy Piter SMM, el nostre equip')],
 storyh="Vint anys juntes, ara a Espanya",
 story=["Fa 20 anys que estem juntes i vam crear la nostra empresa d’IT a Rússia. Ara ens hem mudat a Espanya per viure-hi i fer-la créixer des d’aquí.",
  "També treballem amb els Estats Units: la Kristina és analista d’IT en una empresa nord-americana."],
 bizh="A què ens dediquem", bizp="Fem aplicacions i continguts, portem trànsit a les empreses i en gestionem la publicitat. Aquí en teniu alguns exemples.",
 ex=[("app-wildfire","https://wildfire-map.org/","US Wildfire Tracker","Una aplicació i un web amb un mapa en directe dels incendis forestals als Estats Units."),
  ("app-pik","https://chat-downloader.com/","Pik","Una extensió de Chrome que desa els xats i projectes de Claude en fitxers.")],
 work2=[("Publicitat i trànsit","Campanyes per a botigues, universitats, hotels i teatres, amb els resultats publicats com a casos d’èxit.","https://hot-head.ru/keisi","Mireu els casos"),
  ("Continguts","Articles i posicionament en cercadors, inclòs un blog sobre màrqueting i IA.","https://hot-head.ru/blog","Llegiu el blog")],
 clih="Alguns dels nostres clients",
 awh="Premis Runet Rating 2026", awp="La nostra agència HotHeads Band en el rànquing d’agències de publicitat segmentada de Rússia:",
 aw=[("20","20è lloc general"),("3","3r lloc en formació comercial"),("4","4t lloc en educació")], awalt="Diploma Runet Rating 2026: ",
 statsh="La nostra agència", more50=("I més de 50 nínxols més", "Hem gestionat més de 6,1 milions d’euros en pressupostos publicitaris"), stats=["any de fundació", "empleats", "clients"],
 reelsh="Els nostres reels", reelsmore="Tots els reels a l’Instagram de l’Alena", reels=["Com triar una agència de publicitat: l’estrateg", "Com triar una agència de publicitat: els processos", "Com triar una agència de publicitat: una sola persona per a tot", "Com triar una agència de publicitat: els nínxols", "Com triar una agència de publicitat: els casos d’èxit"],
 clients=[("TVOE", "Cadena de moda amb unes 350 botigues a Rússia"), ("Cian", "Portal immobiliari amb 20 milions de visitants al mes"),
  ("Tutu", "Bitllets i viatges: uns 40 milions de visitants al mes"), ("Universitat HSE", "62.000 estudiants i campus en quatre ciutats"),
  ("Unisender", "Servei d’email màrqueting amb més de 870.000 clients"), ("Lakra", "Fabricant de pintures: 65.000 tones l’any"), ("VitaMeal", "Fabricant rus de complements alimentaris")],
 galleryh="Les nostres fotos", galleryui=("Mostra la foto en gran", "Tanca", "Anterior", "Següent"), videoui="Vídeo",
 homealt="La Kristina al sofà",
 gallery=["L’Alena i la Kristina en unes roques vora el mar, a la posta de sol", "La Kristina amb la Freya a la platja", "L’Alena i la Kristina en un passeig nocturn", "La Kristina amb un ram de flors en un balcó de Barcelona", "L’Alena en un concert", "L’Alena i la Kristina en un passeig marítim", "Cafè i pasta en una cafeteria", "L’Alena vora el riu", "L’Alena al Surovy Piter Forum"],
 cardpic=dict(kristina=("La Kristina balla envoltada de públic", "Mira el vídeo: la Kristina balla"), alena=("L’Alena, amb el micròfon, parla dels errors en la publicitat a Telegram", "Mira el vídeo: l’Alena fa una xerrada a Stachka")),
 cardnote=dict(alena="Congrés Stachka. A la pantalla: «4 errors a Telegram Ads que us costen la meitat del pressupost».", kristina="Al vídeo hi diu: «A tota fins a les 8 del vespre. I després, al llit»."),
 comic=dict(h="I què passa amb el pèl?", alt="Còmic «Operació Abric» sobre la Freya, en rus; la traducció és a sota",
  note="<b>«Operació Abric»</b><br>1. Anunci: «Gosseta afectuosa i peluda busca casa». Freya: «L’important és fer bona impressió».<br>2. «Que bufona! Que peludeta!» «He, he, el pla funciona».<br>3. «I on és tot el pèl?!» «Ei, que l’anunci no deia res de garantia de per vida».<br>4. L’engany ha funcionat. «L’important és enamorar; el pèl ja vindrà»."),
 freyamore=["La Freya, asseguda amb un jersei rosa, mira la càmera", "La Freya amb un vestit blau, de passeig entre flors i palmeres", "La Freya somriu a la càmera", "L’Alena i la Kristina amb la Freya en un carrer del nucli antic", "La Freya amb la llengua fora al sofà d’un centre comercial"])

T["en"] = dict(
 title="Alena & Kristina · A home in Spain",
 desc="Alena and Kristina are looking for a long-term apartment in Barcelona from 14 February, up to €1,800 a month. High, stable income and a quiet way of life.",
 ogdesc="Our work, how we live, and how to get in touch. A personal introduction for landlords.",
 skip="Skip to introduction", names="Looking for a home in&nbsp;Barcelona", top="Back to top",
 navlabel="Main navigation", langlabel="Language", nav=["About us", "Contact"],
 h1="Hi, we’re Alena and&nbsp;Kristina",
 sub="We’re looking for a place in&nbsp;Barcelona to call home.",
 lead="We’ve been together for 20 years, we run a successful IT business in Russia, and we’ve moved to Spain to live and work here. We’re looking for a long-term rental in Barcelona (from&nbsp;14&nbsp;February) and are open to all options. Our budget is up to €1,800.",
 cta="Get in touch",
 famalt="Alena and Kristina smiling, cheek to cheek",
 sheet="Us at a glance",
 facts=[("Who we are","A couple, together for 20 years, both 39"),("Looking for","A furnished apartment in Barcelona, ideally in the centre"),("Length of stay","From 11 months; a seasonal contract (temporada) also works"),("Move-in","From 14 February"),("Budget","Up to €1,800 a month"),
        ("Work","The owner of a Russian IT company and its managing partner, who is also an IT analyst at a US company"),("Income","High and stable"),("Paperwork","We’ll provide all documents and proof of income"),("At home","No smoking, no drinking, no parties. We’re always working 👩‍💻")],
 workh="Work you can rely on",
 workp="We have a high, stable income and are happy to provide proof of employment and earnings on request.",
 a=dict(name="Alena", role="IT business owner, consultant, educator", alt="Portrait of Alena", ps=[
  f"I’m Alena Mumladze. I own an IT company and have worked in digital marketing and business for more than 15 years. I founded the digital agency {HH}, which Kristina and I run together, and I advise major Russian and international brands on marketing, business and AI.",
  "I help business owners make sense of their results, improve their marketing and grow systematically.",
  "I have lectured at Russian universities (HSE and Saint Petersburg State University) and at the online schools Netology and Skillbox, and I speak at industry conferences."],
  links=[("https://mumladze.ru/","Alena’s personal website"),("https://hot-head.ru/","HotHeads Band")]),
 k=dict(name="Kristina", role="IT analyst, agency co-founder", alt="Portrait of Kristina", ps=[
  f"I’m Kristina Fedorova. I run the agency {HH} and work as an IT analyst at the US company {NBSE}, which helps businesses connect their systems, improve their processes and make better use of their data.",
  "I have at least 15 years of experience in business, marketing consulting and agency management. I’m also building my own web and mobile development project.",
  "I used to dance professionally, too. 💃"],
  links=[("https://www.nbseconsulting.com/","NBSE Consulting"),("https://hot-head.ru/","HotHeads Band")]),
 homeh="How we live",
 homep="We’re calm, tidy people who love our work and love animals. In our free time we go to museums and exhibitions, take walks and meet up with friends.",
 home=[("Clean and tidy","We clean regularly, look after the kitchen and bathroom, and remember the little things that keep an apartment in good condition. We even travel with our own robot vacuum 🤖"),
  ("Careful with your things","We’re careful with furniture, floors and appliances, and we follow the care instructions.")],
 freyah="Meet Freya", freyalead="She’s the little one in our arms.",
 freyap="We adopted Freya from a shelter. She was frightened and traumatised, and now she’s a happy, cheerful, well-fed dog and part of the family.</p><p>She’s very small, just 8 kg, and she’s sweet, calm and well behaved. When we go out, she stays calm: she doesn’t bark, bother the neighbours or damage the furniture. She just sleeps in her bed like an old granny 👵 She also doesn’t smell of anything at all. We somehow got the only odourless dog in the world 🙂",
 together="The three of us by the sea, with Freya in our arms",
 freyaalt="Freya, our small black and tan dog, held in front of a bright blue door",
 conth="Let’s arrange a viewing",
 contp="Call or write to either of us. We speak Russian and English; for Spanish we use a translator for now.",
 call="Call {n} at {p}", sms="SMS", hint="The WhatsApp and Telegram buttons open a chat with a short greeting already written in Spanish. You can edit it before sending.",
 msg="¡Hola, {n}! Me gustaría hablar sobre el alquiler de un piso.", voc=dict(alena="Alena",kristina="Kristina"),
 steps="With Freya in our arms on a flight of steps above the city",
 sup="Freya on a paddleboard, held close, with reeds behind",
 stageh="Our conference talks",
 stage=[('A talk with a microphone in hand', 'Surovy Piter Forum'), ('A talk in front of a slide', 'Stachka conference'), ('A full hall during a talk', 'Surovy Piter Forum, the audience'), ('A talk beside the forum screen', 'EFEA, the Eurasian Event Forum'), ('A group of seven at the event’s press wall', 'Surovy Piter SMM, our team')],
 storyh="Twenty years together, now in Spain",
 story=["We’ve been together for 20 years and built our IT business in Russia. Now we’ve moved to Spain to live here and grow it here.",
  "We also work with the US: Kristina is an IT analyst for an American company."],
 bizh="What we do", bizp="We make apps and content, bring companies traffic and run their advertising. Here are a few examples.",
 ex=[("app-wildfire","https://wildfire-map.org/","US Wildfire Tracker","An app and website with a live map of wildfires in the United States."),
  ("app-pik","https://chat-downloader.com/","Pik","A Chrome extension that saves Claude chats and projects as files.")],
 work2=[("Advertising and traffic","Campaigns for shops, universities, hotels and theatres, with the results published as case studies.","https://hot-head.ru/keisi","See our case studies"),
  ("Content","Articles and search promotion, including a blog on marketing and AI.","https://hot-head.ru/blog","Read our blog")],
 clih="Some of our clients",
 awh="Runet Rating awards, 2026", awp="Our agency HotHeads Band in Russia’s ranking of targeted advertising agencies:",
 aw=[("20","20th overall"),("3","3rd in commercial education"),("4","4th in education")], awalt="Runet Rating 2026 diploma: ",
 statsh="Our agency", more50=("Plus 50+ more niches", "We’ve managed over €6.1 million in advertising budgets"), stats=["founded", "employees", "clients"],
 reelsh="Our reels", reelsmore="All reels on Alena’s Instagram", reels=["How to choose an ad agency: the strategist", "How to choose an ad agency: processes", "How to choose an ad agency: one person doing it all", "How to choose an ad agency: niches", "How to choose an ad agency: case studies"],
 clients=[("TVOE", "Clothing chain with about 350 stores in Russia"), ("Cian", "Property portal with 20 million visitors a month"),
  ("Tutu", "Tickets and travel: about 40 million visitors a month"), ("HSE University", "62,000 students, campuses in four cities"),
  ("Unisender", "Email marketing service with over 870,000 clients"), ("Lakra", "Paint manufacturer: 65,000 tonnes a year"), ("VitaMeal", "Russian maker of dietary supplements")],
 galleryh="Our photos", galleryui=("View larger photo", "Close", "Back", "Next"), videoui="Video",
 homealt="Kristina on the sofa",
 gallery=["Alena and Kristina on seaside rocks at sunset", "Kristina with Freya on the beach", "Alena and Kristina on an evening walk", "Kristina with a bouquet on a balcony in Barcelona", "Alena at a concert", "Alena and Kristina on a seafront promenade", "Coffee and a pastry in a café", "Alena by the river", "Alena at Surovy Piter Forum"],
 cardpic=dict(kristina=("Kristina dancing in a circle of onlookers", "Watch the video: Kristina dancing"), alena=("Alena with a microphone, speaking about mistakes in Telegram advertising", "Watch the video: Alena speaking at Stachka")),
 cardnote=dict(alena="Stachka conference. On the screen: “4 Telegram Ads mistakes that cost you half your budget”."),
 comic=dict(h="But what about the fur?", alt="A comic about Freya, “Operation Fur Coat”, in Russian; the translation is below",
  note="<b>“Operation Fur Coat”</b><br>1. Ad: “Affectionate, fluffy dog looking for a home.” Freya: “It’s all about the image.”<br>2. “So cute! So fluffy!” “Heh heh, the plan is working.”<br>3. “Where did all the fur go?!” “Hey, the ad never mentioned a lifetime guarantee.”<br>4. The trick worked. “Charm them first, the fluff can come later.”"),
 freyamore=["Freya sitting in a pink jumper, looking at the camera", "Freya in a blue outfit on a walk among flowers and palm trees", "Freya smiling at the camera", "Alena and Kristina with Freya on an old-town street", "Freya with her tongue out on a sofa in a shopping centre"])

ICONS = {  # Simple Icons, 24x24
 "Instagram": "M12 0C8.74 0 8.333.015 7.053.072 5.775.132 4.905.333 4.14.63c-.789.306-1.459.717-2.126 1.384S.935 3.35.63 4.14C.333 4.905.131 5.775.072 7.053.012 8.333 0 8.74 0 12s.015 3.667.072 4.947c.06 1.277.261 2.148.558 2.913.306.788.717 1.459 1.384 2.126.667.666 1.336 1.079 2.126 1.384.766.296 1.636.499 2.913.558C8.333 23.988 8.74 24 12 24s3.667-.015 4.947-.072c1.277-.06 2.148-.262 2.913-.558.788-.306 1.459-.718 2.126-1.384.666-.667 1.079-1.335 1.384-2.126.296-.765.499-1.636.558-2.913.06-1.28.072-1.687.072-4.947s-.015-3.667-.072-4.947c-.06-1.277-.262-2.149-.558-2.913-.306-.789-.718-1.459-1.384-2.126C21.319 1.347 20.651.935 19.86.63c-.765-.297-1.636-.499-2.913-.558C15.667.012 15.26 0 12 0zm0 2.16c3.203 0 3.585.016 4.85.071 1.17.055 1.805.249 2.227.415.562.217.96.477 1.382.896.419.42.679.819.896 1.381.164.422.36 1.057.413 2.227.057 1.266.07 1.646.07 4.85s-.015 3.585-.074 4.85c-.061 1.17-.256 1.805-.421 2.227-.224.562-.479.96-.899 1.382-.419.419-.824.679-1.38.896-.42.164-1.065.36-2.235.413-1.274.057-1.649.07-4.859.07-3.211 0-3.586-.015-4.859-.074-1.171-.061-1.816-.256-2.236-.421-.569-.224-.96-.479-1.379-.899-.421-.419-.69-.824-.9-1.38-.165-.42-.359-1.065-.42-2.235-.045-1.26-.061-1.649-.061-4.844 0-3.196.016-3.586.061-4.861.061-1.17.255-1.814.42-2.234.21-.57.479-.96.9-1.381.419-.419.81-.689 1.379-.898.42-.166 1.051-.361 2.221-.421 1.275-.045 1.65-.06 4.859-.06l.045.03zm0 3.678c-3.405 0-6.162 2.76-6.162 6.162 0 3.405 2.76 6.162 6.162 6.162 3.405 0 6.162-2.76 6.162-6.162 0-3.405-2.76-6.162-6.162-6.162zM12 16c-2.21 0-4-1.79-4-4s1.79-4 4-4 4 1.79 4 4-1.79 4-4 4zm7.846-10.405c0 .795-.646 1.44-1.44 1.44-.795 0-1.44-.646-1.44-1.44 0-.794.646-1.439 1.44-1.439.793-.001 1.44.645 1.44 1.439z",
 "Facebook": "M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z",
 "Telegram": "M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z",
 "LinkedIn": "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z",
 "YouTube": "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z",
}

def socials(key, n, card=False):
    items = list(PEOPLE[key]["socials"])
    if card and key in CARD_TELEGRAM:
        items.insert(1, ("Telegram", "https://t.me/" + PEOPLE[key]["telegram"]))
    a = "".join(f'<a href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{x}: {n}" title="{x}"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="{ICONS[x]}"/></svg></a>' for x, u in items)
    return f'<div class="soc">{a}</div>' if a else ""

# Reels chosen by the client; covers are frames of the videos: file, code
CLIENTS = ["client-tvoe.svg", "client-cian.svg", "client-tutu.svg", "client-hse.svg", "client-unisender.svg", "client-lakra.png", ""]
AWURL = ["https://ratingruneta.ru/target/2026/", "https://ratingruneta.ru/target/2026/commercial-educational-services/", "https://ratingruneta.ru/target/2026/education-training/"]
# Photo gallery: file, width, height. New photos go here, their descriptions go to "gallery" in every language.
GALLERY = [("photo-sunset.webp", 812, 1336), ("photo-beach.webp", 812, 1336), ("photo-evening-walk.webp", 812, 1224), ("photo-flowers.webp", 812, 1324), ("photo-concert.webp", 812, 1336), ("photo-seaside.webp", 484, 541), ("photo-cafe.webp", 900, 1208), ("photo-river.webp", 812, 1276), ("photo-forum-dress.webp", 812, 1238)]
# Card videos: preview picture, width, height, video
CARDPIC = {"alena": ("stage-stachka2.webp", 812, 609, "talk.mp4"), "kristina": ("dance.webp", 812, 740, "dance.mp4")}
STAGE = [("forum", 900, 1081), ("stachka", 1000, 667), ("hall", 1000, 667), ("efea", 1000, 667), ("team", 1000, 667)]

BTN = {"wa": "M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.200zm4.500-6.100c-.2-.1-1.500-.7-1.700-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.700 6.700 0 0 1-3.300-2.900c-.3-.4.200-.4.700-1.300.1-.2 0-.3 0-.4l-.8-1.800c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.300 3 3 0 0 0-.9 2.200 5.200 5.200 0 0 0 1.100 2.700 11.700 11.700 0 0 0 4.500 4c1.700.7 2.300.8 3.100.6.500-.1 1.500-.6 1.700-1.200.2-.6.2-1.100.2-1.200-.1-.1-.3-.2-.5-.3z",
 "sms": "M12 3C6.500 3 2 6.700 2 11.200c0 2.600 1.500 4.900 3.800 6.400L5 21.500l4.300-2.400c.9.200 1.800.300 2.700.300 5.500 0 10-3.700 10-8.200S17.500 3 12 3z"}
def ico(d):
    return f'<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="{d}"/></svg>'

def person(t, key):
    c, n = PEOPLE[key], t["a" if key == "alena" else "k"]["name"]
    tel = c["phone"].replace(" ", "")
    msg = quote(t["msg"].format(n=t["voc"][key]))
    b = []
    if c["whatsapp"]:
        b.append(f'<a class="btn wa" href="https://wa.me/{tel[1:]}?text={msg}" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp: {n}">{ico(BTN["wa"])}WhatsApp</a>')
    if c["telegram"]:
        b.append(f'<a class="btn tg" href="https://t.me/{c["telegram"]}?text={msg}" target="_blank" rel="noopener noreferrer" aria-label="Telegram: {n}">{ico(ICONS["Telegram"])}Telegram</a>')
    b.append(f'<a class="btn sms" href="sms:{tel}" aria-label="SMS: {n}">{ico(BTN["sms"])}{t["sms"]}</a>')
    soc = socials(key, n)
    call = escape(t["call"].format(n=n, p=c["phone"]))
    img = f'<span class="av {key}"><img loading="lazy" src="@assets/{AVATARS[key]}" width="320" height="320" alt=""></span>'
    return f'''<div class="person">{img}<div>
          <h3>{n}</h3><a class="phone" href="tel:{tel}" aria-label="{call}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.600 10.800a15.100 15.100 0 0 0 6.600 6.600l2.200-2.200c.3-.3.7-.4 1-.2 1.100.4 2.300.6 3.600.6.600 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.500c.6 0 1 .4 1 1 0 1.300.2 2.500.6 3.600.1.300 0 .7-.2 1z"/></svg>{c["phone"]}</a>
          <div class="btns">{"".join(b)}</div>{soc}</div></div>'''

# ---- page: laid out like a flat listing, only the tenants are the listing ----
SIZES = {
 "photo-evening-walk-520.webp": (520, 784), "photo-flowers-520.webp": (520, 848), "alena.webp": (670, 619), "app-pik-700.webp": (700, 368), "app-pik.webp": (900, 473), "app-wildfire-700.webp": (700, 368),
 "app-wildfire.webp": (900, 473), "award-2026-20-260.webp": (260, 368), "award-2026-20.webp": (420, 595), "award-2026-3-260.webp": (260, 368),
 "award-2026-3.webp": (420, 595), "award-2026-4-260.webp": (260, 368), "award-2026-4.webp": (420, 595), "comic.webp": (650, 974),
 "dance-700.webp": (700, 638), "dance.webp": (812, 740), "family.webp": (484, 545), "kristina.webp": (351, 324),
 "photo-beach.webp": (812, 1336), "photo-cafe.webp": (900, 1208), "photo-concert.webp": (812, 1336), "photo-evening-walk.webp": (812, 1224),
 "photo-flowers.webp": (812, 1324), "photo-forum-dress.webp": (812, 1238), "photo-freya-alone-2.webp": (975, 1300), "photo-freya-blue-520.webp": (520, 823),
 "photo-freya-blue.webp": (720, 1140), "photo-freya-portrait-520.webp": (520, 707), "photo-freya-portrait.webp": (531, 722), "photo-freya-smile-520.webp": (520, 614),
 "photo-freya-smile.webp": (776, 916), "photo-freya-steps-520.webp": (520, 681), "photo-freya-steps.webp": (900, 1179), "photo-freya-sup.webp": (900, 1133),
 "photo-freya-walk.webp": (528, 704), "photo-old-town.webp": (900, 1600), "photo-river.webp": (812, 1276), "photo-sea.webp": (720, 940),
 "photo-seaside.webp": (484, 541), "photo-sofa-520.webp": (520, 856), "photo-sofa.webp": (812, 1336), "photo-sunset-520.webp": (520, 856),
 "photo-sunset.webp": (812, 1336), "photo-together.jpg": (720, 1280), "photo-together.webp": (720, 1280), "stage-efea-700.webp": (700, 467),
 "stage-efea.webp": (1000, 667), "stage-forum-700.webp": (700, 841), "stage-forum.webp": (900, 1081), "stage-hall-700.webp": (700, 467),
 "stage-hall.webp": (1000, 667), "stage-stachka-700.webp": (700, 467), "stage-stachka.webp": (1000, 667), "stage-stachka2-700.webp": (700, 525),
 "stage-stachka2.webp": (812, 609), "stage-team-700.webp": (700, 467), "stage-team.webp": (1000, 667), "work-blog-700.webp": (700, 367),
 "work-blog.webp": (900, 472), "work-keisi-700.webp": (700, 367), "work-keisi.webp": (900, 472)}
MORE = {"ru": ("Показать", "Свернуть"), "es": ("Ver más", "Cerrar"), "en": ("Show", "Hide"), "ca": ("Mostra", "Tanca")}
FPICS = {"ru": "Открыть фото Фреи", "es": "Ver fotos de Freya", "en": "See Freya’s photos", "ca": "Mostra les fotos de la Freya"}
FREYA = {"ru": "Фрея", "es": "Freya", "en": "Freya", "ca": "Freya"}
FROM = {"ru": "Мы из Москвы и Санкт-Петербурга", "es": "Somos de Moscú y San Petersburgo", "en": "We’re from Moscow and Saint Petersburg", "ca": "Som de Moscou i Sant Petersburg"}
COMIC = {"ru": "Открыть комикс", "es": "Ver el cómic", "en": "Open the comic", "ca": "Obre el còmic"}
OPICS = {"ru": "Открыть наши фото", "es": "Ver nuestras fotos", "en": "See our photos", "ca": "Mostra les nostres fotos"}
PICK = {"ru": "Выберите язык", "es": "Elegid idioma", "en": "Choose language", "ca": "Trieu idioma"}
PRODUCTS = [("HotHeads Band", "https://hot-head.ru/"), ("US Wildfire Tracker", "https://wildfire-map.org/"), ("Pik", "https://chat-downloader.com/")]
STAGES = {"ru": "«Стачка», «Суровый Питерский Форум», EFEA"}
EXT = 'target="_blank" rel="noopener noreferrer"'

def img(f, alt="", pos="", first=False):
    w, h = SIZES[f]
    st = f' style="object-position:{pos}"' if pos else ""
    return f'<img {"fetchpriority=high" if first else "loading=lazy"} src="@assets/{f}" width="{w}" height="{h}" alt="{alt}"{st}>'

def page(code, path, ver):
    t = T[code]; up = "../" if path else ""; F = t["facts"]; fm = t["freyamore"]; ui = t["galleryui"]
    show, hide = MORE[code]
    # two galleries: the couple without the dog, and Freya's own
    al = [("photo-together.webp", t["famalt"])] + [(g[0], a) for g, a in zip(GALLERY, t["gallery"]) if g[0] != "photo-beach.webp"] + [("photo-sofa.webp", t["homealt"])]
    dogs = [("photo-freya-blue.webp", t["freyaalt"]), ("photo-freya-portrait.webp", fm[0]), ("photo-freya-steps.webp", t["steps"]),
        ("photo-freya-walk.webp", fm[1]), ("photo-sea.webp", t["together"]), ("photo-freya-sup.webp", t["sup"]), ("photo-freya-smile.webp", fm[2]),
        ("photo-old-town.webp", fm[3]), ("photo-freya-alone-2.webp", fm[4]), ("photo-beach.webp", t["gallery"][1])]
    def ph(f, pos="", small=True, first=False):
        box, ls = ("dogs", dogs) if f + ".webp" in dict(dogs) else ("gal", al)
        n = [x for x, _ in ls].index(f + ".webp"); a = ls[n][1]
        return f'<button type="button" class="ph" data-box="{box}" data-g="{n}" aria-label="{ui[0]}: {a}">{img(f + ("-520" if small else "") + ".webp", a, pos, first)}</button>'
    def more(h, s, body, key=""):
        av = f'<img class="face" src="@assets/{AVATARS[key]}" width="320" height="320" alt="">' if key else ""
        return f'<details{" class=who" if key else ""}><summary>{av}<b>{h}</b><span>{s}</span><i data-s="{show}" data-h="{hide}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8.500l8 8 8-8"/></svg></i></summary><div class="in">{body}</div></details>'
    def bio(key):
        d = t[key[0]]; f, _, _, v = CARDPIC[key]; a, l = t["cardpic"][key]
        note = t.get("cardnote", {}).get(key)
        return ('<div class="say">' + "".join(f"<p>{p}</p>" for p in d["ps"]) + "</div>"
            + f'<button type="button" class="play" data-v="@assets/{v}" aria-label="{l}">{img(f.replace(".webp", "-700.webp"), a)}<i></i></button>'
            + (f'<p class="note">{note}</p>' if note else "")
            + '<p class="ls">' + "".join(f'<a href="{u}" {EXT}>{x}</a>' for u, x in d["links"]) + "</p>")
    row = lambda ks: "".join(f"<div><dt>{F[k][0]}</dt><dd>{F[k][1]}</dd></div>" for k in ks)
    card = lambda c, cta="": f'<aside class="card {c}"><b>{F[4][1]}</b><dl>{row((3, 2, 1))}</dl>{cta}</aside>'
    ask = f'<button type="button" class="cta" data-ask>{t["cta"]}</button>'
    ok = "".join(f'<div><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12.500l5.500 5.500L20 6.500"/></svg><p><b>{F[k][0]}</b><span>{F[k][1]}</span></p></div>' for k in (0, 6, 7, 8))
    stats = "".join(f"<div><b>{a}</b>{b}</div>" for a, b in zip(("2019", "10", "50"), t["stats"]))
    ex = "".join(f'<a class="ex" href="{u}" {EXT}>{img(i + "-700.webp")}<b>{n}</b><span>{d}</span><u>{u.split("//")[1].strip("/")}</u></a>' for i, u, n, d in t["ex"])
    ex += "".join(f'<a class="ex" href="{u}" {EXT}>{img(i + "-700.webp")}<b>{a}</b><span>{b}</span></a>' for (a, b, u, l), i in zip(t["work2"], ("work-keisi", "work-blog")))
    biz = f'<p>{t["bizp"]}</p><div class="agency"><a href="https://hot-head.ru/" {EXT} class="lg"><img loading="lazy" src="@assets/hotheads.svg" width="215" height="37" alt="HotHeads Band"></a>{stats}</div><div class="two">{ex}</div>'
    # logos with Russian lettering: the other languages also spell the name
    cli = "".join(f'<div><span>{f"""<img loading="lazy" src="@assets/{f}" alt="{n}">""" if f else f"<b>{n}</b>"}</span><p>{f"<b>{n}.</b> " if f and code != "ru" else ""}{d}</p></div>' for f, (n, d) in zip(CLIENTS, t["clients"]))
    cli = f'<div class="cl">{cli}<div><span><b>{t["more50"][0]}</b></span><p>{t["more50"][1]}</p></div></div>'
    aw = "".join(f'<a href="{u}" {EXT}>{img(f"award-2026-{n}-260.webp", t["awalt"] + x)}<b>{x}</b></a>' for (n, x), u in zip(t["aw"], AWURL))
    st = "".join(f'<figure>{img(f"stage-{s[0]}-700.webp", a)}<figcaption>{c}</figcaption></figure>' for s, (a, c) in zip(STAGE, t["stage"]))
    work = (more(t["bizh"], ", ".join(f'<a href="{u}" {EXT}>{n}</a>' for n, u in PRODUCTS), biz) + more(t["clih"], ", ".join(n for n, _ in t["clients"][:5]), cli)
        + more(t["awh"], t["aw"][0][1], f'<p>{t["awp"]}</p><div class="aw">{aw}</div>')
        + more(t["stageh"], STAGES.get(code, "Stachka, Surovy Piter Forum, EFEA"), f'<div class="two">{st}</div>'))
    home = f'<p class="gap">{t["homep"]}</p>' + "".join(f'<p class="gap"><b>{a}.</b> {b}</p>' for a, b in t["home"])
    c = t["comic"]; cm = "comic-" + code
    says = escape(re.sub("<.*?>", " ", c.get("note", c["alt"])))
    comic = f'''<div class="co"><button type="button" class="com" data-v="@assets/{cm}.mp4" data-loop aria-label="{COMIC[code]}"><video src="@assets/{cm}.mp4" poster="@assets/{cm}.webp" width="650" height="974" autoplay muted loop playsinline preload="metadata" aria-label="{says}"></video></button><h3>{c["h"]}</h3><button type="button" class="pill" data-v="@assets/{cm}.mp4" data-loop>{COMIC[code]}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8.500l8 8 8-8"/></svg></button></div>'''
    f1, f2 = t["freyap"].split("</p><p>")
    ppl = '<div class="ppl">' + "".join(person(t, k) for k in ("kristina", "alena")) + "</div>"
    hint = re.sub(r"<span class='onwide'>.*?</span>", "", t["hint"])
    alts = "".join(f'<link rel="alternate" hreflang="{c}" href="{BASE}{p}">\n  ' for c, p, _ in LANGS)
    langs = "".join(f'<a href="{up}{p or "./"}" lang="{c}" hreflang="{c}"  aria-label="{n}"{" aria-current=page" if c == code else ""}><span class="long">{n}</span><span class="short">{c.upper()}</span></a>' for c, p, n in LANGS)
    dlg = lambda i, h, body: f'<dialog id="{i}" aria-label="{h}"><form method="dialog"><b>{h}</b><button>{ui[1]}</button></form>{body}</dialog>'
    every = lambda ls: '<div class="all">' + "".join(img(f, a) for f, a in ls) + "</div>"
    sub = "cyrillic" if code == "ru" else "latin"
    return f"""<!doctype html>
<html lang="{code}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#ffffff">
  <meta name="robots" content="noindex">
  <meta name="description" content="{escape(t["desc"])}">
  <meta property="og:title" content="{escape(t["title"])}">
  <meta property="og:description" content="{escape(t["ogdesc"])}">
  <meta property="og:image" content="{BASE}assets/photo-together.jpg">
  <title>{escape(t["title"])}</title>
  {alts}<link rel="icon" href="@assets/photo-theatre.webp">
  <link rel="preload" href="@assets/fonts/onest-{sub}.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="@site.css?v={ver}">
</head>
<body id="top">
<header class="w hd"><b>{t["names"]}</b><span class="pick">{PICK[code]}<svg viewBox="0 0 44 26" aria-hidden="true"><path d="M3 13H40M31 4L40 13L31 22"/></svg></span><nav class="langs" aria-label="{t["langlabel"]}">{langs}</nav></header>
<main>
<div class="w"><div class="dog us">{ph("photo-together", "50% 42%", False, True)}{ph("photo-seaside", "50% 30%", False, True)}{ph("photo-evening-walk", "50% 58%", True, True)}{ph("photo-sunset", "50% 55%", True, True)}</div><button type="button" class="pill" data-box="gal" data-g="0">{OPICS[code]}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8.500l8 8 8-8"/></svg></button></div>
<div class="w g"><div>
<h1>{t["h1"]}</h1><p class="sub">{t["sub"]}</p><p class="from">{FROM[code]}</p>{card("m")}
<div class="ok">{ok}</div>
<h2 id="about">{t["nav"][0]}</h2><p class="lead">{t["lead"]}</p>
{more(t["a"]["name"], t["a"]["role"], bio("alena"), "alena")}{more(t["k"]["name"], t["k"]["role"], bio("kristina"), "kristina")}
<section class="fr" id="freya"><h2>{t["freyah"]}</h2><div class="dog">{ph("photo-freya-smile", "70% 60%")}{ph("photo-freya-blue", "50% 60%")}{ph("photo-freya-portrait", "50% 30%")}</div><button type="button" class="pill" data-box="dogs" data-g="0">{FPICS[code]}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8.500l8 8 8-8"/></svg></button><p><b>{t["freyalead"]}</b> {f1}</p><p>{f2}</p>{comic}</section>
<h2>{t["homeh"]}</h2>{home}
<h2>{t["workh"]}</h2><p class="lead">{t["workp"]}</p>{work}
</div>{card("d", ask)}</div>
<section class="end" id="contact"><div class="w"><h2>{t["conth"]}</h2><p>{t["contp"]}</p>{ppl}<p class="note">{hint}</p></div></section>
</main>
<div class="bar">{ask}</div>
{dlg("ask", t["cta"], ppl)}
{dlg("gal", t["galleryh"], every(al))}
{dlg("dogs", FREYA[code], every(dogs))}
{dlg("vid", t["videoui"], '<video controls playsinline preload="none"></video>')}
{JS}
</body>
</html>
""".replace("@assets/", up + "assets/").replace("@site.css", up + "site.css")

JS = """<script>{const q=(s,f)=>document.querySelectorAll(s).forEach(f),D=i=>document.getElementById(i),v=document.querySelector('#vid video');
q('[data-ask]',b=>b.onclick=()=>D('ask').showModal());
q('[data-g]',b=>b.onclick=()=>{const d=D(b.dataset.box);d.showModal();const i=d.querySelectorAll('.all img')[b.dataset.g];i.loading='eager';i.scrollIntoView({block:'center'})});
q('[data-v]',b=>b.onclick=()=>{v.src=b.dataset.v;v.loop=v.muted='loop'in b.dataset;v.controls=!v.loop;D('vid').showModal();v.play()});
D('vid').addEventListener('close',()=>{v.pause();v.removeAttribute('src');v.load()});
q('dialog',d=>d.addEventListener('click',e=>{if(e.target===d)d.close()}))}</script>"""

if __name__ == "__main__":
    ver = hashlib.sha1((ROOT / "site.css").read_bytes()).hexdigest()[:7]
    for code, path, _ in LANGS + [("es", "es/", "")]:
        out = ROOT / path / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(code, path, ver), encoding="utf-8")
        print(out.relative_to(ROOT))
