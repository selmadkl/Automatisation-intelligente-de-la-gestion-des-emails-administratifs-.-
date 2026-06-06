import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import Sidebar from "../components/Sidebar";
import { ArrowLeft, Search } from "lucide-react";
import {
  fetchExpediteurs,
  addExpediteur,
  updateExpediteur,
  deleteExpediteur,
} from "../services/api";
const PROFILS = ["Hiérarchie", "Enseignant", "Etudiant", "Externe"];

export default function ExpediteurPage() {
  const navigate = useNavigate();
  const [expediteurs, setExpediteurs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [erreur, setErreur] = useState("");
  const [succes, setSucces] = useState("");
  const [form, setForm] = useState({ adresse_email: "", nom: "", profil: "Externe" });
  const [editEmail, setEditEmail] = useState(null);
  const [editData, setEditData] = useState({ nom: "", profil: "" });
  const [search, setSearch] = useState("");
  const filtered = expediteurs.filter(exp =>
  (exp.adresse_email || "").toLowerCase().includes(search.toLowerCase()) ||
  (exp.nom || "").toLowerCase().includes(search.toLowerCase())
  );
  const charger = async () => {
    setLoading(true);
    const data = await fetchExpediteurs();
    setExpediteurs(data || []);
    setLoading(false);
  };

  useEffect(() => { charger(); }, []);

  const afficherSucces = (msg) => {
    setSucces(msg);
    setTimeout(() => setSucces(""), 3000);
  };

  const handleAjouter = async () => {
    setErreur("");
    if (!form.adresse_email.trim()) {
      setErreur("L'adresse email est obligatoire.");
      return;
    }
    const res = await addExpediteur(form);
    if (res && res.success) {
      setForm({ adresse_email: "", nom: "", profil: "Externe" });
      afficherSucces("Expéditeur ajouté avec succès.");
      charger();
    } else {
      setErreur(res?.error || "Erreur lors de l'ajout.");
    }
  };

  const handleSupprimer = async (adresse) => {
    if (!window.confirm(`Supprimer ${adresse} ?`)) return;
    await deleteExpediteur(adresse);
    afficherSucces("Expéditeur supprimé.");
    charger();
  };

  const handleEditer = (exp) => {
    setEditEmail(exp.adresse_email);
    setEditData({ nom: exp.nom || "", profil: exp.profil || "Externe" });
  };

  const handleSauvegarder = async (adresse) => {
    await updateExpediteur(adresse, editData);
    setEditEmail(null);
    afficherSucces("Expéditeur mis à jour.");
    charger();
  };

  return (
    <div className="flex min-h-screen bg-gray-50 dark:bg-gray-950 transition-colors duration-300">
      <Sidebar />

      <main className="ml-0 md:ml-16 lg:ml-56 mb-16 md:mb-0 flex-1 p-4 md:p-6 lg:p-8">

        {/* Header */}
        <div className="mb-6 flex items-center gap-4">
          <button
            onClick={() => navigate(-1)}
            className="p-2 rounded-xl border border-gray-200 dark:border-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-500 dark:text-gray-400 transition-colors"
          >
            <ArrowLeft size={16} />
          </button>
          <div>
            <h1 className="text-lg md:text-xl font-bold text-gray-800 dark:text-white tracking-tight">
              Gestion des expéditeurs
            </h1>
            <p className="text-sm text-gray-400 mt-0.5">
              Ajouter, modifier ou supprimer des expéditeurs connus
            </p>
          </div>
        </div>

        {/* Messages */}
        {succes && (
          <div className="mb-4 p-3 bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-400 rounded-lg text-sm">
            {succes}
          </div>
        )}
        {erreur && (
          <div className="mb-4 p-3 bg-red-100 dark:bg-red-900/30 text-red-800 dark:text-red-400 rounded-lg text-sm">
            {erreur}
          </div>
        )}
        <div className="relative mb-4">
         <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Rechercher par nom ou email..."
            className="w-full pl-9 pr-4 py-2.5 text-sm rounded-xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-900 text-gray-800 dark:text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-indigo-500 transition"
          />
        </div>
        {/* Formulaire ajout */}
        <div className="bg-white dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800 shadow-sm p-5 mb-6">
          <h2 className="text-sm font-bold text-gray-700 dark:text-gray-300 mb-4">
            Ajouter un expéditeur
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <input
              type="email"
              placeholder="Adresse email *"
              value={form.adresse_email}
              onChange={(e) => setForm({ ...form, adresse_email: e.target.value })}
              className="border border-gray-200 dark:border-gray-700 dark:bg-gray-800 dark:text-white rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
            />
            <input
              type="text"
              placeholder="Nom"
              value={form.nom}
              onChange={(e) => setForm({ ...form, nom: e.target.value })}
              className="border border-gray-200 dark:border-gray-700 dark:bg-gray-800 dark:text-white rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
            />
            <select
              value={form.profil}
              onChange={(e) => setForm({ ...form, profil: e.target.value })}
              className="border border-gray-200 dark:border-gray-700 dark:bg-gray-800 dark:text-white rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
            >
              {PROFILS.map((p) => <option key={p}>{p}</option>)}
            </select>
          </div>
          <button
            onClick={handleAjouter}
            className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold px-5 py-2 rounded-xl transition-colors"
          >
            Ajouter
          </button>
        </div>

        {/* Tableau */}
        <div className="bg-white dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800 shadow-sm overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 dark:bg-gray-800 text-gray-500 dark:text-gray-400 uppercase text-xs">
              <tr>
                <th className="px-4 py-3 text-left">Email</th>
                <th className="px-4 py-3 text-left">Nom</th>
                <th className="px-4 py-3 text-left">Profil</th>
                <th className="px-4 py-3 text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {loading ? (
                <tr>
                  <td colSpan={4} className="text-center py-10 text-gray-400 text-sm">
                    Chargement...
                  </td>
                </tr>
              ) : filtered.length === 0 ? (
                <tr>
                  <td colSpan={4} className="text-center py-10 text-gray-400 text-sm">
                    Aucun expéditeur enregistré.
                  </td>
                </tr>
              ) : (
                filtered.map((exp) => (
                  <tr key={exp.adresse_email} className="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors">
                    <td className="px-4 py-3 text-gray-700 dark:text-gray-300 text-xs">{exp.adresse_email}</td>
                    <td className="px-4 py-3">
                      {editEmail === exp.adresse_email ? (
                        <input
                          value={editData.nom}
                          onChange={(e) => setEditData({ ...editData, nom: e.target.value })}
                          className="border border-gray-300 dark:border-gray-700 dark:bg-gray-800 dark:text-white rounded-lg px-2 py-1 text-sm w-full"
                        />
                      ) : (
                        <span className="text-gray-700 dark:text-gray-300 text-xs">{exp.nom || "—"}</span>
                      )}
                    </td>
                    <td className="px-4 py-3">
                      {editEmail === exp.adresse_email ? (
                        <select
                          value={editData.profil}
                          onChange={(e) => setEditData({ ...editData, profil: e.target.value })}
                          className="border border-gray-300 dark:border-gray-700 dark:bg-gray-800 dark:text-white rounded-lg px-2 py-1 text-sm"
                        >
                          {PROFILS.map((p) => <option key={p}>{p}</option>)}
                        </select>
                      ) : (
                        <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                          exp.profil === "Hiérarchie" ? "bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400" :
                          exp.profil === "Enseignant" ? "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400"     :
                          exp.profil === "Etudiant"   ? "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400" :
                                                        "bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-400"
                        }`}>
                          {exp.profil}
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-center space-x-3">
                      {editEmail === exp.adresse_email ? (
                        <>
                          <button onClick={() => handleSauvegarder(exp.adresse_email)}
                            className="text-green-600 hover:text-green-800 text-xs font-semibold">
                            Sauvegarder
                          </button>
                          <button onClick={() => setEditEmail(null)}
                            className="text-gray-400 hover:text-gray-600 text-xs">
                            Annuler
                          </button>
                        </>
                      ) : (
                        <>
                          <button onClick={() => handleEditer(exp)}
                            className="text-indigo-600 hover:text-indigo-800 text-xs font-semibold">
                            Modifier
                          </button>
                          <button onClick={() => handleSupprimer(exp.adresse_email)}
                            className="text-red-500 hover:text-red-700 text-xs font-semibold">
                            Supprimer
                          </button>
                        </>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </main>
    </div>
  );
}