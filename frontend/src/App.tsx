import type { LanguageCode } from "./types/api";

const languages: Array<{ code: LanguageCode; label: string }> = [
  { code: "fr", label: "Français" },
  { code: "ar", label: "العربية" },
  { code: "tn-ar", label: "تونسي" },
  { code: "tn-latn", label: "Tounsi" },
  { code: "en", label: "English" },
  { code: "dz", label: "الجزائرية" },
  { code: "ly", label: "الليبية" },
  { code: "de", label: "Deutsch" },
  { code: "tr", label: "Türkçe" },
];

export default function App() {
  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <strong>AFI</strong>
          <span> Dalila</span>
        </div>
        <select aria-label="Langue" defaultValue="fr">
          {languages.map((language) => (
            <option key={language.code} value={language.code}>
              {language.label}
            </option>
          ))}
        </select>
      </header>

      <section className="workspace">
        <aside className="search-panel">
          <h1>Trouvez le terrain adapté à votre projet</h1>
          <p>Recherche par région, surface, prix et proximité.</p>
          <div className="placeholder">Filtres et résultats</div>
        </aside>

        <section className="map-panel" aria-label="Carte des zones industrielles">
          <div className="placeholder">Carte interactive AFI</div>
        </section>

        <aside className="chat-panel">
          <h2>Dalila</h2>
          <div className="conversation">
            Bonjour, décrivez votre projet et je vous guiderai.
          </div>
          <form>
            <label htmlFor="message">Votre question</label>
            <textarea id="message" rows={3} maxLength={500} />
            <button type="submit">Envoyer</button>
          </form>
        </aside>
      </section>
    </main>
  );
}

