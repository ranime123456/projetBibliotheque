"""
ui/admin_window.py — Interface Administrateur BookMind
4 onglets : Dashboard | Livres | Utilisateurs | Emprunts
"""
import customtkinter as ctk
from tkinter import messagebox
import database as db
from theme import *


# ─────────────────────────────────────────────────────────────
# Helpers visuels inline (pas de widgets.py separé)
# ─────────────────────────────────────────────────────────────
def _header(parent, titre, sous=""):
    bar = ctk.CTkFrame(parent, fg_color=BLANC, corner_radius=0, height=70)
    bar.pack(fill="x")
    bar.pack_propagate(False)
    accent = ctk.CTkFrame(bar, fg_color=VIOLET, width=5, corner_radius=0)
    accent.pack(side="left", fill="y")
    txt = ctk.CTkFrame(bar, fg_color="transparent")
    txt.pack(side="left", padx=20, pady=10)
    ctk.CTkLabel(txt, text=titre, font=font(20, "bold"), text_color=GRIS_TEXTE).pack(anchor="w")
    if sous:
        ctk.CTkLabel(txt, text=sous, font=font(12), text_color=GRIS_SOUS).pack(anchor="w")
    return bar

def _row_header(parent, cols, widths):
    h = ctk.CTkFrame(parent, fg_color=VIOLET_CLAIR, corner_radius=8, height=36)
    h.pack(fill="x", pady=(0, 4))
    h.pack_propagate(False)
    for c, w in zip(cols, widths):
        ctk.CTkLabel(h, text=c, font=font(11, "bold"), text_color=VIOLET,
                     width=w, anchor="w").pack(side="left", padx=(8, 0))

def _badge(parent, texte, fg, tc):
    ctk.CTkLabel(parent, text=texte, font=font(11, "bold"),
                 fg_color=fg, text_color=tc,
                 corner_radius=6, padx=8, pady=3).pack(side="left", padx=6)


