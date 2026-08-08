# -*- coding: utf-8 -*-
"""
Книга-конструктор "[Имя] и тайна Казахского ханства"

Как работает персонализация: под каждый заказ меняется словарь CONFIG
(имя, возраст, пол, цвет кожи/волос, причёска, очки, любимый цвет) —
и на выходе получается готовый персональный PDF. Никакие фото не используются,
только именительный падеж имени (чтобы работало с любым именем без ошибок склонения)
и набор заранее нарисованных вариантов внешности.
"""
import weasyprint

# ---------- ЦВЕТОВАЯ ПАЛИТРА ----------
SKY_DAY = ("#8fd3e8", "#f7e7b6")
SKY_EVE = ("#3a4a7a", "#e8996b")
SKY_NIGHT = ("#1b2245", "#4a3b73")
GROUND = "#d9a441"
GROUND_DARK = "#b9822c"
GOLD = "#d4a017"
TERRACOTTA = "#c1440e"
DEEPBLUE = "#1b4965"
CREAM = "#fbf3e1"
INK = "#3b2c1a"

VBW, VBH = 800, 520
GY = 400  # линия земли (контакт ног/оснований)

# Наборы опций конструктора (то, из чего родитель выбирает на сайте/в директе)
SKIN_TONES = {"light": "#f3cfa3", "medium": "#e7b98c", "tan": "#c99a66", "deep": "#9c6b41"}
HAIR_COLORS = {"black": "#2b1e14", "brown": "#4a2f1c", "dark_blonde": "#7a5a35", "red": "#8a3b22"}
OUTFIT_COLORS = {"red": "#e05d44", "blue": "#3468a6", "green": "#3c8a5b", "purple": "#7a4fa0", "yellow": "#d9a441"}

def ornament_border():
    dots = "".join(f'<circle cx="{20+i*24}" cy="10" r="4" fill="{GOLD}"/>' for i in range(30))
    return f'<svg class="ornament" viewBox="0 0 720 20" preserveAspectRatio="none">{dots}</svg>'

def sky_bg(top, bottom):
    return f"linear-gradient(180deg, {top} 0%, {bottom} 100%)"

def mountains(c1="#7a6a9e", c2="#9b8bc4"):
    return f'''
    <path d="M0,330 L120,210 L200,290 L300,170 L420,310 L520,220 L620,300 L800,250 L800,520 L0,520 Z" fill="{c1}" opacity="0.55"/>
    <path d="M0,370 L150,270 L260,350 L380,250 L500,360 L650,280 L800,350 L800,520 L0,520 Z" fill="{c2}" opacity="0.75"/>
    '''

def sun():
    return f'<circle cx="670" cy="100" r="46" fill="{GOLD}" opacity="0.9"/>'

def moon():
    return f'<circle cx="670" cy="100" r="36" fill="#f4ecd8" opacity="0.85"/>'

def ground(color=GROUND):
    return f'<path d="M0,410 Q400,370 800,410 L800,520 L0,520 Z" fill="{color}"/>'

def yurt(x, gy=GY, scale=1.0):
    return f'''
    <g transform="translate({x},{gy}) scale({scale})">
      <path d="M-70,0 L-55,-70 Q0,-115 55,-70 L70,0 Z" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
      <path d="M-55,-70 Q0,-115 55,-70" fill="none" stroke="{TERRACOTTA}" stroke-width="5"/>
      <circle cx="0" cy="-100" r="8" fill="{TERRACOTTA}"/>
      <line x1="-70" y1="0" x2="70" y2="0" stroke="{INK}" stroke-width="3"/>
      <path d="M-15,0 L-15,-35 L15,-35 L15,0" fill="{TERRACOTTA}" opacity="0.85"/>
    </g>'''

