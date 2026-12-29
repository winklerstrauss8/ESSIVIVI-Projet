const voir = $("#f-voir");
const appro = $("#f-appro");
let magasin;
let agents = [];
let produits = {};

// Une jauge par produit
function dessiner(stocks) {
  $("#jauges").innerHTML = stocks.map((s) => {
    // Pourcentage du total
    const part = (q) => (s.quantite_totale ? (100 * q) / s.quantite_totale : 0);
    return `<article class="carte-produit">${echapper(produits[s.id_produit] || "Produit inconnu")}
      <strong>${s.quantite_disponible}</strong>disponibles sur ${s.quantite_totale}
      <div class="jauge"><span class="libre" style="width:${part(s.quantite_disponible)}%"></span>
      <span class="reserve" style="width:${part(s.quantite_reservee)}%"></span></div>
      ${s.quantite_reservee} réservés</article>`;
  }).join("") || "<p>Aucun stock ici.</p>";
}

// Noms proposés selon le lieu choisi
function choisirLieu() {
  if (voir.elements.type.value === "magasins") {
    remplir(voir.elements.id, [magasin], "id_magasin", "nom_magasin");
  } else {
    remplir(voir.elements.id, agents, "user_id", "nom");
  }
}

// Affiche le stock du lieu choisi
async function afficher() {
  dessiner(await appel(`/stocks/${voir.elements.type.value}/${voir.elements.id.value}`));
}

voir.elements.type.addEventListener("change", () => {
  choisirLieu();
  $("#jauges").innerHTML = "";
});
formulaire("#f-voir", afficher);

// Approvisionnement
formulaire("#f-appro", async () => {
  const stocks = await appel(`/stocks/magasins/${magasin.id_magasin}/approvisionnement`, {
    id_produit: appro.elements.produit.value,
    quantite: Number(appro.elements.quantite.value),
  });
  voir.elements.type.value = "magasins";
  choisirLieu();
  dessiner(stocks);
  appro.elements.quantite.value = "";
  annoncer("Magasin approvisionné");
});

// Chargement initial
(async () => {
  magasin = await monMagasin();
  const catalogue = await appel("/produits/");
  produits = noms(catalogue, "id_produit", "libelle");
  agents = await agentsDe(magasin.id_magasin);
  remplir(appro.elements.magasin, [magasin], "id_magasin", "nom_magasin");
  remplir(appro.elements.produit, catalogue, "id_produit", "libelle");
  choisirLieu();
  await afficher();
})().catch((e) => annoncer(e.message, true));