// Historique, le plus récent en premier
async function historique() {
  const liste = await appel("/transferts");
  $("#historique").innerHTML = liste.reverse().map((t) =>
    `<tr><td>${t.id_transfert}</td><td>${new Date(t.date_transfert).toLocaleString("fr-FR")}</td>
     <td>${t.id_magasin}</td><td>${t.id_agent}</td>
     <td>${t.details.map((d) => `Produit ${d.id_produit} : ${d.quantite_transferee}`).join(", ")}</td></tr>`
  ).join("");
}

// Nouveau transfert
formulaire("#f-transfert", async (f) => {
  await appel("/transferts", {
    id_magasin: lire(f, "magasin"),
    // Provisoire jusqu'à l'authentification
    id_gestionnaire: 1,
    id_agent: lire(f, "agent"),
    lignes: [{ id_produit: lire(f, "produit"), quantite: lire(f, "quantite") }],
  });
  annoncer("Transfert enregistré");
  await historique();
});

// Chargement initial
historique().catch((e) => annoncer(e.message, true));