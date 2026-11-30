"""A felső sáv „Súgó” panelének tartalma (műveleti leírás). Megjelenítés: bsp_guard.help_html."""

CIM = "Jutalékelszámolás"

BEVEZETO = (
    "Az app a fuvarlista-exportból kiszámolja az **alvállalkozói saját kapcsolattartók (fuvarszervezők) havi "
    "jutalékát**: a pozitív árrés **10%-át** forintban, az elszámolási hónap MNB havi átlagárfolyamával. "
    "Hónapot és kapcsolattartót választasz, és letöltöd a kész kimutatást Excelben vagy PDF-ben. "
    "Nincs havi lezárás: mindig a teljes számított jutalék látszik."
)

FEJEZETEK = [
    {
        "cim": "Tipikus menet",
        "szamozott": True,
        "pontok": [
            "A **Kimutatás készítése** fülön töltsd fel a teljes, több hónapot és minden fuvarszervezőt tartalmazó "
            "fuvarlistát (xlsx, Fuvarlista munkalappal).",
            "Az app visszatölti a mentett hónapdöntéseket, és ellenőrzi az előző három naptári hónapot.",
            "Válassz **elszámolási hónapot** és **kapcsolattartót**, és rendezd a még eldöntetlen, több hónapos "
            "fuvarokat.",
            "Töltsd le az **Excelt vagy a PDF-et**. Letöltéskor a kész állapot automatikusan a Drive-ra mentődik.",
        ],
    },
    {
        "cim": "Számítás",
        "pontok": [
            "Jutalék = a **pozitív árrés 10%-a**, tételenként egész forintra kerekítve.",
            "**Negatív árrés**: piros sor, a jutaléka 0 Ft.",
            "Azonos pénznemnél az exportált extra árrés, vegyes HUF/EUR pénznemnél a forintosított díjak különbsége "
            "az alap.",
            "Árfolyam: az elszámolási hónap pontos **MNB havi EUR/HUF átlaga** (kijelzés két tizedessel). A "
            "folyamatban lévő hónap árfolyama még nem ismert, ezért az nem tölthető le kész állapotként.",
        ],
    },
    {
        "cim": "Kimutatás készítése",
        "tipus": "fül",
        "pontok": [
            "**Forrásfájl**: a fuvarlista feltöltése. Alatta látszik, hány tétel és kapcsolattartó dolgozható fel.",
            "**Előző 3 hónap automatikus visszaellenőrzése**: összeveti a korábban letöltött (Drive-ra mentett) "
            "kimutatásokkal; eltérésnél figyelmeztet, a részletek lenyithatók. Az **Automatikus ellenőrzés "
            "frissítése** gomb újraolvassa a mentéseket.",
            "**Elszámolási hónap és kapcsolattartó** választása.",
            "**Ellenőrzések** alfül: több hónapra eső fuvarok, amelyekhez hónapot kell rendelni (**Hónap "
            "hozzárendelése**), negatív árrések, hibás importált sorok. **Teljes forráslista** alfül: a feltöltött "
            "fájl minden sora.",
            "Kártyák: jutalék összesen, elszámolt fuvarok, árrés extrákkal; alatta az MNB-árfolyam és a tételes "
            "előnézet.",
            "**Excel letöltése / PDF letöltése**: csak a jelzett hibák rendezése után érhető el. A kész fájlok, a "
            "forrás és a hónapbesorolások a Drive-ra mentődnek, és ez lesz a következő összehasonlítás alapja.",
        ],
    },
    {
        "cim": "Fuvar átsorolása",
        "tipus": "fül",
        "pontok": [
            "Egy fuvar áttehető másik elszámolási hónapra: add meg a **fuvarszámot**, válaszd ki az új hónapot, "
            "és mentsd (megjegyzés is írható).",
            "Az átsorolás minden kimutatásban és az elemzésben érvényes, az új hónap árfolyamával számol; az "
            "eredeti dátum megmarad.",
            "**Kézi átsorolás visszavonása**: visszaáll az eredeti dátum vagy a korábbi hónapdöntés.",
        ],
    },
    {
        "cim": "Jutalékelemzés",
        "tipus": "fül",
        "pontok": [
            "Kiválasztott **fuvarszervezők** és **elszámolási hónapok** jutaléka (alapból az utolsó 3 lezárt hónap).",
            "A kiválasztott hónapok **összege** és **havi átlaga** (az üres hónapok is számítanak a nevezőben).",
            "Havi jutalék fuvarszervezőnként oszlop- és vonaldiagramon, havi értékek és fuvarszervezőnkénti összeg "
            "táblázatban.",
            "Az eldöntetlen hónapú fuvarok nincsenek benne a számokban; ezeket figyelmeztetés jelzi.",
        ],
    },
    {
        "cim": "Használat és beállítások",
        "tipus": "fül",
        "pontok": [
            "Rövid használati útmutató és a számítás szabályai.",
            "**Árfolyam kézi rögzítése**: csak ha az automatikus MNB-lekérdezés nem sikerült. Lezárt hónap, pontos "
            "árfolyam, forrás és indoklás kell; a mentett árfolyam nem írható felül.",
        ],
    },
    {
        "cim": "Mentés",
        "pontok": [
            "A hónapdöntések és átsorolások rögzítéskor automatikusan mentődnek (a visszavonással együtt).",
            "Drive-hiba esetén a letöltés nem indul el mentés nélkül. A még le nem töltött állapot nem lesz új "
            "összehasonlítási alap.",
        ],
    },
]

LABLEC = ""
