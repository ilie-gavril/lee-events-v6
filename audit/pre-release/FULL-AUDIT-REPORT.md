# Lee Events · Audit de prepublicare · 19 decembrie 2026

## A. Rezumat executiv

**NOT READY FOR PRODUCTION pentru publicarea cerută de pe multi-page.** Versiunea statică locală a trecut verificările. Branch-ul exact lipsește, iar politica de deployment automat nu a putut fi confirmată. Nu există un defect critic demonstrat în cele patru pagini. Înaintea unui push trebuie clarificat dacă produce un preview, o publicare live sau niciun deployment. Nu s-au efectuat operațiuni de publicare.

Branch activ `feature/multi-page`, HEAD `692402e`. La începutul auditului existau 9 fișiere urmărite modificate și 124 neurmărite. Nicio schimbare nu este în staging. Cele 13 constatări din D includ 10 remediate și 3 rămase. Configurarea de producție și crearea branch-ului sunt decizii separate de calitatea build-ului.

## B. Rezultatele auditului

| Domeniu | Stare | Dovezi |
|---|---|---|
| Git | FAIL | Branch-ul solicitat nu există. Nicio divergență între commit-urile main și feature/multi-page. |
| Build | PASS | Python, verificare regenerare, sincronizare FAQ, Node syntax, Wrangler dry-run. |
| Rutare | PASS | Patru răspunsuri 200, rute inexistente 404. Wrangler local a răspuns 307 pentru normalizarea slash-ului, serverul Python 301. |
| UI/UX | PASS | Componente, fonturi, SVG Dual Tone, navbar fix, CTA și capturi reprezentative. Corecția Contact a trecut retestarea. |
| Responsive | PASS | 40 de combinații fără overflow orizontal sau coliziuni detectate în antet. |
| Funcționalitate | PASS | 12 fluxuri Chrome cu formulare simulate. Legăturile externe au fost verificate separat. |
| Conținut | PASS | Nicio secțiune incompletă observată. Citatele autentice păstrează ortografia clienților. |
| Media | PASS | 9 MP4 locale, verificări WebP, dimensiuni, SVG și fonturi. Embedurile externe au limitări de verificare. |
| Technical SEO | PASS | Sitemap, canonical, HTML inițial, linkuri, OG, Twitter, robots și favicon. |
| Schema.org | PASS | Verificare locală, 36 de identificatori definiți în ansamblul grafului, nicio referință @id internă nerezolvată. |
| GEO | PASS | Identitate și servicii în HTML, llms.txt actualizat, informații de contact și FAQ sincronizate. |
| Performanță | PASS | Ultima rundă locală Lighthouse îndeplinește obiectivele de laborator. INP real rămâne necunoscut. |
| Accesibilitate | WARNING | Scoruri automate 100. Navigare de bază testată, fără certificare WCAG. |
| Securitate | WARNING | Niciun secret identificat în verificările efectuate. Antete opționale de evaluat. |
| Cloudflare | WARNING | Worker și rute verificate. Workers Builds și regulile de cache au returnat 403 la citire. |
| Song Requests | NOT TESTED live | Separarea rutelor a fost verificată în Cloudflare și local. Nicio cerere live către aplicație. |

## C. Pagini și măsurători

Toate paginile au HTTP 200 în mediul local, canonical identic cu URL-ul indicat, HTML ro-RO, robots index, follow, H1 unic, Open Graph, Twitter, favicon și conținut în sursa HTML. Numărul fotografiilor se referă la galeria distinctă. Numărul de elemente img include imaginile de interfață, posterele și locul rezervat lightbox-ului.

### https://lee-events.ro/ 

- Title — DJ și MC pentru Nunți și Botezuri în Iași | Lee Events
- Descriere — DJ și MC pentru nunți, botezuri, petreceri private și corporate în Iași. Sonorizare și lumini adaptate evenimentului, cu deplasare în funcție de locație.
- H1 — DJ & MC PENTRU EVENIMENTE ÎN IAȘI
- Imagine OG — https://lee-events.ro/assets/og-cover.jpg
- 9 fotografii, 8 Reel-uri Instagram, 23 întrebări, 11 recenzii, 12 elemente img.
- Identitatea principală, contact și catalog. Au fost corectate ancorarea Contact și consecvența metadatelor. Corporate rămâne serviciu și opțiune de contact. 

