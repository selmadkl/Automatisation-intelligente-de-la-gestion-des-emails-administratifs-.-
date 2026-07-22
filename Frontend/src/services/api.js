export const fetchEmailsGroupe = (groupeId) => safeFetch(`${BASE}/recurrents/${groupeId}/emails`);
const BASE = "http://127.0.0.1:5000/api";

let authToken = null;
export const setAuthToken = (token) => { authToken = token; };
export const clearAuthToken = () => { authToken = null; };
export const isAuthenticated = () => authToken !== null;
const safeFetch = (url, options = {}) =>
  fetch(url, {
    ...options,
    headers: {
      ...options.headers,
      ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
    },
  })
    .then(r => {
      if (r.status === 401) {
        clearAuthToken();
        throw new Error("Session expirée");
      }
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    })
    .catch(err => {
      console.error("Erreur API:", url, err);
      return null;
    });
export const fetchAttachmentBlob = async (msgId, attId, nom) => {
  try {
    const res = await fetch(`${BASE}/attachments/view/${msgId}/${attId}/${nom}`, {
      headers: authToken ? { Authorization: `Bearer ${authToken}` } : {},
    });
    if (res.status === 401) { clearAuthToken(); throw new Error("Session expirée"); }
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const blob = await res.blob();
    return URL.createObjectURL(blob);
  } catch (err) {
    console.error("Erreur attachment view:", err);
    return null;
  }
};

export const telechargerAttachment = async (msgId, attId, nom) => {
  try {
    const res = await fetch(`${BASE}/attachments/download/${msgId}/${attId}/${nom}`, {
      headers: authToken ? { Authorization: `Bearer ${authToken}` } : {},
    });
    if (res.status === 401) { clearAuthToken(); throw new Error("Session expirée"); }
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = nom;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  } catch (err) {
    console.error("Erreur attachment download:", err);
  }
};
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

export const supprimerEmail = (message_id) =>
  safeFetch(`${BASE}/emails/${encodeURIComponent(message_id)}`, {
    method: "DELETE",
  });