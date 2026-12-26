// Carte centrée sur Lomé
const plan = L.map("plan").setView([6.1375, 1.2123], 13);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { attribution: "© OpenStreetMap" }).addTo(plan);
const marqueurs = {};

// Place ou déplace un agent
async function situer(id) {
  const p = await appel(`/gps/agents/${id}/position`);
  const lieu = [p.latitude, p.longitude];
  if (marqueurs[id]) return marqueurs[id].setLatLng(lieu);
  marqueurs[id] = L.circleMarker(lieu, { radius: 10, color: "#0f4c3a", fillOpacity: 0.8 })
    .addTo(plan).bindTooltip(`Agent ${id}`, { permanent: true });
  plan.setView(lieu, 14);
  // Mémorise les agents suivis
  sessionStorage.setItem("agents", JSON.stringify(Object.keys(marqueurs)));
}

formulaire("#f-suivre", (f) => situer(lire(f, "agent")));
// Reprend le suivi précédent
JSON.parse(sessionStorage.getItem("agents") || "[]").forEach((id) => situer(id).catch(() => {}));
// Actualisation toutes les 5 secondes
setInterval(() => Object.keys(marqueurs).forEach((id) => situer(id).catch(() => {})), 5000);