### https://lee-events.ro/dj-nunta-iasi/ 

- Title — DJ Nuntă Iași – DJ & MC pentru nunți | Lee Events
- Descriere — DJ și MC pentru nunți în Iași. Muzică personalizată, sonorizare profesională, lumini dinamice și momente live, adaptate evenimentului vostru.
- H1 — DJ & MC pentru nunți în Iași
- Imagine OG — https://lee-events.ro/assets/gallery/webp/foto-5-960.webp
- 9 fotografii, 4 MP4 și 2 Reel-uri, 23 întrebări, 2 recenzii, 17 elemente img.
- Nuntă, primul dans, muzică și MC. Corecții pentru Contact, imaginea principală JSON-LD și LCP. 

### https://lee-events.ro/dj-botez-iasi/ 

- Title — DJ Botez Iași – DJ & MC pentru botezuri | Lee Events
- Descriere — DJ și MC pentru botezuri în Iași. Muzică pentru toate generațiile, sonorizare profesională și lumini adaptate atmosferei petrecerii.
- H1 — DJ & MC pentru botezuri în Iași
- Imagine OG — https://lee-events.ro/assets/evenimente/botez.webp
- 9 fotografii, 5 MP4, 21 întrebări, 7 recenzii, 16 elemente img.
- Botez și cumătrie. Documentul generat folosește ro-RO. Nicio eroare funcțională specifică detectată. 

### https://lee-events.ro/dj-evenimente-iasi/ 

- Title — DJ Petreceri Private Iași – Majorate și Aniversări | Lee Events
- Descriere — DJ și MC pentru majorate, cununii civile, aniversări, banchete și petreceri private în Iași. Muzică mixată live, sonorizare, lumini și efecte speciale.
- H1 — DJ & MC pentru evenimente și petreceri private în Iași
- Imagine OG — https://lee-events.ro/assets/og-cover.jpg
- 23 fotografii, 0, 24 întrebări, 11 recenzii, 25 elemente img.
- Majorate, cununii civile, aniversări și banchete. Prioritatea fonturilor ajustată. Două rânduri inițiale de fotografii, buton de extindere, recenzii pe un rând. 

Homepage-ul definește Organization, Person, WebSite, WebPage/FAQPage, ContactPoint, ImageObject, City, AdministrativeArea, OfferCatalog și Service. Paginile dedicate reutilizează identificatorii centrali și includ WebPage/FAQPage, ImageObject, Service și BreadcrumbList. Pagina privată adaugă catalogul celor șase categorii. 91 de întrebări verificate în total, dintre care 68 pe paginile dedicate. Nicio entitate Event, evaluare artificială sau ofertă cu preț inventat. În graful general este indicată explicit zona de bază Iași și județul Iași. Paginile dedicate și llms.txt precizează cele opt orașe deservite, fără sedii fictive.

### Lighthouse 13.9.1

Ordinea scorurilor este performanță, accesibilitate, bune practici, SEO. FCP, LCP, Speed Index și TTFB sunt în milisecunde. TTFB este aproximat prin timpul răspunsului documentului local. Transferul este cel raportat de Lighthouse, în KiB, fără activarea clipurilor.

| Pagină | Scoruri | FCP | LCP | CLS | TBT ms | Speed Index | TTFB | Cereri | KiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| home mobile | 99 / 100 / 100 / 100 | 1722.7 | 1722.7 | 0.001 | 10.5 | 1722.7 | 0 | 23 | 403 |
| home desktop | 100 / 100 / 100 / 100 | 384.0 | 384.0 | 0.001 | 0 | 384.0 | 0 | 25 | 462 |
| nunta mobile | 98 / 100 / 100 / 100 | 1502.0 | 2327.5 | 0.0 | 0 | 1502.0 | 0 | 15 | 302 |
| nunta desktop | 100 / 100 / 100 / 100 | 362.3 | 722.3 | 0.002 | 0 | 362.3 | 0 | 21 | 671 |
| botez mobile | 99 / 100 / 100 / 100 | 1501.5 | 1876.5 | 0.001 | 0 | 1501.5 | 0 | 15 | 289 |
| botez desktop | 100 / 100 / 100 / 100 | 362.5 | 462.5 | 0.003 | 0 | 362.5 | 0 | 19 | 395 |
| evenimente mobile | 97 / 100 / 100 / 100 | 1802.8 | 2402.8 | 0 | 0 | 1802.8 | 2 | 16 | 318 |
| evenimente desktop | 100 / 100 / 100 / 100 | 362.7 | 522.7 | 0 | 0 | 362.7 | 0 | 24 | 636 |

