// Raccourcis
const $ = (s) => document.querySelector(s);
const lire = (f, nom) => Number(f.elements[nom].value);

// Groupes du menu : titre, puis pages (fichier, icône, libellé)
const groupes = [
  ["Gestion", [["stocks", "warehouse", "Stocks"], ["transferts", "truck", "Transferts"], ["agents", "users", "Agents"]]],
  ["Suivi", [["carte", "map-pin", "Carte"]]],
];

// Lien d'une page, mis en évidence si elle est ouverte
const lien = ([page, icone, titre]) =>
  `<a href="${page}.html" title="${titre}" class="${location.pathname.includes(page) ? "actif" : ""}">
     <i data-lucide="${icone}"></i><span class="texte">${titre}</span></a>`;

// Construit la barre latérale
$("#menu").innerHTML = `
  <div class="marque"><i data-lucide="milk"></i><span class="texte">ESSIVIVI</span></div>
  <button type="button" id="bascule" class="bascule"></button>
  <nav>${groupes.map(([titre, pages]) =>
    `<p class="groupe"><span class="texte">${titre}</span></p>${pages.map(lien).join("")}`).join("")}
  </nav>
  <a href="connexion.html" class="sortie" title="Se déconnecter">
    <i data-lucide="log-out"></i><span class="texte">Déconnexion</span></a>`;

// Replie ou déplie le menu et mémorise le choix
function replier(reduit) {
  document.body.classList.toggle("reduit", reduit);
  localStorage.setItem("menuReduit", reduit);
  const bouton = $("#bascule");
  const libelle = reduit ? "Déplier le menu" : "Replier le menu";
  bouton.innerHTML = `<i data-lucide="${reduit ? "panel-left-open" : "panel-left-close"}"></i><span class="texte">Replier</span>`;
  bouton.title = libelle;
  bouton.setAttribute("aria-label", libelle);
  bouton.setAttribute("aria-expanded", !reduit);
  lucide.createIcons();
}

// État enregistré à l'ouverture
replier(localStorage.getItem("menuReduit") === "true");
// Active l'animation après le premier affichage
requestAnimationFrame(() => requestAnimationFrame(() => document.body.classList.add("anime")));

// Clic sur le bouton
$("#bascule").addEventListener("click", () => {
  replier(!document.body.classList.contains("reduit"));
  // Ajuste la carte à la nouvelle largeur
  setTimeout(() => window.dispatchEvent(new Event("resize")), 250);
});

// Message temporaire
function annoncer(texte, erreur = false) {
  const m = $("#message");
  m.textContent = texte;
  m.className = erreur ? "erreur" : "";
  m.style.display = "block";
  setTimeout(() => (m.style.display = "none"), 3500);
}

// Branche un formulaire
function formulaire(id, action) {
  $(id).addEventListener("submit", async (e) => {
    e.preventDefault();
    try { await action(e.target); }
    catch (err) { annoncer(err.message, true); }
  });
}