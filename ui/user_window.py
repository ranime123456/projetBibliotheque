"""
ui/user_window.py — Interface Utilisateur BookMind
3 onglets : Catalogue | Mes emprunts | Chatbot IA
"""
import customtkinter as ctk
import threading
from tkinter import messagebox
import database as db
import chatbot
from theme import *


def _header(parent, titre, sous=""):
    bar = ctk.CTkFrame(parent, fg_color=BLANC, corner_radius=0, height=70)
    bar.pack(fill="x")
    bar.pack_propagate(False)
    ctk.CTkFrame(bar, fg_color=VIOLET, width=5, corner_radius=0).pack(side="left", fill="y")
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


class UserWindow(ctk.CTk):
    def __init__(self, user, on_logout):
        super().__init__()
        self.user = user
        self.on_logout = on_logout
        self.title(f"BookMind — {user['prenom']} {user['nom']}")
        self.geometry("1220x760")
        self.minsize(1000, 620)
        self.configure(fg_color=GRIS_FOND)
        self._build()
        self._show("catalogue")

    # ══════════════════════════════════════════════════════════
    # LAYOUT
    # ══════════════════════════════════════════════════════════
    def _build(self):
        self._sb = ctk.CTkFrame(self, fg_color=VIOLET, width=220, corner_radius=0)
        self._sb.pack(side="left", fill="y")
        self._sb.pack_propagate(False)

        self._zone = ctk.CTkFrame(self, fg_color=GRIS_FOND, corner_radius=0)
        self._zone.pack(side="left", fill="both", expand=True)

        self._build_sidebar()

        self._frames = {}
        for key in ("catalogue", "emprunts", "chatbot"):
            f = ctk.CTkFrame(self._zone, fg_color=GRIS_FOND, corner_radius=0)
            f.place(relx=0, rely=0, relwidth=1, relheight=1)
            self._frames[key] = f

        self._setup_catalogue()
        self._setup_emprunts()
        self._setup_chatbot()

    def _build_sidebar(self):
        s = self._sb
        ctk.CTkLabel(s, text="BookMind", font=font(24, "bold"),
                     text_color=BLANC).pack(pady=(28, 2), padx=20)
        ctk.CTkLabel(s, text="Espace Lecteur", font=font(11),
                     text_color="#C4B5FD").pack()
        ctk.CTkFrame(s, height=1, fg_color="#6D28D9").pack(fill="x", padx=16, pady=14)

        self._nbts = {}
        for key, lbl in [
            ("catalogue", "  Catalogue"),
            ("emprunts",  "  Mes emprunts"),
            ("chatbot",   "  Assistant IA"),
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
        ctk.CTkLabel(s, text=self.user["email"], font=font(10),
                     text_color="#C4B5FD").pack(padx=16, anchor="w")
        ctk.CTkButton(s, text="Deconnexion", height=36, font=font(12),
                      fg_color="#5B21B6", hover_color="#4C1D95",
                      text_color=BLANC, corner_radius=8,
                      command=self._logout
                      ).pack(fill="x", padx=16, pady=16, side="bottom")

    def _show(self, key):
        for k, b in self._nbts.items():
            b.configure(fg_color="#5B21B6" if k == key else "transparent",
                        font=font(13, "bold") if k == key else font(13))
        self._frames[key].tkraise()
        if key == "catalogue": self._load_catalogue()
        if key == "emprunts":  self._load_emprunts()

    def _logout(self):
        self.destroy()
        self.on_logout()

    # ══════════════════════════════════════════════════════════
    # CATALOGUE
    # ══════════════════════════════════════════════════════════
    def _setup_catalogue(self):
        f = self._frames["catalogue"]
        _header(f, "Catalogue", "Parcourez et empruntez des livres")
        bar = ctk.CTkFrame(f, fg_color=BLANC, corner_radius=0, height=52)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        ctk.CTkLabel(bar, text="Recherche :", font=font(12),
                     text_color=GRIS_SOUS).pack(side="left", padx=(20, 8), pady=14)
        self._sv_cat = ctk.StringVar()
        self._sv_cat.trace_add("write", lambda *a: self._load_catalogue())
        ctk.CTkEntry(bar, textvariable=self._sv_cat, width=340, height=36,
                     placeholder_text="Titre, auteur, categorie...",
                     font=font(13), fg_color=GRIS_FOND, border_color=GRIS_BORD,
                     text_color=GRIS_TEXTE, corner_radius=8).pack(side="left", padx=4)
        self._sc_cat = ctk.CTkScrollableFrame(f, fg_color=GRIS_FOND, corner_radius=0)
        self._sc_cat.pack(fill="both", expand=True, padx=16, pady=12)

    def _load_catalogue(self, *_):
        for w in self._sc_cat.winfo_children():
            w.destroy()
        terme = self._sv_cat.get().strip()
        livres = db.rechercher_livres(terme) if terme else db.get_tous_les_livres()

        cols   = ["ID", "Titre", "Auteur", "Categorie", "Annee", "Disponibles", "Statut", "Action"]
        widths = [45, 215, 165, 120, 60, 95, 105, 110]
        _row_header(self._sc_cat, cols, widths)

        if not livres:
            ctk.CTkLabel(self._sc_cat, text="Aucun livre trouve.",
                         font=font(13), text_color=GRIS_SOUS).pack(pady=20)
            return

        for i, l in enumerate(livres):
            bg = BLANC if i % 2 == 0 else GRIS_LIGNE2
            row = ctk.CTkFrame(self._sc_cat, fg_color=bg, corner_radius=6, height=42)
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)
            dispo = l["quantite_disponible"] > 0
            sc, fc = (SUCCES, "#D1FAE5") if dispo else (DANGER, "#FEE2E2")
            for txt, w in [
                (str(l["id_livre"]),                45),
                (l["titre"][:28],                  215),
                (l["auteur"][:22],                 165),
                (l["categorie"],                   120),
                (str(l["annee_publication"]),        60),
                (f"{l['quantite_disponible']} ex.", 95),
            ]:
                ctk.CTkLabel(row, text=txt, font=font(12), text_color=GRIS_TEXTE,
                             width=w, anchor="w").pack(side="left", padx=(8, 0))
            _badge(row, "Disponible" if dispo else "Indispo", fc, sc)
            if dispo:
                ctk.CTkButton(row, text="Emprunter", width=90, height=28,
                              font=font(11, "bold"), fg_color=CYAN_CLAIR,
                              hover_color=CYAN, text_color=CYAN_FONCE, corner_radius=7,
                              command=lambda lv=l: self._emprunter(lv)
                              ).pack(side="left", padx=4)

    def _emprunter(self, livre):
        ok, msg = db.emprunter_livre(self.user["id"], livre["id_livre"])
        if ok:
            messagebox.showinfo("Succes", msg); self._load_catalogue()
        else:
            messagebox.showerror("Erreur", msg)

    # ══════════════════════════════════════════════════════════
    # MES EMPRUNTS
    # ══════════════════════════════════════════════════════════
    def _setup_emprunts(self):
        f = self._frames["emprunts"]
        _header(f, "Mes emprunts", "Historique de vos livres empruntes")
        self._sc_emp = ctk.CTkScrollableFrame(f, fg_color=GRIS_FOND, corner_radius=0)
        self._sc_emp.pack(fill="both", expand=True, padx=16, pady=12)

    def _load_emprunts(self):
        for w in self._sc_emp.winfo_children():
            w.destroy()
        emprunts = db.get_emprunts_utilisateur(self.user["id"])

        cols   = ["ID", "Titre", "Auteur", "Date emprunt", "Date retour", "Statut", "Action"]
        widths = [50, 260, 180, 120, 120, 105, 110]
        _row_header(self._sc_emp, cols, widths)

        if not emprunts:
            ctk.CTkLabel(self._sc_emp,
                         text="Vous n'avez pas encore emprunte de livre.",
                         font=font(13), text_color=GRIS_SOUS).pack(pady=30)
            return

        for i, e in enumerate(emprunts):
            bg = BLANC if i % 2 == 0 else GRIS_LIGNE2
            row = ctk.CTkFrame(self._sc_emp, fg_color=bg, corner_radius=6, height=42)
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)
            sc, fc = {"en_cours": (WARN, "#FEF3C7"), "retourne": (SUCCES, "#D1FAE5")}.get(
                e["statut"], (GRIS_SOUS, GRIS_FOND))
            for txt, w in [
                (str(e["id"]),             50),
                (e["titre"][:34],         260),
                (e["auteur"][:24],        180),
                (e["date_emprunt"],       120),
                (e["date_retour"] or "-", 120),
            ]:
                ctk.CTkLabel(row, text=txt, font=font(12), text_color=GRIS_TEXTE,
                             width=w, anchor="w").pack(side="left", padx=(8, 0))
            _badge(row, e["statut"], fc, sc)
            if e["statut"] == "en_cours":
                ctk.CTkButton(row, text="Retourner", width=85, height=28,
                              font=font(11, "bold"), fg_color="#D1FAE5",
                              hover_color=SUCCES, text_color=SUCCES, corner_radius=7,
                              command=lambda eid=e["id"]: self._retourner(eid)
                              ).pack(side="left", padx=4)

    def _retourner(self, eid):
        if messagebox.askyesno("Confirmer", "Confirmer le retour de ce livre ?"):
            db.retourner_livre(eid); self._load_emprunts()

    # ══════════════════════════════════════════════════════════
    # CHATBOT IA
    # ══════════════════════════════════════════════════════════
    def _setup_chatbot(self):
        f = self._frames["chatbot"]

        # En-tete
        h = _header(f, "Assistant IA", "Posez vos questions en langage naturel")
        ctk.CTkButton(h, text="Nouvelle conversation", height=34,
                      font=font(12), fg_color=GRIS_FOND, hover_color=VIOLET_CLAIR,
                      text_color=VIOLET, border_width=1, border_color=VIOLET,
                      corner_radius=8, command=self._new_conv
                      ).pack(side="right", padx=20, pady=18)

        # Suggestions rapides
        sq = ctk.CTkFrame(f, fg_color=BLANC, corner_radius=0, height=52)
        sq.pack(fill="x")
        sq.pack_propagate(False)
        ctk.CTkLabel(sq, text="Suggestion :", font=font(12),
                     text_color=GRIS_SOUS).pack(side="left", padx=(16, 8), pady=14)
        for q in ["Livres disponibles ?", "Recommande un roman",
                  "Livres de Victor Hugo ?", "Informatique ?"]:
            ctk.CTkButton(sq, text=q, font=font(11),
                          fg_color=VIOLET_CLAIR, hover_color=VIOLET,
                          text_color=VIOLET, height=28, corner_radius=14,
                          command=lambda msg=q: self._send(msg)
                          ).pack(side="left", padx=3, pady=10)

        # Zone des messages (scrollable, prend tout l'espace disponible)
        self._chat_scroll = ctk.CTkScrollableFrame(f, fg_color=GRIS_FOND, corner_radius=0)
        self._chat_scroll.pack(fill="both", expand=True)

        # Barre de saisie fixe en bas
        bottom = ctk.CTkFrame(f, fg_color=BLANC, corner_radius=0, height=72)
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)

        self._chat_entry = ctk.CTkEntry(
            bottom,
            placeholder_text="Ecrivez votre question... (Entree pour envoyer)",
            font=font(13), fg_color=GRIS_FOND, border_color=GRIS_BORD,
            text_color=GRIS_TEXTE, height=42, corner_radius=21
        )
        self._chat_entry.pack(side="left", fill="x", expand=True, padx=(20, 10), pady=15)
        self._chat_entry.bind("<Return>", lambda e: self._send())

        self._send_btn = ctk.CTkButton(
            bottom, text="Envoyer", width=110, height=42,
            font=font(13, "bold"), fg_color=VIOLET,
            hover_color=VIOLET_FONCE, corner_radius=21,
            command=self._send
        )
        self._send_btn.pack(side="left", padx=(0, 20))

        # Message de bienvenue
        self._bubble(
            "Bonjour ! Je suis BookMind AI.\n\n"
            "Je peux vous aider a :\n"
            "  - Verifier la disponibilite d'un livre\n"
            "  - Recommander des lectures\n"
            "  - Trouver des livres par auteur ou categorie\n\n"
            "Comment puis-je vous aider ?",
            "bot"
        )

    def _bubble(self, text, role):
        outer = ctk.CTkFrame(self._chat_scroll, fg_color="transparent")
        outer.pack(fill="x", padx=20, pady=6)
        if role == "user":
            inner = ctk.CTkFrame(outer, fg_color=VIOLET, corner_radius=16)
            inner.pack(side="right", anchor="e")
            ctk.CTkLabel(inner, text=text, font=font(13), text_color=BLANC,
                         wraplength=520, justify="left", anchor="w"
                         ).pack(padx=16, pady=10)
        else:
            av = ctk.CTkFrame(outer, fg_color=CYAN, corner_radius=8, width=36, height=36)
            av.pack(side="left", anchor="nw", padx=(0, 10), pady=4)
            av.pack_propagate(False)
            ctk.CTkLabel(av, text="AI", font=font(11, "bold"),
                         text_color=BLANC).pack(expand=True)
            inner = ctk.CTkFrame(outer, fg_color=BLANC, corner_radius=16,
                                  border_width=1, border_color=GRIS_BORD)
            inner.pack(side="left", anchor="w")
            ctk.CTkLabel(inner, text=text, font=font(13), text_color=GRIS_TEXTE,
                         wraplength=560, justify="left", anchor="w"
                         ).pack(padx=16, pady=10)
        self.after(100, lambda: self._chat_scroll._parent_canvas.yview_moveto(1.0))

    def _loading_bubble(self):
        outer = ctk.CTkFrame(self._chat_scroll, fg_color="transparent")
        outer.pack(fill="x", padx=20, pady=6)
        av = ctk.CTkFrame(outer, fg_color=CYAN, corner_radius=8, width=36, height=36)
        av.pack(side="left", anchor="nw", padx=(0, 10), pady=4)
        av.pack_propagate(False)
        ctk.CTkLabel(av, text="AI", font=font(11, "bold"), text_color=BLANC).pack(expand=True)
        inner = ctk.CTkFrame(outer, fg_color=BLANC, corner_radius=16,
                              border_width=1, border_color=GRIS_BORD)
        inner.pack(side="left")
        ctk.CTkLabel(inner, text="BookMind AI reflechit...",
                     font=font(12, slant="italic"),
                     text_color=GRIS_SOUS).pack(padx=16, pady=10)
        self._loading_widget = outer
        self.after(100, lambda: self._chat_scroll._parent_canvas.yview_moveto(1.0))

    def _send(self, force=None):
        msg = force or self._chat_entry.get().strip()
        if not msg:
            return
        self._chat_entry.delete(0, "end")
        self._send_btn.configure(state="disabled")
        self._bubble(msg, "user")
        self._loading_bubble()

        def _worker():
            rep = chatbot.envoyer_message(msg)
            self.after(0, lambda: self._on_reply(rep))

        threading.Thread(target=_worker, daemon=True).start()

    def _on_reply(self, rep):
        if hasattr(self, "_loading_widget"):
            self._loading_widget.destroy()
        self._bubble(rep, "bot")
        self._send_btn.configure(state="normal")

    def _new_conv(self):
        chatbot.reinitialiser()
        for w in self._chat_scroll.winfo_children():
            w.destroy()
        self._bubble("Nouvelle conversation demarree !\nComment puis-je vous aider ?", "bot")
