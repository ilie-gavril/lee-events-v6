# Lee Events · Plan de publicare și revenire

19 decembrie 2026 · Comenzi propuse, neexecutate. Publicarea necesită aprobare explicită.

## 1. Înainte de orice push

- Confirmă în Cloudflare → Workers & Pages → lee-events-v6 → Settings → Builds dacă există Git integration. API-ul a răspuns 403 pentru triggers. Verifică repository, Production branch, Preview branches, Build command, Deploy command, root directory și variabilele de build, fără a copia valori sensibile. Consultă [Workers Builds](https://developers.cloudflare.com/workers/ci-cd/builds/configuration/).
- Confirmă că un eventual build rulează din rădăcină cu Python 3 și că publică exclusiv `dist/`. Oprește procedura dacă un push poate încărca rădăcina proiectului sau poate schimba rutele. Nu schimba setările fără acord.
- Proiectul static identificat este Worker-ul `lee-events-v6`. Pages nu a returnat proiecte. Ultimele trei versiuni publicate au sursa Wrangler. Înregistrarea respectivă nu dovedește cine a rulat comanda. Nu folosi Pages deploy pentru acest Worker.
- Păstrează serviciile și rutele existente. Lee Events folosește `lee-events.ro` și `lee-events.ro/*`. Cele cinci tipare pentru Song Requests sunt atribuite separat. [Cloudflare aplică tiparul cel mai specific](https://developers.cloudflare.com/workers/configuration/routing/routes/).
- Verifică versiunea activă înainte de publicare, inclusiv observabilitatea, data de compatibilitate, eventuale bindings noi și configurația de assets. La audit versiunea era `2fe0b4ae-15d1-45c6-a37b-76f1aa35d425` cu trafic integral, fără bindings, observabilitate activată și data 2026-11-23. Confirmă că este versiunea de revenire potrivită.
- Verifică din nou branch-urile remote. Dacă între timp a apărut `multi-page`, verifică diferențele înainte de a continua. Comenzile următoare presupun starea găsită la audit.

## 2. După aprobare, din rădăcina proiectului

```bash
git status -sb
git ls-remote --heads origin
git switch -c multi-page
python3 tools/build-production.py
python3 tools/build-event-pages.py --check
python3 tools/sync-faq-schema.py --check
node --check dist/script.js
node --check dist/content.js
git add -- .gitignore README.md 404.html index.html content.js script.js styles.css event-page.css llms.txt sitemap.xml
git add -- 78edce8bf40480321c2ae636c05d38af.txt
git add -- assets/gallery/botez assets/gallery/nunta assets/hero assets/services/dual-tone assets/services/effects.svg
git add -- event-content dj-nunta-iasi dj-botez-iasi dj-evenimente-iasi
git add -- tools/build-event-pages.py tools/build-production.py tools/sync-reviews.py
git diff --cached --check
git diff --cached --stat
git status --short
```

Verifică lista. Niciun original din NUNTA sau BOTEZ, niciun secret, raport intern sau dist nu intră în commit. Fișierul text IndexNow este intenționat public. Configurația Corporate rămâne în surse cu published=false. Respectă accesul la materialele clienților din repository.

```bash
git commit -m "Prepare Lee Events multi-page release and isolate static production assets"
git push -u origin multi-page
```

## 3. Publicare printr-o singură metodă

Dacă Git integration este deja configurată pentru producție pe multi-page și a fost aprobată, urmărește acel build. Dacă push-ul generează doar preview, verifică previzualizarea înainte de publicare. Dacă nu există automatizare de producție, metoda manuală de mai jos este pentru Worker-ul static existent, după confirmarea contului și configurației. Nu o dubla cu un deployment automat. Nu folosi un proiect nou și nu adăuga opțiuni pentru rute.

```bash
git branch --show-current
git status --short
python3 tools/build-production.py
npx wrangler@4.176.0 deployments list --name lee-events-v6
npx wrangler@4.176.0 deploy --dry-run --name lee-events-v6 --assets ./dist --compatibility-date 2026-11-23 --keep-vars
```

Continuă doar dacă branch-ul este multi-page, fișierele de publicat corespund commitului aprobat, contul este cel corect, nu există schimbări neprevăzute în Worker și setările remote trebuie păstrate. `--keep-vars` vizează variabilele, fără garanția păstrării tuturor setărilor remote. Dacă configurația necesită alte opțiuni, oprește-te pentru aprobare.

```bash
npx wrangler@4.176.0 deploy --name lee-events-v6 --assets ./dist --compatibility-date 2026-11-23 --keep-vars
npx wrangler@4.176.0 deployments list --name lee-events-v6
```

## 4. Verificare și rollback

```bash
for path in / /dj-nunta-iasi/ /dj-botez-iasi/ /dj-evenimente-iasi/ /dj-corporate-iasi/ /robots.txt /sitemap.xml /llms.txt /78edce8bf40480321c2ae636c05d38af.txt
do
  curl -sS -o /dev/null -w "%{http_code} %{url_effective} %{size_download}\\n" "https://lee-events.ro${path}"
done
```

Așteaptă 200 și conținutul potrivit pe paginile publice, 404 pe Corporate. Verifică și HTTPS, canonical, HTML fără JavaScript, ancore, formulare fără expediere, imagini, video și previzualizări sociale. Confirmă în dashboard că rutele aplicației au rămas la Worker-ul lor. Verifică doar fluxuri autorizate fără scriere. Dacă apar regresii majore, revino la versiunea confirmată înainte de publicare, exclusiv pentru site. Exemplul folosește versiunea observată la audit.

```bash
npx wrangler@4.176.0 rollback 2fe0b4ae-15d1-45c6-a37b-76f1aa35d425 --name lee-events-v6
```

Repetă verificările. Nu rescrie istoricul Git. [Rollback Cloudflare](https://developers.cloudflare.com/workers/configuration/versions-and-deployments/rollbacks/)

## 5. După stabilizarea producției

Verifică în PageSpeed Insights, Search Console, Rich Results Test și Schema Markup Validator. Confirmă sitemap-ul și inspectează paginile noi. Verifică textul cheii IndexNow pe domeniu înaintea oricărei notificări. Monitorizează 404, erori JavaScript, INP din trafic real și distribuția interogărilor între homepage și paginile dedicate. Nu modifica AI Crawl Control.
