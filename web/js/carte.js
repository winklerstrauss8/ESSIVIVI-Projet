// Carte centrée sur Lomé
const plan = L.map("plan").setView([6.1375, 1.2123], 13);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { attribution: "© OpenStreetMap" }).addTo(plan);
const marqueurs = {};
let agents = {};

// Place ou déplace un agent
async function situer(id) {
  const p = await appel(`/gps/agents/${id}/position`);
  const lieu = [p.latitude, p.longitude];
  if (marqueurs[id]) return marqueurs[id].setLatLng(lieu);
  marqueurs[id] = L.circleMarker(lieu, { radius: 10, color: "#0f4c3a", fillOpacity: 0.8 })
    .addTo(plan).bindTooltip(echapper(agents[id] || "Agent"), { permanent: true });
  plan.setView(lieu, 14);
  // Mémorise les agents suivis
  sessionStorage.setItem("suivis", JSON.stringify(Object.keys(marqueurs)));
}

formulaire("#f-suivre", (f) => situer(f.elements.agent.value));

// Actualisation toutes les 5 secondes
setInterval(() => Object.keys(marqueurs).forEach((id) => situer(id).catch(() => {})), 5000);

// Chargement initial et reprise du suivi
(async () => {
  const magasin = await monMagasin();
  const equipe = await agentsDe(magasin.id_magasin);
  agents = noms(equipe, "user_id", "nom");
  remplir($("#f-suivre").elements.agent, equipe, "user_id", "nom");
  JSON.parse(sessionStorage.getItem("suivis") || "[]")
    .forEach((id) => situer(id).catch(() => {}));
})().catch((e) => annoncer(e.message, true));