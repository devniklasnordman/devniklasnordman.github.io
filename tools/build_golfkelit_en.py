"""Builds golfkelit/en/index.html from the Finnish page golfkelit/index.html.

    python -I tools/build_golfkelit_en.py

The Finnish page is the only source: the course data, map and code live there once. This script swaps
the visible Finnish texts for English ones. Every Finnish text must occur exactly once, so a changed
source text stops the build instead of leaving Finnish on the English page.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "golfkelit" / "index.html", ROOT / "golfkelit" / "en" / "index.html"

SWAPS = [
    ('<html lang="fi">', '<html lang="en">'),
    ('<meta name="description" content="Onko Suomen frisbeegolfradoilla ja golfkentillä sadetta, tuulta vai hyvä keli? Kartta Ilmatieteen laitoksen ennusteesta, joka päivittyy itsestään.">',
     '<meta name="description" content="Rain, wind or good weather at Finland’s disc golf and golf courses? A self-updating map of the Finnish Meteorological Institute’s forecast.">'),
    ('<link rel="canonical" href="https://niklasnordman.com/golfkelit/">', '<link rel="canonical" href="https://niklasnordman.com/golfkelit/en/">'),
    ('<meta property="og:description" content="Onko radalla sadetta, tuulta vai hyvä keli? Kartta Suomen frisbeegolfradoista ja golfkentistä.">',
     '<meta property="og:description" content="Rain, wind or good weather at the course? A map of Finland’s disc golf and golf courses.">'),
    ('<meta property="og:url" content="https://niklasnordman.com/golfkelit/">', '<meta property="og:url" content="https://niklasnordman.com/golfkelit/en/">'),
    ('<a href="/golfkelit/" aria-current="page">Golfkelit</a>', '<a href="/golfkelit/en/" aria-current="page">Golfkelit</a>'),
    ('<p class="kicker"><span>Projekti</span><span>joulukuu 2026</span><a href="/golfkelit/en/" hreflang="en" lang="en">In English</a></p>',
     '<p class="kicker"><span>Project</span><span>December 2026</span><a href="/golfkelit/" hreflang="fi" lang="fi">Suomeksi</a></p>'),
    ('<p class="lede">Onko radalla sadetta, tuulta vai hyvä keli? Kartta näyttää sen jokaiselle Suomen frisbeegolfradalle ja golfkentälle kahden vuorokauden ajalta.</p>',
     '<p class="lede">Is it raining, windy or good weather at the course? The map shows it for every disc golf course and golf course in Finland, two days ahead.</p>'),
    ('<p>Noin viisi vuotta sitten halusimme tehdä React-sovelluksen, joka näyttäisi frisbeegolfratojen peliolosuhteet näppärästi kartalta. Lähteinä olivat Ilmatieteen laitos ja frisbeegolfradat.fi. Teimme sitä puoli vuotta, ja vähän kesken se jäi. Nyt sain valmiin, itsestään päivittyvän version leivottua 15 minuutissa melko alkeellisella panoksella. On se softan tekeminen muuttunut..</p>',
     '<p>About five years ago, a group of us set out to build a React app that would show the playing conditions at disc golf courses on a handy map. Our sources were the Finnish Meteorological Institute and frisbeegolfradat.fi. We worked on it for six months, and it stayed a bit unfinished. Now I put together a finished version that updates itself, in 15 minutes and with fairly little effort. Building software has changed..</p>'),
    ('aria-label="Valitse laji"', 'aria-label="Choose sport"'),
    ('<span class="lab" id="lab">Frisbeegolf</span>', '<span class="lab" id="lab">Disc golf</span>'),
    ('aria-pressed="true">Frisbeegolf</button>', 'aria-pressed="true">Disc golf</button>'),
    ('aria-label="Kartta radoista"', 'aria-label="Map of the courses"'),
    ('placeholder="Etsi nimellä tai paikkakunnalla…" autocomplete="off" aria-label="Etsi rataa nimellä tai paikkakunnalla"',
     'placeholder="Search by name or town…" autocomplete="off" aria-label="Search courses by name or town"'),
    ('<b id="nG">0</b> hyvä</span>', '<b id="nG">0</b> good</span>'),
    ('<b id="nW">0</b> tuulista</span>', '<b id="nW">0</b> windy</span>'),
    ('<b id="nR">0</b> sadetta</span>', '<b id="nR">0</b> rain</span>'),
    ("const TXT={g:'Hyvä keli',w:'Tuulista',r:'Sadetta'};", "const TXT={g:'Good weather',w:'Windy',r:'Rain'};"),
    ("throw new Error('tyhjä vastaus')", "throw new Error('empty response')"),
    ("FETCHED=new Intl.DateTimeFormat('fi-FI',{day:'numeric',month:'numeric',",
     "FETCHED=new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'short',"),
    ("const fmt=new Intl.DateTimeFormat('fi-FI',{weekday:'long',day:'numeric',month:'numeric',",
     "const fmt=new Intl.DateTimeFormat('en-GB',{weekday:'long',day:'numeric',month:'short',"),
    ("const fmtH=new Intl.DateTimeFormat('fi-FI',", "const fmtH=new Intl.DateTimeFormat('en-GB',"),
    ("'Sää: Ilmatieteen laitos · Radat: frisbeegolfradat.fi, golf.fi · Rajat: Natural Earth · Kunnat: Tilastokeskus (CC BY 4.0)'",
     "'Weather: Finnish Meteorological Institute · Courses: frisbeegolfradat.fi, golf.fi · Borders: Natural Earth · Municipalities: Statistics Finland (CC BY 4.0)'"),
    ("[['Lämpötila',s[0]+' °C'],['Tuuli (max)',s[1]+' m/s'],['Sade 3 h',(s[2]/10).toFixed(1).replace('.',',')+' mm']]",
     "[['Temperature',s[0]+' °C'],['Wind (max)',s[1]+' m/s'],['Rain 3 h',(s[2]/10).toFixed(1)+' mm']]"),
    ("(/rataa/.test(c.h)?c.h:c.h+' väylää')", "(/rataa/.test(c.h)?c.h.replace('rataa','layouts'):c.h+' holes')"),
    ("view==='disc'?'Radan tiedot':'Kentän sivut'", "view==='disc'?'Course details':'Course website'"),
    ("document.getElementById('lab').textContent=v==='disc'?'Frisbeegolf':'Golf';",
     "document.getElementById('lab').textContent=v==='disc'?'Disc golf':'Golf';"),
    ("v==='disc'?`${disc.length} frisbeegolfrataa kartalla`:`${golf.length} golfkenttää kartalla`",
     "v==='disc'?`${disc.length} disc golf courses on the map`:`${golf.length} golf courses on the map`"),
    (">Ei osumia</li>", ">No matches</li>"),
    ("note.textContent='Haetaan ennustetta Ilmatieteen laitokselta…';document.getElementById('tlab').textContent='Haetaan ennustetta…';",
     "note.textContent='Fetching the forecast from the Finnish Meteorological Institute…';document.getElementById('tlab').textContent='Fetching the forecast…';"),
    ("`Ennuste: Ilmatieteen laitoksen avoin data, haettu ${esc(FETCHED)} (päivittyy itsestään), 3 tunnin jaksoina noin 50 km ruuduissa, 48 tuntia eteenpäin. Värit ovat karkea arvaus: sade ≥ 0,3 mm / 3 h, tuuli ≥ 7 m/s, muuten hyvä. Talvella golfkentät ovat yleensä kiinni.`",
     "`Forecast: Finnish Meteorological Institute open data, fetched ${esc(FETCHED)} (updates itself), in 3-hour periods on a grid of about 50 km, 48 hours ahead. The colours are a rough guess: rain ≥ 0.3 mm / 3 h, wind ≥ 7 m/s, otherwise good. Golf courses are usually closed in winter.`"),
    ("note.textContent='Ennusteen haku epäonnistui ('+e.message+'). Yritetään uudelleen minuutin päästä.'",
     "note.textContent='Fetching the forecast failed ('+e.message+'). Trying again in a minute.'"),
    ('aria-label="Toista ennuste"', 'aria-label="Play the forecast"'),
    ("const BANNER={disc:'Friibakelit',golf:'Golfkelit'};", "const BANNER={disc:'Disc golf weather',golf:'Golf weather'};"),
    ("const PLAY=['Toista ennuste','Pysäytä toisto'];", "const PLAY=['Play the forecast','Stop playing'];"),
]


def main():
    s = SRC.read_text(encoding="utf-8")
    for fi, en in SWAPS:
        n = s.count(fi)
        if n != 1:
            raise SystemExit(f"Expected one match, found {n}: {fi[:70]}")
        s = s.replace(fi, en)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(s, encoding="utf-8", newline="")
    print(f"Wrote {OUT} ({len(SWAPS)} texts swapped)")


if __name__ == "__main__":
    main()