def horse_rider(x, gy=GY, scale=1.0, flip=False, body_color=DEEPBLUE, shirt=TERRACOTTA, rider_skin="#e7b98c"):
    fl = -1 if flip else 1
    return f'''
    <g transform="translate({x},{gy}) scale({scale*fl},{scale})">
      <line x1="-28" y1="-18" x2="-30" y2="4" stroke="{body_color}" stroke-width="11" stroke-linecap="round"/>
      <line x1="-10" y1="-20" x2="-11" y2="4" stroke="{body_color}" stroke-width="11" stroke-linecap="round"/>
      <line x1="12" y1="-20" x2="13" y2="4" stroke="{body_color}" stroke-width="11" stroke-linecap="round"/>
      <line x1="32" y1="-18" x2="34" y2="4" stroke="{body_color}" stroke-width="11" stroke-linecap="round"/>
      <path d="M-42,-42 Q-58,-38 -56,-20" fill="none" stroke="{body_color}" stroke-width="9" stroke-linecap="round"/>
      <ellipse cx="0" cy="-40" rx="48" ry="22" fill="{body_color}"/>
      <circle cx="55" cy="-58" r="18" fill="{body_color}"/>
      <ellipse cx="72" cy="-54" rx="10" ry="7" fill="{body_color}"/>
      <path d="M46,-72 L40,-88 L52,-74 Z" fill="{body_color}"/>
      <path d="M60,-73 L62,-90 L70,-76 Z" fill="{body_color}"/>
      <rect x="-8" y="-90" width="24" height="34" rx="8" fill="{shirt}"/>
      <path d="M-6,-84 Q14,-70 30,-58" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
      <circle cx="4" cy="-101" r="11" fill="{rider_skin}"/>
      <path d="M-8,-105 L4,-121 L16,-105 Z" fill="{shirt}"/>
    </g>'''

def two_riders(gy=GY):
    return horse_rider(300, gy, 0.95, False, TERRACOTTA, DEEPBLUE) + horse_rider(520, gy, 0.95, True, DEEPBLUE, TERRACOTTA)

def three_riders(gy=GY):
    return (horse_rider(210, gy, 0.8, False, TERRACOTTA, GOLD)
            + horse_rider(400, gy, 0.92, False, DEEPBLUE, TERRACOTTA)
            + horse_rider(590, gy, 0.8, True, GOLD, DEEPBLUE))