## D. Registrul constatărilor

Nu am identificat probleme CRITICAL confirmate. HIGH include blocajele operaționale care trebuie clarificate înainte de publicare. Observațiile de măsurare fără defect demonstrat sunt în H.

| ID | Severitate | Fișier sau sistem | Cauză și impact | Acțiune | Stare |
|---|---|---|---|---|---|
| 01 | HIGH | Git local și origin | multi-page lipsește. Publicarea după numele cerut ar eșua sau ar folosi alt branch. | Creare din starea verificată după aprobare. | Deschis |
| 02 | HIGH | Workers Builds | 403 la triggers și cache. Efectul unui push și directorul publicat automat sunt necunoscute. | Confirmare în dashboard înainte de push. | Deschis |
| 03 | HIGH | script.js | Centrarea formularelor mai înalte decât ecranul ascundea titlul Contact pe mobil, pe homepage și Nunți. | Limitarea centrării la secțiunile scurte și verificarea ancorelor la toate lățimile. | Remediat |
| 04 | HIGH | tools/build-production.py, content.js | Patru recenzii arhivate și nume erau livrate în comentarii JavaScript. | Export doar al porțiunii publice, cu verificare împotriva pierderii de cod. Arhiva rămâne în sursă. | Remediat |
| 05 | MEDIUM | .gitignore | 14 originale din NUNTA, aproximativ 276 MiB, puteau fi adăugate accidental în Git. | Excludere la nivelul rădăcinii, la fel ca BOTEZ. | Remediat |
| 06 | MEDIUM | event-content/dj-nunta-iasi.json, assets/hero | Imagine unică de 132 KiB. LCP mobil inițial 2,78 s. | Variantă 828 × 1104 de aproximativ 51 KiB și srcset. LCP final 2,33 s. | Remediat |
| 07 | MEDIUM | tools/build-event-pages.py | Pe Nunți, primaryImageOfPage indica o fotografie din galerie în locul imaginii principale. | Folosirea heroBackdrop în JSON-LD. Coperta socială aprobată este păstrată. | Remediat |
| 08 | MEDIUM | tools/build-event-pages.py | Trei preîncărcări de fonturi concurau cu resursele critice pe pagina privată. Unele măsurători au depășit 2,5 s. | Prioritate redusă pentru preîncărcări. LCP final 2,40 s, de urmărit în trafic. | Remediat |
| 09 | LOW | llms.txt | Secțiunea Tipuri de evenimente era descrisă cu vechea categorie Corporate și sumarul zonelor era incomplet. | Corelare cu grila și lista celor opt orașe. Oferta Corporate rămâne. | Remediat |
| 10 | LOW | index.html, content.js, configurații și generator | Scriere neuniformă a numelui artistului, limbă generală și robots implicit pe homepage. | DJ LEE în textele editoriale, ro-RO în documente și robots explicit. Recenziile au rămas intacte. | Remediat |
| 11 | LOW | tools/build-production.py | Fonturi TTF neutilizate, două variante vechi ale portretului și o copie identică a siglei ocupau spațiu în dist. | Excludere din export și protecție la înlocuirea dist. Sursele rămân. | Remediat |
| 12 | LOW | tools/build-event-pages.py | Spații finale pe câte o linie din formularele generate ar fi eșuat la verificarea diff-ului după staging. | Eliminare în șablon, regenerare și verificarea inclusiv a fișierelor noi. | Remediat |
| 13 | MEDIUM | _headers și domeniu | CSP, Permissions-Policy și HSTS nu au fost observate pe răspunsul public verificat. | Evaluare separată cu testarea embedurilor și a aplicației înainte de activare. | Deschis |

