"""
ui/auth_window.py — Connexion / Inscription
"""
import customtkinter as ctk
from tkinter import messagebox
import database as db
from theme import *


class AuthWindow(ctk.CTk):
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success
        self.title("BookMind — Connexion")
        self.geometry("900x580")
        self.resizable(False, False)
        self.configure(fg_color=GRIS_FOND)
        self._mode = "login"
        self._build()

    def _build(self):
        # Panneau gauche violet
        left = ctk.CTkFrame(self, fg_color=VIOLET, corner_radius=0, width=420)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        ctk.CTkLabel(left, text="Book", font=font(54, "bold"), text_color=BLANC).pack(pady=(100, 0))
        ctk.CTkLabel(left, text="Mind", font=font(54, "bold"), text_color=CYAN_CLAIR).pack()
        ctk.CTkLabel(left, text="Votre bibliotheque intelligente",
                     font=font(14), text_color="#DDD6FE").pack(pady=(16, 4))
        ctk.CTkLabel(left, text="Lisez. Decouvrez. Grandissez.",
                     font=font(13), text_color="#C4B5FD").pack()

        # Panneau droit formulaire
        self._right = ctk.CTkFrame(self, fg_color=BLANC, corner_radius=0)
        self._right.pack(side="left", fill="both", expand=True)
        self._draw_form()

    def _draw_form(self):
        for w in self._right.winfo_children():
            w.destroy()
        wrap = ctk.CTkFrame(self._right, fg_color="transparent")
        wrap.place(relx=0.5, rely=0.5, anchor="center")
        if self._mode == "login":
            self._form_login(wrap)
        else:
            self._form_register(wrap)

    # ── Connexion ─────────────────────────────────────────────
    def _form_login(self, p):
        ctk.CTkLabel(p, text="Bienvenue !", font=font(28, "bold"),
                     text_color=VIOLET).pack(anchor="w")
        ctk.CTkLabel(p, text="Connectez-vous a votre compte",
                     font=font(13), text_color=GRIS_SOUS).pack(anchor="w", pady=(4, 28))

        ctk.CTkLabel(p, text="Email", font=font(12, "bold"), text_color=GRIS_TEXTE).pack(anchor="w")
        self._e_email = ctk.CTkEntry(p, width=320, height=42, corner_radius=10,
                                      placeholder_text="votre@email.com",
                                      font=font(13), fg_color=GRIS_FOND,
                                      border_color=GRIS_BORD, text_color=GRIS_TEXTE)
        self._e_email.pack(pady=(4, 14))

        ctk.CTkLabel(p, text="Mot de passe", font=font(12, "bold"), text_color=GRIS_TEXTE).pack(anchor="w")
        self._e_pwd = ctk.CTkEntry(p, width=320, height=42, corner_radius=10,
                                    placeholder_text="••••••••", show="•",
                                    font=font(13), fg_color=GRIS_FOND,
                                    border_color=GRIS_BORD, text_color=GRIS_TEXTE)
        self._e_pwd.pack(pady=(4, 22))
        self._e_pwd.bind("<Return>", lambda e: self._do_login())

        ctk.CTkButton(p, text="Se connecter", width=320, height=44,
                      font=font(14, "bold"), fg_color=VIOLET,
                      hover_color=VIOLET_FONCE, corner_radius=10,
                      command=self._do_login).pack()

        lf = ctk.CTkFrame(p, fg_color="transparent")
        lf.pack(pady=(18, 0))
        ctk.CTkLabel(lf, text="Pas encore de compte ?",
                     font=font(12), text_color=GRIS_SOUS).pack(side="left")
        ctk.CTkButton(lf, text="S'inscrire", font=font(12, "bold"),
                      fg_color="transparent", hover_color=VIOLET_PALE,
                      text_color=VIOLET, width=80, height=28,
                      command=lambda: self._switch("register")).pack(side="left")

        ctk.CTkLabel(p, text="Admin : admin@bookmind.com / admin123",
                     font=font(10), text_color="#9CA3AF").pack(pady=(28, 0))

    # ── Inscription ───────────────────────────────────────────
    def _form_register(self, p):
        ctk.CTkLabel(p, text="Creer un compte", font=font(28, "bold"),
                     text_color=VIOLET).pack(anchor="w")
        ctk.CTkLabel(p, text="Rejoignez BookMind gratuitement",
                     font=font(13), text_color=GRIS_SOUS).pack(anchor="w", pady=(4, 18))

        self._r = {}
        for lbl, key, ph, show in [
            ("Nom",           "nom",    "Votre nom",           ""),
            ("Prenom",        "prenom", "Votre prenom",        ""),
            ("Email",         "email",  "votre@email.com",     ""),
            ("Mot de passe",  "pwd",    "Min. 4 caracteres",   "•"),
        ]:
            ctk.CTkLabel(p, text=lbl, font=font(12, "bold"), text_color=GRIS_TEXTE).pack(anchor="w")
            e = ctk.CTkEntry(p, width=320, height=38, corner_radius=10,
                              placeholder_text=ph, show=show,
                              font=font(13), fg_color=GRIS_FOND,
                              border_color=GRIS_BORD, text_color=GRIS_TEXTE)
            e.pack(pady=(3, 10))
            self._r[key] = e

        ctk.CTkButton(p, text="Creer mon compte", width=320, height=44,
                      font=font(14, "bold"), fg_color=CYAN,
                      hover_color=CYAN_FONCE, corner_radius=10,
                      command=self._do_register).pack(pady=(4, 0))

        lf = ctk.CTkFrame(p, fg_color="transparent")
        lf.pack(pady=(14, 0))
        ctk.CTkLabel(lf, text="Deja un compte ?", font=font(12),
                     text_color=GRIS_SOUS).pack(side="left")
        ctk.CTkButton(lf, text="Se connecter", font=font(12, "bold"),
                      fg_color="transparent", hover_color=VIOLET_PALE,
                      text_color=VIOLET, width=90, height=28,
                      command=lambda: self._switch("login")).pack(side="left")

    def _switch(self, mode):
        self._mode = mode
        self._draw_form()

    def _do_login(self):
        email = self._e_email.get().strip()
        pwd   = self._e_pwd.get()
        if not email or not pwd:
            messagebox.showerror("Erreur", "Remplissez tous les champs.")
            return
        user = db.connecter_utilisateur(email, pwd)
        if user:
            self.destroy()
            self.on_login_success(user)
        else:
            messagebox.showerror("Erreur", "Email ou mot de passe incorrect.")

    def _do_register(self):
        nom    = self._r["nom"].get().strip()
        prenom = self._r["prenom"].get().strip()
        email  = self._r["email"].get().strip()
        pwd    = self._r["pwd"].get()
        if not nom or not prenom or not email or not pwd:
            messagebox.showerror("Erreur", "Remplissez tous les champs.")
            return
        if len(pwd) < 4:
            messagebox.showerror("Erreur", "Mot de passe trop court (min. 4 caracteres).")
            return
        ok, msg = db.inscrire_utilisateur(nom, prenom, email, pwd)
        if ok:
            messagebox.showinfo("Succes", msg + "\nConnectez-vous maintenant.")
            self._switch("login")
        else:
            messagebox.showerror("Erreur", msg)
