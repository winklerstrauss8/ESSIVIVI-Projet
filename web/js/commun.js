// Raccourcis
const $ = (s) => document.querySelector(s);
const lire = (f, nom) => Number(f.elements[nom].value);

// Menu commun aux pages
const pages = [["stocks", "warehouse", "Stocks"], ["transferts", "truck", "Transferts"], ["carte", "map-pin", "Carte"]];
$("#menu").innerHTML = `<div class="marque"><i data-lucide="milk"></i> ESSIVIVI</div><nav>` +
  pages.map(([page, icone, titre]) =>
    `<a href="${page}.html" class="${location.pathname.includes(page) ? "actif" : ""}"><i data-lucide="${icone}"></i>${titre}</a>`
  ).join("") + "</nav>";
// Dessine les icônes
lucide.createIcons();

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