def child_figure(x, gy=GY, scale=1.0, skin="#e7b98c", hair="#4a2f1c", hair_style="short",
                  gender="boy", outfit="#e05d44", glasses=False):
    """Персонаж-ребёнок. Все параметры внешности — из конструктора заказа."""
    parts = []
    if gender == "girl":
        # платье-трапеция вместо брюк
        parts.append(f'<path d="M-16,-22 Q0,-30 16,-22 L26,4 Q0,10 -26,4 Z" fill="{outfit}"/>')
    else:
        parts.append(f'<line x1="-8" y1="-20" x2="-10" y2="2" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<line x1="8" y1="-20" x2="10" y2="2" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(f'<path d="M-14,-22 Q0,-30 14,-22 L16,-58 Q0,-66 -16,-58 Z" fill="{outfit}"/>')

    parts.append(f'<path d="M-16,-56 L-26,-38" stroke="{skin}" stroke-width="6" stroke-linecap="round"/>')
    parts.append(f'<path d="M16,-56 L26,-38" stroke="{skin}" stroke-width="6" stroke-linecap="round"/>')
    if gender == "girl":
        parts.append(f'<path d="M-14,-22 Q0,-28 14,-22 L15,-56 Q0,-64 -15,-56 Z" fill="{outfit}"/>')

    parts.append(f'<circle cx="0" cy="-72" r="14" fill="{skin}"/>')

    if hair_style == "long":
        parts.append(f'<path d="M-14,-76 Q0,-92 14,-76 Q13,-84 0,-86 Q-13,-84 -14,-76Z" fill="{hair}"/>')
        parts.append(f'<path d="M-15,-74 Q-21,-52 -13,-34 L-8,-37 Q-13,-56 -12,-72Z" fill="{hair}"/>')
        parts.append(f'<path d="M15,-74 Q21,-52 13,-34 L8,-37 Q13,-56 12,-72Z" fill="{hair}"/>')
    elif hair_style == "braids":
        parts.append(f'<path d="M-14,-76 Q0,-90 14,-76 Q12,-82 0,-84 Q-12,-82 -14,-76Z" fill="{hair}"/>')
        parts.append(f'<path d="M-13,-70 Q-20,-54 -13,-36 Q-9,-38 -8,-44 Q-15,-57 -9,-68Z" fill="{hair}"/>')
        parts.append(f'<path d="M13,-70 Q20,-54 13,-36 Q9,-38 8,-44 Q15,-57 9,-68Z" fill="{hair}"/>')
    else:  # short
        parts.append(f'<path d="M-14,-76 Q0,-90 14,-76 Q12,-82 0,-84 Q-12,-82 -14,-76Z" fill="{hair}"/>')

    if glasses:
        parts.append(f'<g stroke="{INK}" stroke-width="2" fill="none" opacity="0.85">'
                      f'<circle cx="-6" cy="-72" r="6"/><circle cx="6" cy="-72" r="6"/>'
                      f'<line x1="0" y1="-72" x2="0" y2="-72"/>'
                      f'<line x1="-12" y1="-71" x2="-17" y2="-69"/><line x1="12" y1="-71" x2="17" y2="-69"/></g>')

    return f'<g transform="translate({x},{gy}) scale({scale})">' + "".join(parts) + '</g>'

def camel(x, gy=GY, scale=1.0):
    return f'''
    <g transform="translate({x},{gy}) scale({scale})">
      <line x1="-38" y1="-20" x2="-40" y2="4" stroke="#c99a5b" stroke-width="8" stroke-linecap="round"/>
      <line x1="-14" y1="-22" x2="-16" y2="4" stroke="#c99a5b" stroke-width="8" stroke-linecap="round"/>
      <line x1="14" y1="-22" x2="16" y2="4" stroke="#c99a5b" stroke-width="8" stroke-linecap="round"/>
      <line x1="38" y1="-20" x2="40" y2="4" stroke="#c99a5b" stroke-width="8" stroke-linecap="round"/>
      <path d="M-45,-22 Q-50,-45 -30,-52 Q-22,-70 -8,-55 Q2,-72 12,-56 Q28,-62 32,-40 Q46,-38 45,-20 Q45,-14 35,-14 L-40,-14 Q-46,-16 -45,-22Z" fill="#c99a5b"/>
      <path d="M-40,-52 Q-46,-72 -34,-80 Q-28,-70 -32,-50Z" fill="#c99a5b"/>
      <rect x="-6" y="-66" width="24" height="14" rx="4" fill="{TERRACOTTA}"/>
    </g>'''

def chest():
    return f'''
    <g transform="translate(400,{GY-10})">
      <rect x="-90" y="-70" width="180" height="70" rx="8" fill="#8a5a34" stroke="{INK}" stroke-width="4"/>
      <rect x="-90" y="-95" width="180" height="35" rx="10" fill="#a3703f" stroke="{INK}" stroke-width="4"/>
      <rect x="-14" y="-60" width="28" height="20" rx="4" fill="{GOLD}"/>
      <ellipse cx="0" cy="-95" rx="120" ry="26" fill="#f4e9c1" opacity="0.18"/>
    </g>'''

def dombra_swirl():
    return f'''
    <g transform="translate(400,290)">
      <path d="M-6,-90 Q30,-60 20,0 Q40,30 15,70 Q0,95 -15,70 Q-40,30 -20,0 Q-30,-60 -6,-90Z" fill="#8a5a34" stroke="{INK}" stroke-width="3"/>
      <line x1="-6" y1="-90" x2="-6" y2="70" stroke="{INK}" stroke-width="2"/>
      <circle cx="-6" cy="10" r="6" fill="{INK}"/>
      <path d="M-150,-30 Q0,-170 150,-30" fill="none" stroke="{GOLD}" stroke-width="4" stroke-dasharray="2 10" opacity="0.8"/>
      <path d="M-170,40 Q0,-110 170,40" fill="none" stroke="{TERRACOTTA}" stroke-width="4" stroke-dasharray="2 10" opacity="0.6"/>
    </g>'''

def campfire(x, gy=GY):
    return f'''
    <g transform="translate({x},{gy})">
      <ellipse cx="0" cy="-5" rx="30" ry="8" fill="#5a4632"/>
      <path d="M-15,-10 L15,-10 L5,-25 L-5,-25Z" fill="#5a4632"/>
      <path d="M0,-10 Q-10,-30 0,-45 Q10,-30 0,-10Z" fill="{TERRACOTTA}"/>
      <path d="M0,-15 Q-5,-28 0,-36 Q5,-28 0,-15Z" fill="{GOLD}"/>
    </g>'''


def generate_book(config, out_prefix):
    """
    config: {
      "name": str (именительный падеж!),
      "age": int,
      "gender": "boy" | "girl",
      "skin": ключ из SKIN_TONES,
      "hair_color": ключ из HAIR_COLORS,
      "hair_style": "short" | "long" | "braids",
      "glasses": bool,
      "outfit": ключ из OUTFIT_COLORS,
    }
    """
    name = config["name"]
    age = config["age"]
    skin = SKIN_TONES[config["skin"]]
    hair = HAIR_COLORS[config["hair_color"]]
    hair_style = config["hair_style"]
    gender = config["gender"]
    outfit = OUTFIT_COLORS[config["outfit"]]
    glasses = config.get("glasses", False)

    def kid(x, gy=GY, scale=1.0):
        return child_figure(x, gy, scale, skin=skin, hair=hair, hair_style=hair_style,
                             gender=gender, outfit=outfit, glasses=glasses)

    pages = []

    def add_page(bg, illustration, text, extra_class=""):
        pages.append(f'''
        <section class="page {extra_class}">
          <div class="scene-wrap" style="background:{bg}">
            <svg class="scene" viewBox="0 0 {VBW} {VBH}" preserveAspectRatio="xMidYMax slice">{illustration}</svg>
          </div>
          <div class="textwrap">
            <div class="textcard">
              {ornament_border()}
              <div class="text">{text}</div>
            </div>
          </div>
        </section>''')

    def add_cover(bg, illustration, text, extra_class="cover"):
        pages.append(f'''
        <section class="page {extra_class}">
          <div class="scene-wrap full" style="background:{bg}">
            <svg class="scene" viewBox="0 0 {VBW} {VBH}" preserveAspectRatio="xMidYMax slice">{illustration}</svg>
            <div class="overlay-card">
              {ornament_border()}
              <div class="text">{text}</div>
            </div>
          </div>
        </section>''')

    # 1. Обложка
    add_cover(
        sky_bg(*SKY_DAY),
        sun() + mountains() + ground() + yurt(190, scale=1.05) + horse_rider(590, scale=1.0, flip=True) + kid(400, scale=1.1),
        f'<h1>{name}<br>и тайна<br>Казахского ханства</h1>',
    )

    # 2. Завязка
    add_page(
        sky_bg(*SKY_NIGHT),
        chest(),
        f'В старом бабушкином сундуке {name} нашёл потёртую домбру. Как только он коснулся струн, комната закружилась — и мальчик оказался посреди бескрайней степи.',
    )

    # 3. Встреча с ханами
    add_page(
        sky_bg(*SKY_DAY),
        sun() + mountains() + ground() + two_riders() + kid(400, scale=1.0),
        f'— Кто ты, путник? — спросил всадник на коне. Это был хан Керей. Рядом стоял его друг, хан Жанибек.<br>— Меня зовут {name}. Куда вы едете?<br>— Мы ищем новую землю для своего народа, — ответил Жанибек.',
    )

    # 4. Откочёвка
    add_page(
        sky_bg(*SKY_EVE),
        mountains("#5a4a7e", "#7a6aa4") + ground(GROUND_DARK) + camel(190, scale=0.95) + camel(340, scale=1.05)
        + camel(500, scale=0.9) + horse_rider(660, scale=0.85, flip=True),
        f'{name} узнал: ханам Керею и Жанибеку было тесно под властью хана Абулхаира, и в 1465 году они увели свой народ в Жетысу — землю у подножия гор.<br>— Иногда, чтобы построить своё, нужно сделать первый шаг, — сказал Керей.',
    )

    # 5. Степная жизнь / юрта
    add_page(
        sky_bg(*SKY_DAY),
        sun() + mountains() + ground() + yurt(230, scale=1.35) + yurt(520, scale=0.95) + kid(400, scale=1.0),
        f'{name} помогал ставить юрту: сначала кереге — решётку стен, потом шанырак — купол-солнце наверху. Вечером все собрались у очага, пили кумыс и ели баурсаки.',
    )

    # 6. Рождение ханства
    add_page(
        sky_bg(*SKY_DAY),
        sun() + mountains() + ground() + three_riders(),
        'Так на новой земле появилось Казахское ханство. Три жуза — Старший, Средний и Младший — как три брата, объединились в один народ.<br>— Мы разные роды, но одна степь и одна дорога, — сказал Жанибек.',
    )

    # 7. Шёлковый путь
    add_page(
        sky_bg(*SKY_EVE),
        mountains("#5a4a7e", "#7a6aa4") + ground(GROUND_DARK) + camel(170, scale=1.0) + camel(330, scale=0.9)
        + camel(490, scale=1.05) + camel(650, scale=0.85),
        f'Мимо стоянки шли караваны верблюдов с шёлком и специями. {name} узнал, что через казахскую степь проходил Великий шёлковый путь — путь из Китая в Европу.',
    )

    # 8. Уроки степи
    add_page(
        sky_bg(*SKY_NIGHT),
        moon() + campfire(400) + kid(300, scale=0.95) + horse_rider(580, scale=0.7, flip=True, body_color=GOLD, shirt=DEEPBLUE),
        f'Хан Керей научил {name} трём вещам: уважать старших, быть гостеприимным к любому путнику и не бояться быть первым, если веришь в своё дело.<br>— Запомни это, и степь всегда будет тебе домом, — сказал он.',
    )

    # 9. Возвращение
    add_page(
        sky_bg(*SKY_NIGHT),
        dombra_swirl(),
        f'Домбра снова зазвучала, и степь закружилась. {name} открыл глаза — он снова был дома. Но теперь он точно знал: домбра хранит память целого народа.',
    )

    # 10. Факты для родителей
    add_page(
        sky_bg(*SKY_DAY),
        sun() + mountains() + ground(),
        '<div class="factstitle">Немного истории</div>Казахское ханство было основано ханами Кереем и Жанибеком в 1465–1466 годах в Жетысу и просуществовало почти четыре века. Это событие считается началом казахской государственности.',
    )

    # 11. Задняя обложка
    add_cover(
        sky_bg(*SKY_EVE),
        mountains("#5a4a7e", "#7a6aa4") + ground(GROUND_DARK) + yurt(400, scale=1.25),
        f'<div class="dedication">Эта книга принадлежит:<br><b>{name}</b>, {age} лет<br><span class="small">Создано с любовью к истории казахской степи</span></div>',
        extra_class="cover backcover"
    )

    HTML = f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<style>
@page {{ size: 200mm 200mm; margin: 0; }}
* {{ box-sizing: border-box; margin:0; padding:0; }}
body {{ font-family: "DejaVu Sans", "Noto Sans", sans-serif; }}
.page {{
  position: relative;
  width: 200mm; height: 200mm;
  overflow: hidden;
  page-break-after: always;
  display: flex; flex-direction: column;
}}
.page:last-child {{ page-break-after: auto; }}
.scene-wrap {{ flex: 0 0 128mm; position: relative; }}
.scene {{ position:absolute; inset:0; width:100%; height:100%; }}
.textwrap {{ flex: 1; display:flex; align-items:center; justify-content:center; padding: 6mm 10mm; }}
.textcard {{
  width:100%; background: {CREAM}; border-radius: 6mm;
  padding: 4mm 8mm 5mm 8mm;
  box-shadow: 0 1.5mm 3mm rgba(0,0,0,0.2);
  color: {INK};
}}
.ornament {{ width:100%; height:4mm; display:block; margin-bottom:1.5mm; }}
.text {{ font-size: 12.5pt; line-height:1.5; text-align:center; }}
.factstitle {{ font-size:15pt; color:{TERRACOTTA}; font-weight:bold; margin-bottom:2mm; }}

.cover .scene-wrap.full {{ flex: 1 1 auto; height:200mm; position:relative; }}
.cover .scene {{ position:absolute; inset:0; }}
.overlay-card {{
  position:absolute; left:14mm; right:14mm; top:50%; transform:translateY(-50%);
  background: rgba(251,243,225,0.94); border-radius: 6mm;
  padding: 8mm 8mm 6mm 8mm;
  box-shadow: 0 2mm 5mm rgba(0,0,0,0.3);
}}
h1 {{ font-size: 24pt; text-align:center; color:{TERRACOTTA}; line-height:1.3; }}
.dedication {{ text-align:center; font-size:14pt; color:{INK}; line-height:1.7; }}
.small {{ font-size:10pt; opacity:0.75; }}
</style>
</head>
<body>
{''.join(pages)}
</body>
</html>'''

    html_path = f"{out_prefix}.html"
    pdf_path = f"{out_prefix}.pdf"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML)
    weasyprint.HTML(html_path).write_pdf(pdf_path)
    return pdf_path


if __name__ == "__main__":
    # Демо 1: мальчик
    generate_book({
        "name": "Алдияр", "age": 7, "gender": "boy",
        "skin": "medium", "hair_color": "brown", "hair_style": "short",
        "glasses": False, "outfit": "red",
    }, "book_boy")

    # Демо 2: девочка
    generate_book({
        "name": "Айым", "age": 6, "gender": "girl",
        "skin": "tan", "hair_color": "black", "hair_style": "braids",
        "glasses": True, "outfit": "purple",
    }, "book_girl")

    print("Готово: book_boy.pdf, book_girl.pdf")
