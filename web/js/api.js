// Adresse de l'API
const API = "http://127.0.0.1:8000";

// Envoie la requête et gère les erreurs
async function appel(chemin, corps) {
  const options = corps
    ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corps) }
    : {};
  const reponse = await fetch(API + chemin, options);
  const donnees = await reponse.json();
  // Message lisible en cas de refus
  if (!reponse.ok) throw new Error(typeof donnees.detail === "string" ? donnees.detail : "Données invalides");
  return donnees;
}