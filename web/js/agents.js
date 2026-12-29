const saisie = $("#f-agent");
let magasin;

// Liste les agents du magasin
async function lister() {
  const equipe = await agentsDe(magasin.id_magasin);
  $("#agents").innerHTML = equipe.map((a) =>
    `<tr><td>${echapper(a.nom)}</td><td>${echapper(a.email)}</td>
     <td>${a.doit_changer_mot_de_passe ? "Provisoire" : "Personnel"}</td></tr>`
  ).join("") || "<tr><td colspan='3'>Aucun agent.</td></tr>";
}

// Création d'un agent
formulaire("#f-agent", async () => {
  if (!magasin) return;
  const email = saisie.elements.email.value;
  const password = saisie.elements.password.value;
  await appel("/agents", { nom: saisie.elements.nom.value, email, password });
  // Reste affiché pour être transmis à l'agent
  $("#identifiants").textContent = `À transmettre à l'agent : ${email} / ${password}`;
  saisie.reset();
  annoncer("Agent créé");
  await lister();
});

// Chargement initial
(async () => {
  magasin = await monMagasin();
  await lister();
})().catch((e) => annoncer(e.message, true));