"""
theme.py — Design BookMind (violet / cyan)
Les fontes sont des fonctions, appelees APRES creation de la fenetre.
"""
import customtkinter as ctk

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# Palette
VIOLET       = "#7C3AED"
VIOLET_FONCE = "#5B21B6"
VIOLET_CLAIR = "#EDE9FE"
VIOLET_PALE  = "#F5F3FF"
CYAN         = "#06B6D4"
CYAN_FONCE   = "#0891B2"
CYAN_CLAIR   = "#CFFAFE"
BLANC        = "#FFFFFF"
GRIS_FOND    = "#F8F7FF"
GRIS_CARD    = "#FFFFFF"
GRIS_BORD    = "#E5E7EB"
GRIS_TEXTE   = "#374151"
GRIS_SOUS    = "#6B7280"
GRIS_LIGNE2  = "#F3F4F6"
SUCCES       = "#10B981"
DANGER       = "#EF4444"
WARN         = "#F59E0B"

def font(size=13, weight="normal", slant="roman"):
    return ctk.CTkFont(size=size, weight=weight, slant=slant)
