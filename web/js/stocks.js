// Une jauge par produit
function dessiner(stocks) {
  $("#jauges").innerHTML = stocks.map((s) => {
    // Pourcentage du total
    const part = (q) => (s.quantite_totale ? (100 * q) / s.quantite_totale : 0);
    return `<article class="carte-produit">Produit ${s.id_produit}
      <strong>${s.quantite_disponible}</strong>disponibles sur ${s.quantite_totale}
      <div class="jauge"><span class="libre" style="width:${part(s.quantite_disponible)}%"></span>
      <span class="reserve" style="width:${part(s.quantite_reservee)}%"></span></div>
      ${s.quantite_reservee} réservés</article>`;
  }).join("") || "<p>Aucun stock ici. Approvisionnez un magasin ci-dessous.</p>";
}

// Consultation
formulaire("#f-voir", async (f) => dessiner(await appel(`/stocks/${f.elements.type.value}/${lire(f, "id")}`)));

// Approvisionnement
formulaire("#f-appro", async (f) => {
  dessiner(await appel(`/stocks/magasins/${lire(f, "magasin")}/approvisionnement`,
    { id_produit: lire(f, "produit"), quantite: lire(f, "quantite") }));
  annoncer("Magasin approvisionné");
});