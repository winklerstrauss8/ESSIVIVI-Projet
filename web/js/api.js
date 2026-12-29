// Adresse de l'API
const API = "http://127.0.0.1:8000/api/v1";

// Jeton de la session en cours
const jeton = () => sessionStorage.getItem("jeton");
const dansHtml = location.pathname.includes("/html/");
const surConnexion = location.pathname.endsWith("/connexion.html");

// Retourne à la page de connexion
function deconnecter() {
  sessionStorage.removeItem("jeton");
  location.replace(dansHtml ? "connexion.html" : "html/connexion.html");
}

// Les pages internes exigent une connexion
if (dansHtml && !surConnexion && !jeton()) deconnecter();

// Envoie la requête et gère les erreurs
async function appel(chemin, corps) {
  const options = { method: corps ? "POST" : "GET", headers: {} };
  if (corps) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(corps);
  }
  if (jeton()) options.headers.Authorization = `Bearer ${jeton()}`;
  const reponse = await fetch(API + chemin, options);
  const donnees = await reponse.json();
  // Jeton expiré : on se reconnecte
  if (reponse.status === 401 && jeton()) deconnecter();
  // Message lisible en cas de refus
  if (!reponse.ok) throw new Error(typeof donnees.detail === "string" ? donnees.detail : "Données invalides");
  return donnees;
}