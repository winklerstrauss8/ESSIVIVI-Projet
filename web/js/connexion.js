const login = document.querySelector("#f-login");
const verification = document.querySelector("#f-code");
const info = document.querySelector("#info");

// Ouvrir cette page termine l'ancienne session
sessionStorage.removeItem("jeton");

// Branche un formulaire et bloque le double envoi
function brancher(form, action) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const bouton = form.querySelector("button");
    bouton.disabled = true;
    info.textContent = "Patientez...";
    try { await action(); }
    catch (err) { info.textContent = err.message; }
    bouton.disabled = false;
  });
}

// Étape 1 : le serveur envoie le code
brancher(login, async () => {
  const reponse = await appel("/auth/login", {
    email: login.elements.email.value,
    password: login.elements.password.value,
  });
  info.textContent = reponse.message;
  login.hidden = true;
  verification.hidden = false;
});

// Étape 2 : le code donne le jeton
brancher(verification, async () => {
  const reponse = await appel("/auth/verify-otp", {
    email: login.elements.email.value,
    code: verification.elements.code.value,
  });
  sessionStorage.setItem("jeton", reponse.access_token);
  location.href = "stocks.html";
});