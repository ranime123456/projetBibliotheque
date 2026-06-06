"""
app.py — Point d'entree BookMind
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if not os.environ.get("GEMINI_API_KEY"):
    print("=" * 55)
    print("  GEMINI_API_KEY non definie.")
    print("  set GEMINI_API_KEY=AIza...ta-cle  (Windows)")
    print("=" * 55)

import database
database.init_db()

import theme  # applique ctk appearance mode

from ui.auth_window import AuthWindow

def lancer_app(user):
    if user["role"] == "admin":
        from ui.admin_window import AdminWindow
        win = AdminWindow(user, on_logout=relancer_auth)
    else:
        from ui.user_window import UserWindow
        win = UserWindow(user, on_logout=relancer_auth)
    win.mainloop()

def relancer_auth():
    auth = AuthWindow(on_login_success=lancer_app)
    auth.mainloop()

if __name__ == "__main__":
    relancer_auth()