# ─────────────────────────────────────────────────────────────
class AdminWindow(ctk.CTk):
    def __init__(self, user, on_logout):
        super().__init__()
        self.user = user
        self.on_logout = on_logout
        self.title("BookMind — Administration")
        self.geometry("1300x790")
        self.minsize(1100, 650)
        self.configure(fg_color=GRIS_FOND)
        self._build()
        self._show("dashboard")

    # ══════════════════════════════════════════════════════════
    # LAYOUT GLOBAL
    # ══════════════════════════════════════════════════════════
    def _build(self):
        # Sidebar
        self._sb = ctk.CTkFrame(self, fg_color=VIOLET, width=220, corner_radius=0)
        self._sb.pack(side="left", fill="y")
        self._sb.pack_propagate(False)

        # Zone contenu
        self._zone = ctk.CTkFrame(self, fg_color=GRIS_FOND, corner_radius=0)
        self._zone.pack(side="left", fill="both", expand=True)

        self._build_sidebar()
        self._init_frames()

    def _build_sidebar(self):
        s = self._sb
        ctk.CTkLabel(s, text="BookMind", font=font(24, "bold"),
                     text_color=BLANC).pack(pady=(28, 2), padx=20)
        ctk.CTkLabel(s, text="Administration", font=font(11),
                     text_color="#C4B5FD").pack()
        ctk.CTkFrame(s, height=1, fg_color="#6D28D9").pack(fill="x", padx=16, pady=14)

        self._nbts = {}
        for key, lbl in [
            ("dashboard",    "  Tableau de bord"),
            ("livres",       "  Gestion des livres"),
            ("utilisateurs", "  Utilisateurs"),
            ("emprunts",     "  Tous les emprunts"),
        ]:
            b = ctk.CTkButton(s, text=lbl, anchor="w", font=font(13), height=44,
                               corner_radius=10, fg_color="transparent",
                               hover_color="#6D28D9", text_color=BLANC,
                               command=lambda k=key: self._show(k))
            b.pack(fill="x", padx=10, pady=2)
            self._nbts[key] = b

        ctk.CTkFrame(s, height=1, fg_color="#6D28D9").pack(fill="x", padx=16, pady=(16, 8))
        ctk.CTkLabel(s, text=f"{self.user['prenom']} {self.user['nom']}",
                     font=font(12, "bold"), text_color=BLANC).pack(padx=16, anchor="w")
        ctk.CTkLabel(s, text="Administrateur", font=font(11),
                     text_color="#C4B5FD").pack(padx=16, anchor="w")
        ctk.CTkButton(s, text="Deconnexion", height=36, font=font(12),
                      fg_color="#5B21B6", hover_color="#4C1D95",
                      text_color=BLANC, corner_radius=8,
                      command=self._logout
                      ).pack(fill="x", padx=16, pady=16, side="bottom")

    def _init_frames(self):
        self._frames = {}
        for key in ("dashboard", "livres", "utilisateurs", "emprunts"):
            f = ctk.CTkFrame(self._zone, fg_color=GRIS_FOND, corner_radius=0)
            f.place(relx=0, rely=0, relwidth=1, relheight=1)
            self._frames[key] = f
        self._setup_dashboard()
        self._setup_livres()
        self._setup_utilisateurs()
        self._setup_emprunts()

    def _show(self, key):
        for k, b in self._nbts.items():
            b.configure(fg_color="#5B21B6" if k == key else "transparent",
                        font=font(13, "bold") if k == key else font(13))
        self._frames[key].tkraise()
        getattr(self, f"_load_{key}")()

    def _logout(self):
        self.destroy()
        self.on_logout()

    # ══════════════════════════════════════════════════════════
    # DASHBOARD
    # ══════════════════════════════════════════════════════════
    def _setup_dashboard(self):
        f = self._frames["dashboard"]
        _header(f, "Tableau de bord", "Vue d'ensemble de la bibliotheque")
        self._db_body = ctk.CTkScrollableFrame(f, fg_color=GRIS_FOND, corner_radius=0)
        self._db_body.pack(fill="both", expand=True, padx=20, pady=20)

    def _load_dashboard(self):
        for w in self._db_body.winfo_children():
            w.destroy()
        s = db.get_stats()

        # 4 cartes stats
        row = ctk.CTkFrame(self._db_body, fg_color="transparent")
        row.pack(fill="x", pady=(0, 24))
        for i in range(4):
            row.columnconfigure(i, weight=1)
        for i, (lbl, val, col) in enumerate([
            ("Total livres",    s["total_livres"],    VIOLET),
            ("Utilisateurs",    s["total_users"],     CYAN),
            ("Emprunts actifs", s["emprunts_actifs"], WARN),
            ("Livres dispos",   s["livres_dispo"],    SUCCES),
        ]):
            card = ctk.CTkFrame(row, fg_color=BLANC, corner_radius=14,
                                border_width=1, border_color=GRIS_BORD)
            card.grid(row=0, column=i, padx=8, sticky="ew")
            ctk.CTkLabel(card, text=str(val), font=font(32, "bold"),
                         text_color=col).pack(pady=(18, 2))
            ctk.CTkLabel(card, text=lbl, font=font(12),
                         text_color=GRIS_SOUS).pack(pady=(0, 18))

        ctk.CTkLabel(self._db_body, text="Derniers emprunts",
                     font=font(16, "bold"), text_color=GRIS_TEXTE).pack(anchor="w", pady=(0, 8))
        self._draw_emprunts_table(self._db_body, db.get_tous_emprunts()[:10])

    # ══════════════════════════════════════════════════════════
    # LIVRES
    # ══════════════════════════════════════════════════════════
    def _setup_livres(self):
        f = self._frames["livres"]
        h = _header(f, "Gestion des livres", "Ajouter, modifier ou supprimer des livres")
        ctk.CTkButton(h, text="+ Ajouter un livre", width=150, height=38,
                      font=font(13, "bold"), fg_color=VIOLET,
                      hover_color=VIOLET_FONCE, corner_radius=8,
                      command=lambda: self._form_livre(None)
                      ).pack(side="right", padx=20, pady=16)

        bar = ctk.CTkFrame(f, fg_color=BLANC, corner_radius=0, height=52)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        ctk.CTkLabel(bar, text="Recherche :", font=font(12),
                     text_color=GRIS_SOUS).pack(side="left", padx=(20, 8), pady=14)
        self._sv_livres = ctk.StringVar()
        self._sv_livres.trace_add("write", lambda *a: self._load_livres())
        ctk.CTkEntry(bar, textvariable=self._sv_livres, width=340, height=36,
                     placeholder_text="Titre, auteur, categorie, ID...",
                     font=font(13), fg_color=GRIS_FOND, border_color=GRIS_BORD,
                     text_color=GRIS_TEXTE, corner_radius=8).pack(side="left", padx=4)

        self._sc_livres = ctk.CTkScrollableFrame(f, fg_color=GRIS_FOND, corner_radius=0)
        self._sc_livres.pack(fill="both", expand=True, padx=16, pady=12)

    def _load_livres(self, *_):
        for w in self._sc_livres.winfo_children():
            w.destroy()
        terme = self._sv_livres.get().strip()
        livres = db.rechercher_livres(terme) if terme else db.get_tous_les_livres()

        cols   = ["ID", "Titre", "Auteur", "Categorie", "Annee", "Dispo", "Statut", "Actions"]
        widths = [45, 210, 155, 125, 60, 70, 105, 170]
        _row_header(self._sc_livres, cols, widths)

        if not livres:
            ctk.CTkLabel(self._sc_livres, text="Aucun livre.",
                         font=font(13), text_color=GRIS_SOUS).pack(pady=20)
            return

        for i, l in enumerate(livres):
            bg = BLANC if i % 2 == 0 else GRIS_LIGNE2
            row = ctk.CTkFrame(self._sc_livres, fg_color=bg, corner_radius=6, height=42)
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)

            dispo = l["quantite_disponible"] > 0
            for txt, w in [
                (str(l["id_livre"]),                                    45),
                (l["titre"][:28],                                      210),
                (l["auteur"][:20],                                     155),
                (l["categorie"],                                       125),
                (str(l["annee_publication"]),                           60),
                (f"{l['quantite_disponible']}/{l['quantite_totale']}",  70),
            ]:
                ctk.CTkLabel(row, text=txt, font=font(12), text_color=GRIS_TEXTE,
                             width=w, anchor="w").pack(side="left", padx=(8, 0))

            sc, fc = (SUCCES, "#D1FAE5") if dispo else (DANGER, "#FEE2E2")
            _badge(row, l["statut"], fc, sc)

            bf = ctk.CTkFrame(row, fg_color="transparent")
            bf.pack(side="left", padx=2)
            ctk.CTkButton(bf, text="Modifier", width=70, height=28, font=font(11),
                          fg_color=VIOLET_CLAIR, hover_color=VIOLET, text_color=VIOLET,
                          corner_radius=6,
                          command=lambda lv=l: self._form_livre(lv)).pack(side="left", padx=2)
            ctk.CTkButton(bf, text="Supprimer", width=75, height=28, font=font(11),
                          fg_color="#FEE2E2", hover_color=DANGER, text_color=DANGER,
                          corner_radius=6,
                          command=lambda lv=l: self._del_livre(lv)).pack(side="left", padx=2)

    def _form_livre(self, livre=None):
        CATS = ["Roman","Science-Fiction","Fantasy","Romance","Poesie",
                "Informatique","Histoire","Science","Philosophie","Autre"]
        d = ctk.CTkToplevel(self)
        d.title("Ajouter un livre" if not livre else "Modifier le livre")
        d.geometry("460x510")
        d.resizable(False, False)
        d.configure(fg_color=BLANC)
        d.grab_set(); d.lift(); d.focus_force()

        ctk.CTkLabel(d, text="Ajouter un livre" if not livre else "Modifier le livre",
                     font=font(18, "bold"), text_color=VIOLET).pack(padx=28, pady=(24,8), anchor="w")

        form = ctk.CTkFrame(d, fg_color="transparent")
        form.pack(fill="both", padx=28)
        form.columnconfigure(0, weight=1)
        ch = {}

        def field(lbl, key, val="", r=0):
            ctk.CTkLabel(form, text=lbl, font=font(12, "bold"),
                         text_color=GRIS_TEXTE).grid(row=r*2, column=0, sticky="w", pady=(10,0))
            e = ctk.CTkEntry(form, height=38, corner_radius=8, font=font(13),
                              fg_color=GRIS_FOND, border_color=GRIS_BORD, text_color=GRIS_TEXTE)
            e.insert(0, str(val) if val else "")
            e.grid(row=r*2+1, column=0, sticky="ew")
            ch[key] = e

        def menu(lbl, key, opts, val, r=0):
            ctk.CTkLabel(form, text=lbl, font=font(12, "bold"),
                         text_color=GRIS_TEXTE).grid(row=r*2, column=0, sticky="w", pady=(10,0))
            var = ctk.StringVar(value=val)
            ctk.CTkOptionMenu(form, values=opts, variable=var, fg_color=GRIS_FOND,
                               button_color=VIOLET, font=font(13), height=38
                               ).grid(row=r*2+1, column=0, sticky="ew")
            ch[key] = var

        field("Titre *",   "titre",  livre["titre"]             if livre else "", r=0)
        field("Auteur *",  "auteur", livre["auteur"]            if livre else "", r=1)
        menu("Categorie",  "cat",    CATS, livre["categorie"]   if livre else CATS[0], r=2)
        field("Annee",     "annee",  livre["annee_publication"] if livre else "", r=3)
        field("Quantite",  "qte",    livre["quantite_totale"]   if livre else "1", r=4)

        def save():
            titre  = ch["titre"].get().strip()
            auteur = ch["auteur"].get().strip()
            if not titre or not auteur:
                messagebox.showerror("Erreur", "Titre et auteur obligatoires."); return
            try:
                annee = int(ch["annee"].get()) if ch["annee"].get().strip() else 0
                qte   = int(ch["qte"].get())   if ch["qte"].get().strip()   else 1
            except ValueError:
                messagebox.showerror("Erreur", "Annee et quantite = nombres."); return
            if not livre:
                db.ajouter_livre(titre, auteur, ch["cat"].get(), annee, qte)
                messagebox.showinfo("OK", f"'{titre}' ajoute !")
            else:
                db.modifier_livre(livre["id_livre"], titre, auteur, ch["cat"].get(), annee, qte)
                messagebox.showinfo("OK", f"'{titre}' modifie !")
            d.destroy(); self._load_livres()

        bf = ctk.CTkFrame(d, fg_color="transparent")
        bf.pack(fill="x", padx=28, pady=16)
        ctk.CTkButton(bf, text="Enregistrer", width=200, height=40, font=font(13, "bold"),
                      fg_color=VIOLET, hover_color=VIOLET_FONCE, corner_radius=8,
                      command=save).pack(side="left", padx=(0,8))
        ctk.CTkButton(bf, text="Annuler", width=120, height=40, font=font(13),
                      fg_color=GRIS_FOND, hover_color=VIOLET_CLAIR,
                      text_color=VIOLET, border_width=1, border_color=VIOLET,
                      corner_radius=8, command=d.destroy).pack(side="left")

    def _del_livre(self, l):
        if messagebox.askyesno("Confirmer", f"Supprimer '{l['titre']}' ?"):
            db.supprimer_livre(l["id_livre"]); self._load_livres()

    # ══════════════════════════════════════════════════════════
    # UTILISATEURS
    # ══════════════════════════════════════════════════════════
    def _setup_utilisateurs(self):
        f = self._frames["utilisateurs"]
        h = _header(f, "Gestion des utilisateurs", "Ajouter, modifier ou supprimer des comptes")
        ctk.CTkButton(h, text="+ Ajouter un utilisateur", width=180, height=38,
                      font=font(13, "bold"), fg_color=VIOLET,
                      hover_color=VIOLET_FONCE, corner_radius=8,
                      command=lambda: self._form_user(None)
                      ).pack(side="right", padx=20, pady=16)
        self._sc_users = ctk.CTkScrollableFrame(f, fg_color=GRIS_FOND, corner_radius=0)
        self._sc_users.pack(fill="both", expand=True, padx=16, pady=12)

    def _load_utilisateurs(self):
        for w in self._sc_users.winfo_children():
            w.destroy()
        users = db.get_tous_utilisateurs()

        cols   = ["ID", "Nom", "Prenom", "Email", "Role", "Actions"]
        widths = [50, 160, 160, 280, 90, 200]
        _row_header(self._sc_users, cols, widths)

        if not users:
            ctk.CTkLabel(self._sc_users, text="Aucun utilisateur.",
                         font=font(13), text_color=GRIS_SOUS).pack(pady=20)
            return

        for i, u in enumerate(users):
            bg = BLANC if i % 2 == 0 else GRIS_LIGNE2
            row = ctk.CTkFrame(self._sc_users, fg_color=bg, corner_radius=6, height=44)
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)

            for txt, w in [
                (str(u["id"]), 50),
                (u["nom"],    160),
                (u["prenom"], 160),
                (u["email"],  280),
            ]:
                ctk.CTkLabel(row, text=txt, font=font(12), text_color=GRIS_TEXTE,
                             width=w, anchor="w").pack(side="left", padx=(8, 0))

            rc, fc = (VIOLET, VIOLET_CLAIR) if u["role"] == "admin" else (CYAN_FONCE, CYAN_CLAIR)
            _badge(row, u["role"], fc, rc)

            bf = ctk.CTkFrame(row, fg_color="transparent")
            bf.pack(side="left", padx=4)
            ctk.CTkButton(bf, text="Modifier", width=70, height=28, font=font(11),
                          fg_color=VIOLET_CLAIR, hover_color=VIOLET, text_color=VIOLET,
                          corner_radius=6,
                          command=lambda usr=u: self._form_user(usr)).pack(side="left", padx=2)
            if u["role"] != "admin":
                ctk.CTkButton(bf, text="Supprimer", width=75, height=28, font=font(11),
                              fg_color="#FEE2E2", hover_color=DANGER, text_color=DANGER,
                              corner_radius=6,
                              command=lambda uid=u["id"], n=u["nom"]: self._del_user(uid, n)
                              ).pack(side="left", padx=2)

    def _form_user(self, user=None):
        """Formulaire ajouter / modifier un utilisateur"""
        d = ctk.CTkToplevel(self)
        d.title("Ajouter un utilisateur" if not user else "Modifier l'utilisateur")
        d.geometry("440x460")
        d.resizable(False, False)
        d.configure(fg_color=BLANC)
        d.grab_set(); d.lift(); d.focus_force()

        ctk.CTkLabel(d,
                     text="Ajouter un utilisateur" if not user else "Modifier l'utilisateur",
                     font=font(18, "bold"), text_color=VIOLET
                     ).pack(padx=28, pady=(24, 8), anchor="w")

        form = ctk.CTkFrame(d, fg_color="transparent")
        form.pack(fill="both", padx=28)
        form.columnconfigure(0, weight=1)
        ch = {}

        def field(lbl, key, val="", show="", r=0):
            ctk.CTkLabel(form, text=lbl, font=font(12, "bold"),
                         text_color=GRIS_TEXTE).grid(row=r*2, column=0, sticky="w", pady=(10,0))
            e = ctk.CTkEntry(form, height=38, corner_radius=8, font=font(13),
                              fg_color=GRIS_FOND, border_color=GRIS_BORD,
                              text_color=GRIS_TEXTE, show=show)
            e.insert(0, str(val) if val else "")
            e.grid(row=r*2+1, column=0, sticky="ew")
            ch[key] = e

        def menu(lbl, key, opts, val, r=0):
            ctk.CTkLabel(form, text=lbl, font=font(12, "bold"),
                         text_color=GRIS_TEXTE).grid(row=r*2, column=0, sticky="w", pady=(10,0))
            var = ctk.StringVar(value=val)
            ctk.CTkOptionMenu(form, values=opts, variable=var, fg_color=GRIS_FOND,
                               button_color=VIOLET, font=font(13), height=38
                               ).grid(row=r*2+1, column=0, sticky="ew")
            ch[key] = var

        field("Nom *",    "nom",    user["nom"]    if user else "", r=0)
        field("Prenom *", "prenom", user["prenom"] if user else "", r=1)
        field("Email *",  "email",  user["email"]  if user else "", r=2)
        hint = "Laisser vide pour garder le mot de passe actuel" if user else "Min. 4 caracteres"
        field(f"Mot de passe  ({hint})", "pwd", "", show="•", r=3)
        menu("Role", "role", ["user", "admin"], user["role"] if user else "user", r=4)

        def save():
            nom    = ch["nom"].get().strip()
            prenom = ch["prenom"].get().strip()
            email  = ch["email"].get().strip()
            pwd    = ch["pwd"].get()
            role   = ch["role"].get()

            if not nom or not prenom or not email:
                messagebox.showerror("Erreur", "Nom, prenom et email obligatoires."); return

            if not user:
                # Ajout
                if len(pwd) < 4:
                    messagebox.showerror("Erreur", "Mot de passe min. 4 caracteres."); return
                ok, msg = db.inscrire_utilisateur(nom, prenom, email, pwd)
                if ok:
                    db.changer_role(db.connecter_utilisateur(email, pwd)["id"], role)
                    messagebox.showinfo("OK", f"Utilisateur '{prenom} {nom}' ajoute !")
                else:
                    messagebox.showerror("Erreur", msg); return
            else:
                # Modification
                db.modifier_utilisateur(user["id"], nom, prenom, email, pwd or None, role)
                messagebox.showinfo("OK", f"Utilisateur '{prenom} {nom}' modifie !")

            d.destroy(); self._load_utilisateurs()

        bf = ctk.CTkFrame(d, fg_color="transparent")
        bf.pack(fill="x", padx=28, pady=16)
        ctk.CTkButton(bf, text="Enregistrer", width=200, height=40, font=font(13, "bold"),
                      fg_color=VIOLET, hover_color=VIOLET_FONCE, corner_radius=8,
                      command=save).pack(side="left", padx=(0, 8))
        ctk.CTkButton(bf, text="Annuler", width=120, height=40, font=font(13),
                      fg_color=GRIS_FOND, hover_color=VIOLET_CLAIR,
                      text_color=VIOLET, border_width=1, border_color=VIOLET,
                      corner_radius=8, command=d.destroy).pack(side="left")

    def _del_user(self, uid, nom):
        if messagebox.askyesno("Confirmer", f"Supprimer le compte de {nom} ?"):
            db.supprimer_utilisateur(uid); self._load_utilisateurs()

    # ══════════════════════════════════════════════════════════
    # EMPRUNTS
    # ══════════════════════════════════════════════════════════
    def _setup_emprunts(self):
        f = self._frames["emprunts"]
        _header(f, "Tous les emprunts", "Historique complet")
        self._sc_emp = ctk.CTkScrollableFrame(f, fg_color=GRIS_FOND, corner_radius=0)
        self._sc_emp.pack(fill="both", expand=True, padx=16, pady=12)

    def _load_emprunts(self):
        for w in self._sc_emp.winfo_children():
            w.destroy()
        self._draw_emprunts_table(self._sc_emp, db.get_tous_emprunts())

    def _draw_emprunts_table(self, parent, emprunts):
        cols   = ["ID", "Utilisateur", "Livre", "Auteur", "Emprunt", "Retour", "Statut"]
        widths = [45, 170, 200, 140, 100, 100, 105]
        _row_header(parent, cols, widths)
        if not emprunts:
            ctk.CTkLabel(parent, text="Aucun emprunt.",
                         font=font(13), text_color=GRIS_SOUS).pack(pady=16)
            return
        for i, e in enumerate(emprunts):
            bg = BLANC if i % 2 == 0 else GRIS_LIGNE2
            row = ctk.CTkFrame(parent, fg_color=bg, corner_radius=6, height=38)
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)
            sc, fc = {"en_cours": (WARN, "#FEF3C7"), "retourne": (SUCCES, "#D1FAE5")}.get(
                e["statut"], (GRIS_SOUS, GRIS_FOND))
            for txt, w in [
                (str(e["id"]),             45),
                (e["utilisateur"][:22],   170),
                (e["titre"][:26],         200),
                (e["auteur"][:18],        140),
                (e["date_emprunt"],       100),
                (e["date_retour"] or "-", 100),
            ]:
                ctk.CTkLabel(row, text=txt, font=font(11), text_color=GRIS_TEXTE,
                             width=w, anchor="w").pack(side="left", padx=(8, 0))
            _badge(row, e["statut"], fc, sc)