## E. Modificări și verificări

- Create în proiect — assets/hero/miri-lac-828.webp și cele două documente din audit/pre-release. Rapoartele anterioare din rădăcină au fost păstrate.
- Modificate în acest audit — .gitignore, index.html, content.js, script.js, llms.txt, event-content/dj-nunta-iasi.json, event-content/dj-evenimente-iasi.json, tools/build-event-pages.py, tools/build-production.py și cele trei fișiere index.html regenerate. Niciun original șters. Nu am schimbat CSS-ul aprobat, sitemap.xml, lastmod, robots.txt, rutele sau regulile Cloudflare.
- dist regenerat — 189 fișiere, 111,29 MiB față de 115,34 MiB inițial. Aproximativ 110,9 MiB de imagini, video, SVG și fonturi. 9 MP4 însumează 98,78 MiB. Cele mai mari sunt dj-botez-mix-live-si-dans.mp4 (20,91 MiB), nunta-targu-frumos.mp4 (19,28 MiB) și dj-botez-jocuri-de-lumini.mp4 (14,04 MiB). Toate au H.264, AAC și Fast Start. Niciun original NUNTA sau BOTEZ în export.
- Verificări media — 119 WebP, 15 JPG, 1 PNG, 21 SVG, 4 WOFF2. Dimensiuni, existență, decodare imagini, parsare XML și semnătură WOFF2. Compararea miniaturilor nu a identificat fotografii repetate în aceeași galerie. Galeria privată are 23 de fotografii distincte din 27 de apariții. Imaginile mărite se solicită la deschidere. Dialogul conține inițial un img gol, dimensionat când se alege fotografia.
- Verificări automate — build-production.py, build-event-pages.py --check, sync-faq-schema.py --check, node --check pentru cele două scripturi publice, git diff --check, parserul SEO local, verificări statice de URL, ancore, FAQ, Schema.org, imagini și sitemap. Nu există proiect TypeScript, lint sau suită npm configurată. Wrangler 4.176.0 --dry-run a trecut. Comanda a fost simulată fără upload.
- UI — Chrome la 320, 375, 390, 430, 768, 1024, 1280, 1440, 1920 și 2560 px. Capturi reprezentative, verificări DOM ale titlurilor, cardurilor, meniului, conținutului și ancorelor. Fluxuri interactive la 390, 768 și 1440 px, inclusiv meniu, CTA, fotografie, săgeți, Tab în dialog, Escape, revenirea focusului, primul clip local din fiecare galerie video, carusel, categorii FAQ, Enter și formular. Nicio eroare JS sau resursă HTTP eșuată observată în fluxurile finale. Testul funcțional a folosit reduced motion. Nu toate animațiile și gesturile au fost inspectate manual.
- Formularul folosește validarea nativă și deschide WhatsApp cu date codificate. Testele au interceptat window.open. Nu există trimitere către backend, confirmare de livrare sau mecanism propriu antispam. Linkurile telefon și email au fost verificate în HTML. Distribuirea pe dispozitiv și expedierea efectivă nu au fost testate.
- HTTP extern — profilurile Facebook și Instagram, pagina Facebook Reviews, 8 Reel-uri, embed.js, Google Maps, share.google și wa.me au răspuns 200 după urmărirea redirecturilor. Un 200 nu confirmă accesul anonim la conținut în toate regiunile.
- SEO — sitemap-ul are doar cele patru pagini canonice listate în C, toate legate intern. Nu există pagini orfane sau rută Corporate exportată. Fișierul local IndexNow corespunde numelui. Verificarea din producție rămâne necesară. Nu s-au trimis notificări. Title-ul homepage-ului menționează nunți și botezuri, deci există o suprapunere tematică. H1 și conținutul diferențiază intenția generală de paginile dedicate. Fără date Search Console nu este demonstrată canibalizarea.
- GEO — DJ LEE, Lee Events, activitate din 2016, Open-Format, MC, serviciile tehnice și artistice, orașele, deplasarea și contactul se regăsesc în conținutul site-ului. robots.txt local și public permite acces general. Googlebot, Bingbot, Applebot, PerplexityBot și OAI-SearchBot au roluri de căutare sau descoperire. ChatGPT-User efectuează acces la cererea utilizatorilor. GPTBot și ClaudeBot sunt asociate colectării pentru antrenare. Politicile efective ale rețelei pot diferi de robots.txt. Vezi [OpenAI](https://developers.openai.com/api/docs/bots), [Anthropic](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler), [Apple](https://support.apple.com/en-us/119829) și [Perplexity](https://docs.perplexity.ai/guides/bots). Nu s-au modificat preferințele și nu se garantează indexare sau recomandări.
- Securitate — căutare locală după tipare de credențiale, fișiere .env și chei private, fără potriviri relevante. Niciun secret raportat. Niciun manifest de dependențe de producție. Instrumentele temporare au fost instalate în afara site-ului. Niciun mixed content observat. Linkurile externe cu target blank includ noopener. JSON-LD și valorile HTML generate sunt escapate. Domeniul a furnizat nosniff, strict-origin-when-cross-origin și cache-control cu revalidare. CSS live a fost servit gzip, cu CF-Cache-Status HIT. Antetele live aparțin versiunii anterioare.
- Performanță — CSS comun de aproximativ 46 KiB și CSS dedicat de aproximativ 15 KiB blochează randarea inițială. Lighthouse estimează circa 16–30 KiB CSS nefolosit la prima afișare. O parte deservește stări interactive și breakpoint-uri. Nu am eliminat selectori pe baza unei singure capturi. Nu s-a raportat o economie semnificativă de JS nefolosit. JS este defer, Instagram este încărcat la cerere. Nu s-a efectuat profilare heap de durată. În jurnalul serverului local s-au observat conexiuni închise de client la audit, fără erori HTTP în cererile raportate de Lighthouse.

## F. Git

Remote origin — https://github.com/ilie-gavril/lee-events-v6.git. Branch-urile locale și remote main, feature/multi-page și feature/song-requests au indicat 692402e. Diferență main...HEAD 0/0. Niciun conflict în index. Istoric recent 692402e, faa3fb0, 768e176, 6a61233 și edd951c. Nu s-a schimbat branch-ul.

La final, 10 fișiere tracked modificate, 113 fișiere noi incluzând cele două rapoarte. Diff tracked cumulat cu lucrul anterior — 1.268 adăugări și 923 eliminări. Codul necomis conține întreaga remodelare. Fișiere noi — 404.html, galerii optimizate, hero, SVG, trei directoare publice, configurații event-content, event-page.css, scripturi de build și audit/pre-release. Nu utiliza git add global. Mesaj recomandat — `Prepare Lee Events multi-page release and isolate static production assets`.

## G. Publicare

[Plan complet, comenzi Git, verificări Cloudflare și rollback](ACTION-PLAN.md). Nu s-a efectuat commit, push, merge, schimbare de branch, deployment, actualizare Cloudflare, solicitare de indexare sau notificare IndexNow.

## H. Limite

- Cloudflare a permis citirea rutelor și versiunilor, dar nu a triggerelor sau a cache rules. Variabilele și secretele build-ului remote nu au fost inventariate. Nu s-a testat aplicația live, baza de date sau autentificarea.
- Wrangler local a returnat 404 cu corp gol pe rute inexistente. Fișierul 404.html nu asigură singur afișarea unei pagini personalizate în Workers. Nu s-a activat fallback SPA și nu s-a modificat configurarea remote. Vezi [rutarea Cloudflare](https://developers.cloudflare.com/workers/static-assets/routing/static-site-generation/).
- Testarea a folosit Chrome, fără Safari, dispozitive fizice, cititor de ecran sau validatoare externe Schema.org. Testele nu certifică WCAG 2.2 AA și nu garantează rich results. Monitorizarea pe termen lung, INP din trafic, datele comerciale și autenticitatea independentă a recenziilor nu au fost validate. Au fost păstrate recenziile și datele furnizate de proiect.
- Lighthouse este o simulare locală, fără CDN și fără traficul real. Ultima regenerare după măsurători a eliminat doar o linie cu spații din fiecare formular. Verificările statice și build-ul au fost repetate. Niciun scor nu reprezintă o garanție de producție.
