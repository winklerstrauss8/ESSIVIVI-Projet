// Protège l'affichage des textes venant de la base
const echapper = (t) => String(t).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

// Remplit une liste déroulante
function remplir(liste, elements, cle, nom) {
  liste.replaceChildren(...elements.map((e) => new Option(e[nom], e[cle])));
}

// Associe chaque identifiant à son nom
const noms = (elements, cle, nom) => Object.fromEntries(elements.map((e) => [e[cle], e[nom]]));

// Trouve le magasin du gestionnaire : seul le sien est accessible
async function monMagasin() {
  for (const m of await appel("/magasins/")) {
    try {
      await appel(`/stocks/magasins/${m.id_magasin}`);
      return m;
    } catch {
      // Magasin d'un autre gestionnaire
    }
  }
  throw new Error("Aucun magasin ne vous est affecté.");
}

// Agents rattachés à un magasin
async function agentsDe(idMagasin) {
  const utilisateurs = await appel(`/affectations/magasins/${idMagasin}/utilisateurs`);
  return utilisateurs.filter((u) => u.role === "agent");
}