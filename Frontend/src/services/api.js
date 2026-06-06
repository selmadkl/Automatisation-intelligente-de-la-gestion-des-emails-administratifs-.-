const BASE = "http://127.0.0.1:5000/api";

const safeFetch = (url, options = {}) =>
  fetch(url, options)
    .then(r => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    })
    .catch(err => {
      console.error("Erreur API:", url, err);
      return null;
    });

export const fetchStats       = () => safeFetch(`${BASE}/stats`);
export const fetchEmails      = () => safeFetch(`${BASE}/emails`);
export const fetchEmail       = (id) => safeFetch(`${BASE}/emails/${id}`);
export const fetchRecurrents  = (jours = 30) => safeFetch(`${BASE}/recurrents?jours=${jours}`);
export const fetchExpediteurs = () => safeFetch(`${BASE}/expediteurs`);

export const addExpediteur = (data) =>
  safeFetch(`${BASE}/expediteurs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

export const updateExpediteur = (adresse, data) =>
  safeFetch(`${BASE}/expediteurs/${encodeURIComponent(adresse)}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

export const deleteExpediteur = (adresse) =>
  safeFetch(`${BASE}/expediteurs/${encodeURIComponent(adresse)}`, {
    method: "DELETE",
  });
  export const corrigerEmail = (message_id, data) =>
  safeFetch(`${BASE}/emails/${message_id}/correction`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  export async function supprimerEmail(message_id) {
  const res = await fetch(`http://127.0.0.1:5000/api/emails/${encodeURIComponent(message_id)}`, {
    method: "DELETE",
  });
  return res.json();
}