const saisie = $("#f-transfert");
let magasin;
let agents = {};
let produits = {};

// Historique, le plus récent en premier
async function historique() {
  const liste = await appel("/transferts");
  $("#historique").innerHTML = liste.map((t, i) =>
    `<tr><td>${i + 1}</td><td>${new Date(t.date_transfert).toLocaleString("fr-FR")}</td>
     <td>${echapper(magasin.nom_magasin)}</td><td>${echapper(agents[t.id_agent] || "Agent inconnu")}</td>
     <td>${t.details.map((d) =>
       `${echapper(produits[d.id_produit] || "Produit inconnu")} : ${d.quantite_transferee}`).join(", ")}</td></tr>`
  ).reverse().join("");
}

// Nouveau transfert
formulaire("#f-transfert", async () => {
  await appel("/transferts", {
    id_magasin: magasin.id_magasin,
    id_agent: saisie.elements.agent.value,
    lignes: [{
      id_produit: saisie.elements.produit.value,
      quantite: Number(saisie.elements.quantite.value),
    }],
  });
  saisie.elements.quantite.value = "";
  annoncer("Transfert enregistré");
  await historique();
});

// Chargement initial
(async () => {
  magasin = await monMagasin();
  const equipe = await agentsDe(magasin.id_magasin);
  const catalogue = await appel("/produits/");
  agents = noms(equipe, "user_id", "nom");
  produits = noms(catalogue, "id_produit", "libelle");
  remplir(saisie.elements.magasin, [magasin], "id_magasin", "nom_magasin");
  remplir(saisie.elements.agent, equipe, "user_id", "nom");
  remplir(saisie.elements.produit, catalogue, "id_produit", "libelle");
  await historique();
})().catch((e) => annoncer(e.message, true));