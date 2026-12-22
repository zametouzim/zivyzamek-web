window.DEMO_CONFIG={
 "backend": {
  "name": "test-repo"
 },
 "site_url": "https://www.zivyzamektouzim.cz/",
 "display_url": "https://www.zivyzamektouzim.cz/",
 "slug": {
  "encoding": "ascii",
  "clean_accents": true
 },
 "logo_url": "https://www.zivyzamektouzim.cz/img/logo.png",
 "media_folder": "img/uploads",
 "public_folder": "img/uploads",
 "collections": [
  {
   "name": "akce",
   "label": "Akce",
   "label_singular": "akci",
   "folder": "content/akce",
   "create": true,
   "delete": true,
   "format": "json",
   "extension": "json",
   "slug": "{{fields.date}}-{{slug}}",
   "identifier_field": "title",
   "summary": "{{date | date('D. M. YYYY')}}  ·  {{title}}",
   "sortable_fields": [
    {
     "field": "date",
     "default_sort": "desc"
    },
    {
     "field": "title"
    }
   ],
   "view_groups": [
    {
     "label": "Rok",
     "field": "date",
     "pattern": "\\d{4}"
    }
   ],
   "description": "Program i archiv akcí. Budoucí akce se samy ukazují v programu, po datu se přesunou do archivu.",
   "fields": [
    {
     "label": "Název akce",
     "name": "title",
     "widget": "string",
     "i18n": true,
     "required": true
    },
    {
     "label": "Datum",
     "name": "date",
     "widget": "datetime",
     "format": "YYYY-MM-DD",
     "date_format": "D. M. YYYY",
     "time_format": false,
     "picker_utc": true
    },
    {
     "label": "Konec (jen u vícedenních akcí)",
     "name": "end",
     "widget": "datetime",
     "format": "YYYY-MM-DD",
     "date_format": "D. M. YYYY",
     "time_format": false,
     "picker_utc": true,
     "required": false,
     "default": ""
    },
    {
     "label": "Čas",
     "name": "when",
     "widget": "string",
     "required": false,
     "hint": "Např. „sobota · 14:00“ nebo „so 10–16 · ne 10–17“",
     "i18n": true
    },
    {
     "label": "Účinkující (nepovinné)",
     "name": "ucinkujici",
     "widget": "list",
     "summary": "{{fields.jmeno}} ({{fields.typ}})",
     "fields": [
      {
       "label": "Jméno",
       "name": "jmeno",
       "widget": "string"
      },
      {
       "label": "Druh účinkujícího",
       "name": "typ",
       "widget": "select",
       "options": [
        "Hudebník / zpěvák (sólo)",
        "Básník / autor (autorské čtení)",
        "Herec / recitátor / vypravěč",
        "Přednášející / průvodce",
        "Lektor (dílna, cvičení)",
        "Kouzelník / žonglér / artista",
        "DJ",
        "Jiný jednotlivec",
        "Sbor",
        "Kapela",
        "Orchestr / komorní soubor",
        "Divadelní soubor",
        "Taneční soubor",
        "Folklorní soubor",
        "Šermířská / historická skupina",
        "Škola / ZUŠ",
        "Jiná skupina"
       ],
       "default": "Jiný jednotlivec",
       "hint": "Vyberte, co nejlépe sedí. Na webu se neukazuje, slouží pro Google."
      }
     ],
     "required": false,
     "i18n": "duplicate",
     "hint": "Jen u kulturních akcí: každého účinkujícího zvlášť (např. Blanka Lohrová = Básník / autor, Komorní sbor Rosa Coeli = Sbor). Zobrazí se na stránce akce a dostane je Google. U brigád nechte prázdné."
    },
    {
     "label": "Vstupné",
     "name": "vstupne",
     "widget": "select",
     "options": [
      "Neuvádět",
      "Dobrovolné",
      "Dobrovolné, doporučená částka",
      "Placené (podle rezervace)"
     ],
     "default": "Neuvádět",
     "required": false,
     "i18n": "duplicate",
     "hint": "Neuvádět = řádek se vstupným se na stránce akce neukáže (brigády). Dobrovolné = kasička. Doporučená částka = dobrovolné s doporučenou částkou, vyplňte ji níže. Placené = ceny se vypíšou z rezervace."
    },
    {
     "label": "Doporučená částka v Kč (jen u „Dobrovolné, doporučená částka“)",
     "name": "vstupne_castka",
     "widget": "number",
     "value_type": "int",
     "min": 1,
     "required": false,
     "i18n": "duplicate"
    },
    {
     "label": "Krátký text na kartičku v programu",
     "name": "short",
     "widget": "string",
     "required": false,
     "hint": "Jedna dvě věty. Ukazuje se jen u nadcházejících akcí.",
     "i18n": true
    },
    {
     "label": "Popis akce",
     "name": "text",
     "widget": "markdown",
     "required": false,
     "buttons": [
      "bold",
      "link"
     ],
     "editor_components": [],
     "modes": [
      "rich_text"
     ],
     "hint": "Každý odstavec na nový řádek.",
     "i18n": true
    },
    {
     "label": "Přeložit automaticky do EN/DE",
     "name": "prelozit",
     "widget": "boolean",
     "required": false,
     "default": true,
     "hint": "Po uložení doplní chybějící angličtinu a němčinu (DeepL). Když je vypnuté, překlad se neudělá a EN/DE můžete napsat sami. Ruční překlady se nikdy nepřepisují. Kredit DeepL: Zbývá 1 000 000 z 1 000 000 znaků (stav 27. 11. 2026)."
    },
    {
     "label": "Plakát",
     "name": "poster",
     "widget": "image",
     "required": false,
     "media_folder": "/img/plakaty",
     "public_folder": "img/plakaty",
     "choose_url": false
    },
    {
     "label": "Fotky",
     "name": "photos",
     "widget": "image",
     "multiple": true,
     "required": false,
     "media_folder": "/img/akce",
     "public_folder": "img/akce",
     "choose_url": false,
     "hint": "Fotky můžete vybrat nebo přetáhnout víc najednou. Pořadí změníte přetažením."
    },
    {
     "label": "Štítek",
     "name": "tag",
     "widget": "select",
     "required": false,
     "options": [
      "Pro děti",
      "Přijďte pomoct",
      "Pro všechny"
     ],
     "hint": "Ukazuje se v programu."
    },
    {
     "label": "Rezervace (akce s omezeným počtem míst)",
     "name": "rezervace",
     "widget": "object",
     "required": false,
     "collapsed": true,
     "hint": "Návštěvník vyplní formulář, zaplatí QR platbou (u akce zdarma bez platby) a po spárování platby dostane potvrzení e-mailem. Nezaplacená rezervace po 24 hodinách propadne. Rezervace najdete v Google tabulce Rezervace.",
     "fields": [
      {
       "label": "Počet míst (když akce nemá termíny)",
       "name": "kapacita",
       "widget": "number",
       "value_type": "int",
       "min": 1,
       "required": false,
       "hint": "Vyplňte buď toto číslo, nebo termíny níže. Když má akce termíny, toto číslo se nepoužije. Navýšit jde kdykoli, web i rezervace to převezmou zhruba do 10 minut po uložení."
      },
      {
       "label": "Termíny (skupiny)",
       "name": "terminy",
       "widget": "list",
       "required": false,
       "summary": "{{fields.cas}}: {{fields.kapacita}} míst",
       "hint": "Jen když se akce dělí na skupiny, např. prohlídky v 19:00, 20:00 a 21:00. Každý termín má vlastní počet míst a návštěvník si vybere; horní Počet míst se pak nepoužije. Počet míst jde kdykoli navýšit.",
       "fields": [
        {
         "label": "Čas nebo název skupiny",
         "name": "cas",
         "widget": "string",
         "hint": "Např. 19:00"
        },
        {
         "label": "Počet míst",
         "name": "kapacita",
         "widget": "number",
         "value_type": "int",
         "min": 1
        }
       ]
      },
      {
       "label": "Uzávěrka rezervací",
       "name": "uzaverka",
       "widget": "datetime",
       "format": "YYYY-MM-DDTHH:mm",
       "date_format": "D. M. YYYY",
       "time_format": "H:mm",
       "required": false,
       "hint": "Do kdy jde rezervovat. Když je prázdné, jde to do začátku dne akce."
      },
      {
       "label": "Ceny",
       "name": "ceny",
       "widget": "list",
       "required": false,
       "summary": "{{fields.druh}}: {{fields.cena}} Kč",
       "hint": "Buď Jednotné vstupné, nebo Dospělí a Děti. Akce zdarma: ceny nechte prázdné. Návštěvník pak zadá jen počet osob a potvrzení dostane hned e-mailem, bez platby.",
       "fields": [
        {
         "label": "Druh vstupného",
         "name": "druh",
         "widget": "select",
         "options": [
          "Dospělí",
          "Děti",
          "Jednotné vstupné"
         ]
        },
        {
         "label": "Cena v Kč za osobu",
         "name": "cena",
         "widget": "number",
         "value_type": "int",
         "min": 0
        }
       ]
      }
     ]
    },
    {
     "label": "Skrytá akce (nezobrazí se v programu ani v archivu, jen přes přímý odkaz)",
     "name": "skryta",
     "widget": "skryta-akce",
     "required": false,
     "default": false,
     "hint": "Hodí se pro akci připravenou dopředu: zveřejníte ji později tak, že přepínač vypnete. Nebo pro vyzkoušení rezervací. Když je zapnuto, ukáže se tu odkaz na akci ke zkopírování."
    },
    {
     "label": "Název je jen pracovní (na webu se zobrazí fialová poznámka „název?“)",
     "name": "titleTodo",
     "widget": "boolean",
     "required": false,
     "default": false
    }
   ],
   "editor": {
    "preview": false
   },
   "i18n": true
  },
  {
   "name": "tipy",
   "label": "Tipy z okolí",
   "label_singular": "tip z okolí",
   "folder": "content/tipy",
   "create": true,
   "delete": true,
   "format": "json",
   "extension": "json",
   "slug": "{{fields.datum}}-{{slug}}",
   "identifier_field": "nazev",
   "summary": "{{datum | date('D. M. YYYY')}}  ·  {{nazev}}",
   "sortable_fields": [
    {
     "field": "datum",
     "default_sort": "desc"
    },
    {
     "field": "nazev"
    }
   ],
   "description": "Plakáty akcí sousedních obcí na hlavní stránce (společná propagace). Tip se ukáže mezi našimi akcemi v jiné barvě a po svém datu sám zmizí. V Programu, kalendáři ani v newsletteru není.",
   "editor": {
    "preview": false
   },
   "i18n": true,
   "fields": [
    {
     "label": "Plakát",
     "name": "plakat",
     "widget": "image",
     "required": true,
     "media_folder": "/img/tipy",
     "public_folder": "img/tipy",
     "choose_url": false
    },
    {
     "label": "Název akce",
     "name": "nazev",
     "widget": "string",
     "i18n": true,
     "required": true,
     "maxlength": 40,
     "hint": "Nejvýš 40 znaků, ať je karta stejně vysoká jako naše."
    },
    {
     "label": "Datum",
     "name": "datum",
     "widget": "datetime",
     "format": "YYYY-MM-DD",
     "date_format": "D. M. YYYY",
     "time_format": false,
     "picker_utc": true,
     "hint": "Po tomhle dni tip sám zmizí."
    },
    {
     "label": "Čas (nepovinné)",
     "name": "cas",
     "widget": "string",
     "required": false,
     "i18n": true,
     "hint": "Např. „sobota 16h“"
    },
    {
     "label": "Popisek (nepovinné)",
     "name": "popisek",
     "widget": "string",
     "required": false,
     "i18n": true,
     "maxlength": 40,
     "hint": "Např. „Dům kultury Teplá“. Nejvýš 40 znaků."
    },
    {
     "label": "Odkaz na pořadatele (nepovinné)",
     "name": "odkaz",
     "widget": "string",
     "required": false,
     "i18n": "duplicate",
     "hint": "Odkaz na akci na Facebooku, Instagramu nebo web pořadatele. Na webu se místo adresy ukáže „Akce na Facebooku ↗“, „Na Instagramu ↗“ nebo „Web pořadatele ↗“. Bez odkazu se ukáže „Plakát →“."
    },
    {
     "label": "Přeložit automaticky do EN/DE",
     "name": "prelozit",
     "widget": "boolean",
     "required": false,
     "default": true,
     "hint": "Po uložení doplní chybějící angličtinu a němčinu (DeepL). Když je vypnuté, překlad se neudělá a EN/DE můžete napsat sami. Ruční překlady se nikdy nepřepisují. Kredit DeepL: Zbývá 1 000 000 z 1 000 000 znaků (stav 27. 11. 2026)."
    }
   ]
  },
  {
   "name": "stranky",
   "label": "Bloky na stránkách",
   "files": [
    {
     "name": "navsteva",
     "label": "Otevírací doba a kontakty",
     "file": "content/web/navsteva.json",
     "format": "json",
     "fields": [
      {
       "label": "Sezóna (text do patičky)",
       "name": "sezona",
       "widget": "string",
       "i18n": true,
       "required": true
      },
      {
       "label": "Sezóna od měsíce",
       "name": "sezona_od",
       "widget": "number",
       "value_type": "int",
       "min": 1,
       "max": 12
      },
      {
       "label": "Sezóna do měsíce",
       "name": "sezona_do",
       "widget": "number",
       "value_type": "int",
       "min": 1,
       "max": 12
      },
      {
       "label": "Vstup do zámku: kdy",
       "name": "vstup_cas",
       "widget": "string",
       "i18n": true,
       "required": true
      },
      {
       "label": "Vstup do zámku: cena",
       "name": "vstup_cena",
       "widget": "string",
       "i18n": true,
       "required": true
      },
      {
       "label": "Komentovaná prohlídka: kdy",
       "name": "prohlidka_cas",
       "widget": "string",
       "i18n": true,
       "required": true
      },
      {
       "label": "Komentovaná prohlídka: cena",
       "name": "prohlidka_cena",
       "widget": "string",
       "i18n": true,
       "required": true
      },
      {
       "label": "Mimo sezónu (anglická a německá stránka)",
       "name": "mimo_sezonu",
       "widget": "string",
       "required": false,
       "i18n": true,
       "hint": "Např. „po domluvě“. E-mail se doplní sám."
      },
      {
       "label": "Kontaktní osoby",
       "name": "kontakty",
       "widget": "list",
       "summary": "{{fields.jmeno}}, {{fields.funkce}}",
       "fields": [
        {
         "label": "Jméno",
         "name": "jmeno",
         "widget": "string",
         "i18n": "duplicate"
        },
        {
         "label": "Funkce",
         "name": "funkce",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Telefon",
         "name": "telefon",
         "widget": "string",
         "i18n": "duplicate"
        }
       ],
       "i18n": true,
       "required": true
      },
      {
       "label": "E-mail",
       "name": "email",
       "widget": "string"
      },
      {
       "label": "Číslo účtu",
       "name": "ucet",
       "widget": "string"
      },
      {
       "label": "Přeložit automaticky do EN/DE",
       "name": "prelozit",
       "widget": "boolean",
       "required": false,
       "default": true,
       "hint": "Po uložení doplní chybějící angličtinu a němčinu (DeepL). Když je vypnuté, překlad se neudělá a EN/DE můžete napsat sami. Ruční překlady se nikdy nepřepisují. Kredit DeepL: Zbývá 999 992 z 1 000 000 znaků (stav 25. 10. 2026)."
      }
     ],
     "i18n": true
    },
    {
     "name": "suvenyry",
     "label": "Suvenýry",
     "file": "content/web/suvenyry.json",
     "format": "json",
     "fields": [
      {
       "label": "Úvodní text",
       "name": "uvod",
       "widget": "string",
       "i18n": true,
       "required": true
      },
      {
       "label": "Položky",
       "name": "polozky",
       "widget": "list",
       "summary": "{{fields.nazev}} · {{fields.cena}}",
       "fields": [
        {
         "label": "Název",
         "name": "nazev",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Popis",
         "name": "popis",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Cena",
         "name": "cena",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Fotka",
         "name": "foto",
         "widget": "image",
         "required": false,
         "media_folder": "/img/suvenyry",
         "public_folder": "img/suvenyry",
         "choose_url": false,
         "i18n": "duplicate"
        },
        {
         "label": "Skladem",
         "name": "skladem",
         "widget": "boolean",
         "default": true,
         "i18n": "duplicate"
        }
       ],
       "i18n": true,
       "required": true
      },
      {
       "label": "Přeložit automaticky do EN/DE",
       "name": "prelozit",
       "widget": "boolean",
       "required": false,
       "default": true,
       "hint": "Po uložení doplní chybějící angličtinu a němčinu (DeepL). Když je vypnuté, překlad se neudělá a EN/DE můžete napsat sami. Ruční překlady se nikdy nepřepisují. Kredit DeepL: Zbývá 999 992 z 1 000 000 znaků (stav 25. 10. 2026)."
      }
     ],
     "i18n": true
    },
    {
     "name": "uvod",
     "label": "Úvodní stránka a archiv",
     "file": "content/web/uvod.json",
     "format": "json",
     "fields": [
      {
       "label": "Střídající se fotky na úvodu",
       "name": "hero",
       "widget": "list",
       "summary": "{{fields.cap}}",
       "fields": [
        {
         "label": "Fotka",
         "name": "src",
         "widget": "image",
         "required": true,
         "media_folder": "/img",
         "public_folder": "img",
         "choose_url": false,
         "i18n": "duplicate"
        },
        {
         "label": "Popis pro nevidomé",
         "name": "alt",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Popisek pod fotkou",
         "name": "cap",
         "widget": "string",
         "i18n": true,
         "required": true
        }
       ],
       "i18n": true,
       "required": true
      },
      {
       "label": "Sváteční přání na úvodu (PF, Velikonoce…)",
       "name": "pozdrav",
       "widget": "object",
       "collapsed": true,
       "required": false,
       "i18n": true,
       "hint": "Pás s obrázkem a krátkým textem pod hlavní fotkou úvodní stránky. Ukáže se jen od data „Zobrazit od“ do „Zobrazit do“ (včetně) a pak sám zmizí. Příští rok stačí vyměnit obrázek, přepsat texty a data. Obrázek nejlépe na šířku, např. 1754 × 1240 px.",
       "fields": [
        {
         "label": "Zapnuto",
         "name": "zobrazit",
         "widget": "boolean",
         "default": true,
         "required": false,
         "hint": "Vypnutím pás skryjete hned, bez ohledu na data.",
         "i18n": "duplicate"
        },
        {
         "label": "Zobrazit od",
         "name": "od",
         "widget": "datetime",
         "format": "YYYY-MM-DD",
         "date_format": "D. M. YYYY",
         "time_format": false,
         "picker_utc": true,
         "i18n": "duplicate"
        },
        {
         "label": "Zobrazit do (včetně)",
         "name": "do",
         "widget": "datetime",
         "format": "YYYY-MM-DD",
         "date_format": "D. M. YYYY",
         "time_format": false,
         "picker_utc": true,
         "i18n": "duplicate"
        },
        {
         "label": "Obrázek (přáníčko)",
         "name": "obrazek",
         "widget": "image",
         "media_folder": "/img/pozdravy",
         "public_folder": "img/pozdravy",
         "choose_url": false,
         "i18n": "duplicate"
        },
        {
         "label": "Barva pozadí pásu",
         "name": "barva",
         "widget": "color",
         "required": false,
         "default": "#7eb796",
         "hint": "Nejlépe barva okraje obrázku, aby pás plynule navazoval. Barva textu se zvolí sama (tmavá nebo světlá).",
         "i18n": "duplicate"
        },
        {
         "label": "Popis obrázku pro nevidomé",
         "name": "alt",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Nadtitulek",
         "name": "nadtitulek",
         "widget": "string",
         "i18n": true,
         "required": false,
         "hint": "Malý text nad nadpisem, např. PF 2027."
        },
        {
         "label": "Nadpis",
         "name": "nadpis",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Text",
         "name": "text",
         "widget": "text",
         "i18n": true,
         "required": false
        }
       ]
      },
      {
       "label": "Plakáty sezón v archivu",
       "name": "roky",
       "widget": "list",
       "summary": "{{fields.rok}}",
       "fields": [
        {
         "label": "Rok",
         "name": "rok",
         "widget": "string"
        },
        {
         "label": "Plakát sezóny",
         "name": "plakat",
         "widget": "image",
         "required": true,
         "media_folder": "/img/plakaty",
         "public_folder": "img/plakaty",
         "choose_url": false
        }
       ]
      },
      {
       "label": "Přeložit automaticky do EN/DE",
       "name": "prelozit",
       "widget": "boolean",
       "required": false,
       "default": true,
       "hint": "Po uložení doplní chybějící angličtinu a němčinu (DeepL). Když je vypnuté, překlad se neudělá a EN/DE můžete napsat sami. Ruční překlady se nikdy nepřepisují. Kredit DeepL: Zbývá 999 992 z 1 000 000 znaků (stav 25. 10. 2026)."
      }
     ],
     "i18n": true
    },
    {
     "name": "zahrada",
     "label": "Zámecká zahrada: stav prací a fotky",
     "file": "content/web/zahrada.json",
     "format": "json",
     "fields": [
      {
       "label": "Stav prací",
       "name": "kroky",
       "widget": "list",
       "summary": "{{fields.kdy}} · {{fields.co}}",
       "hint": "Po brigádě přepněte hotový krok na „hotovo“ a další na „probíhá“. Nový krok přidáte tlačítkem Přidat, pořadí přetažením.",
       "fields": [
        {
         "label": "Kdy",
         "name": "kdy",
         "widget": "string",
         "hint": "Např. 10/2026 nebo jaro 2027",
         "i18n": true,
         "required": true
        },
        {
         "label": "Co",
         "name": "co",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Stav",
         "name": "stav",
         "widget": "select",
         "options": [
          "hotovo",
          "probíhá",
          "plánováno"
         ],
         "default": "plánováno",
         "i18n": "duplicate"
        }
       ],
       "i18n": true,
       "required": true
      },
      {
       "label": "Fotky (Jak to šlo)",
       "name": "fotky",
       "widget": "list",
       "summary": "{{fields.popisek}}",
       "fields": [
        {
         "label": "Fotka",
         "name": "src",
         "widget": "image",
         "media_folder": "/img/zahrada",
         "public_folder": "img/zahrada",
         "choose_url": false,
         "i18n": "duplicate"
        },
        {
         "label": "Popisek pod fotkou",
         "name": "popisek",
         "widget": "string",
         "required": false,
         "hint": "Např. „1. 4. 2026: pařezy ven“",
         "i18n": true
        },
        {
         "label": "Co je na fotce (pro nevidomé)",
         "name": "popis",
         "widget": "string",
         "required": false,
         "i18n": true
        }
       ],
       "i18n": true,
       "required": true
      },
      {
       "label": "Přeložit automaticky do EN/DE",
       "name": "prelozit",
       "widget": "boolean",
       "required": false,
       "default": true,
       "hint": "Po uložení doplní chybějící angličtinu a němčinu (DeepL). Když je vypnuté, překlad se neudělá a EN/DE můžete napsat sami. Ruční překlady se nikdy nepřepisují. Kredit DeepL: Zbývá 999 992 z 1 000 000 znaků (stav 25. 10. 2026)."
      }
     ],
     "i18n": true
    },
    {
     "name": "partneri",
     "label": "Partneři (pruh „Podporují nás“)",
     "file": "content/web/partneri.json",
     "format": "json",
     "fields": [
      {
       "label": "Partneři",
       "name": "partneri",
       "widget": "list",
       "summary": "{{fields.nazev}}",
       "hint": "Pořadí změníte přetažením. Bez loga se partner ukáže jako text.",
       "fields": [
        {
         "label": "Název",
         "name": "nazev",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Odkaz na jejich web",
         "name": "odkaz",
         "widget": "string",
         "required": false,
         "hint": "Celá adresa, např. https://www.touzim.cz/",
         "i18n": "duplicate"
        },
        {
         "label": "Logo",
         "name": "logo",
         "widget": "image",
         "required": false,
         "media_folder": "/img/partneri",
         "public_folder": "img/partneri",
         "choose_url": false,
         "hint": "Nejlépe PNG s průhledným pozadím.",
         "i18n": "duplicate"
        },
        {
         "label": "Popisek pod názvem",
         "name": "popis",
         "widget": "string",
         "required": false,
         "hint": "Když ho vyplníte, ukáže se logo vedle názvu a popisku, např. „grafika a plakáty“.",
         "i18n": true
        }
       ],
       "i18n": true,
       "required": true
      },
      {
       "label": "Přeložit automaticky do EN/DE",
       "name": "prelozit",
       "widget": "boolean",
       "required": false,
       "default": true,
       "hint": "Po uložení doplní chybějící angličtinu a němčinu (DeepL). Když je vypnuté, překlad se neudělá a EN/DE můžete napsat sami. Ruční překlady se nikdy nepřepisují. Kredit DeepL: Zbývá 999 992 z 1 000 000 znaků (stav 25. 10. 2026)."
      }
     ],
     "i18n": true
    }
   ],
   "editor": {
    "preview": false
   },
   "i18n": true
  },
  {
   "name": "vlastni_stranky",
   "label": "Vlastní stránky",
   "label_singular": "stránku",
   "folder": "content/stranky",
   "create": true,
   "delete": true,
   "format": "json",
   "extension": "json",
   "slug": "{{slug}}",
   "identifier_field": "nazev",
   "summary": "{{nazev}}",
   "sortable_fields": [
    {
     "field": "poradi",
     "default_sort": "asc"
    },
    {
     "field": "nazev"
    }
   ],
   "description": "Nové stránky s vlastním obsahem. Obsah poskládáte z bloků (nadpis, text, fotka, galerie, tlačítko), vzhled se převezme z webu.",
   "fields": [
    {
     "label": "Název stránky",
     "name": "nazev",
     "widget": "string",
     "i18n": true,
     "required": true
    },
    {
     "label": "Text do menu",
     "name": "menu",
     "widget": "string",
     "required": false,
     "hint": "Krátce, jedno dvě slova. Když zůstane prázdné, použije se název stránky.",
     "i18n": true
    },
    {
     "label": "Ukázat v menu",
     "name": "v_menu",
     "widget": "boolean",
     "default": true,
     "hint": "Když je vypnuté, stránka existuje, ale v menu není (dá se na ni odkázat)."
    },
    {
     "label": "Pořadí v menu",
     "name": "poradi",
     "widget": "number",
     "value_type": "int",
     "default": 10,
     "hint": "Menší číslo = víc vlevo. Vlastní stránky jsou v menu před „Podpořte nás“."
    },
    {
     "label": "Malý nadpis nad názvem",
     "name": "nadtitulek",
     "widget": "string",
     "required": false,
     "hint": "Např. „Pro školy“.",
     "i18n": true
    },
    {
     "label": "Úvodní odstavec",
     "name": "perex",
     "widget": "text",
     "required": false,
     "i18n": true
    },
    {
     "label": "Obsah",
     "name": "bloky",
     "widget": "list",
     "required": false,
     "label_singular": "blok",
     "types": [
      {
       "label": "Nadpis",
       "name": "nadpis",
       "widget": "object",
       "summary": "{{fields.text}}",
       "fields": [
        {
         "label": "Nadpis",
         "name": "text",
         "widget": "string",
         "i18n": true,
         "required": true
        }
       ]
      },
      {
       "label": "Text",
       "name": "text",
       "widget": "object",
       "summary": "{{fields.text}}",
       "fields": [
        {
         "label": "Text",
         "name": "text",
         "widget": "markdown",
         "buttons": [
          "bold",
          "italic",
          "link"
         ],
         "editor_components": [],
         "modes": [
          "rich_text"
         ],
         "hint": "Nový odstavec = nový řádek.",
         "i18n": true,
         "required": true
        }
       ]
      },
      {
       "label": "Fotka",
       "name": "fotka",
       "widget": "object",
       "summary": "{{fields.popisek}}",
       "fields": [
        {
         "widget": "image",
         "media_folder": "/img/stranky",
         "public_folder": "img/stranky",
         "choose_url": false,
         "label": "Fotka",
         "name": "src",
         "i18n": "duplicate"
        },
        {
         "label": "Popisek",
         "name": "popisek",
         "widget": "string",
         "required": false,
         "i18n": true
        }
       ]
      },
      {
       "label": "Galerie",
       "name": "galerie",
       "widget": "object",
       "summary": "fotky",
       "fields": [
        {
         "label": "Fotky",
         "name": "fotky",
         "widget": "image",
         "multiple": true,
         "media_folder": "/img/stranky",
         "public_folder": "img/stranky",
         "choose_url": false,
         "i18n": "duplicate",
         "required": true,
         "hint": "Fotky můžete vybrat nebo přetáhnout víc najednou."
        }
       ]
      },
      {
       "label": "Tlačítko",
       "name": "tlacitko",
       "widget": "object",
       "summary": "{{fields.text}}",
       "fields": [
        {
         "label": "Text tlačítka",
         "name": "text",
         "widget": "string",
         "i18n": true,
         "required": true
        },
        {
         "label": "Kam vede",
         "name": "odkaz",
         "widget": "string",
         "hint": "Adresa webu, nebo stránka tohoto webu, např. #program",
         "i18n": "duplicate"
        }
       ]
      }
     ],
     "i18n": true
    },
    {
     "label": "Přeložit automaticky do EN/DE",
     "name": "prelozit",
     "widget": "boolean",
     "required": false,
     "default": true,
     "hint": "Po uložení doplní chybějící angličtinu a němčinu (DeepL). Když je vypnuté, překlad se neudělá a EN/DE můžete napsat sami. Ruční překlady se nikdy nepřepisují. Kredit DeepL: Zbývá 1 000 000 z 1 000 000 znaků (stav 27. 11. 2026)."
    }
   ],
   "editor": {
    "preview": false
   },
   "i18n": true
  }
 ],
 "i18n": {
  "structure": "single_file",
  "locales": [
   "cs",
   "en",
   "de"
  ],
  "default_locale": "cs"
 },
 "locale": "cs",
 "load_config_file": false
};
