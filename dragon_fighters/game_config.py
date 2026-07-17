"""Shared configuration and immutable character data for Dragon Fighters."""
from pathlib import Path

WIDTH, HEIGHT = 1200, 720
PLAYER_SIZE = 80
PLAYER_SPEED = 8
FLY_SPEED = 6
JUMP_POWER = 18
GRAVITY = 1.2
MAX_HEALTH = 10000
KAMEHAMEHA_SPEED = 30
KAMEHAMEHA_SIZE = (60, 30)
ASSET_DIR = Path(__file__).resolve().parent / "assets"

CHARACTERS = [
    {"name": "Goku", "color": (255, 200, 0)},
    {"name": "Vegeta", "color": (0, 0, 200)},
    {"name": "Goku Black", "color": (150, 0, 150)},
    {"name": "Fused Zamasu", "color": (210, 235, 210)},
    {"name": "Piccolo", "color": (0, 200, 0)},
    {"name": "Freeza", "color": (245, 245, 255)},
    {"name": "Broly", "color": (255, 200, 150)},
    {"name": "Vegito", "color": (0, 0, 255)},
    {"name": "Gohan", "color": (150, 0, 255)},
    {"name": "Gogeta", "color": (255, 150, 0)},
    {"name": "Baby", "color": (180, 180, 255)},
    {"name": "Jiren", "color": (180, 50, 45)},
]

TRANSFORMATIONS = [
    {"name": "Base", "hair": None, "mult": 1.0},
    {"name": "SSJ", "hair": (255, 255, 0), "mult": 1.25},
    {"name": "SSJ2", "hair": (255, 255, 150), "mult": 1.5},
    {"name": "SSJ3", "hair": (255, 255, 0), "mult": 1.8},
    {"name": "SSJ4", "hair": (50, 0, 0), "mult": 2.1},
    {"name": "God", "hair": (255, 50, 50), "mult": 2.4},
    {"name": "Blue", "hair": (50, 150, 255), "mult": 2.7},
    {"name": "Super Saiyan Blue Evolution", "hair": (35, 95, 220), "mult": 3.0},
    {"name": "Ultra Ego", "hair": (150, 45, 220), "mult": 3.5},
    {"name": "Half Power", "hair": (210, 190, 235), "mult": 2.8},
    {"name": "Full Power", "hair": (255, 190, 120), "mult": 3.5},
    {"name": "Rose", "hair": (255, 100, 255), "mult": 2.8},
    {"name": "SSJ3 Rose", "hair": (255, 100, 255), "mult": 3.2},
    {"name": "Zamasu Damaged", "hair": (255, 160, 255), "mult": 2.8},
    {"name": "Huge Zamasu", "hair": (255, 210, 255), "mult": 3.2},
    {"name": "Ultimate", "hair": (20, 20, 20), "mult": 2.6},
    {"name": "Beast", "hair": (220, 220, 235), "mult": 3.3},
    {"name": "Golden", "hair": (255, 100, 0), "mult": 2.6},
    {"name": "Black", "hair": (180, 0, 255), "mult": 3.5},
    {"name": "Super Baby 1", "hair": None, "mult": 2.5},
    {"name": "Super Baby 2", "hair": None, "mult": 3.1},
    {"name": "Golden Ape", "hair": (255, 255, 0), "mult": 3.6},
    {"name": "Orange Piccolo", "hair": (255, 120, 0), "mult": 2.8},
    {"name": "Huge Orange Piccolo", "hair": (255, 90, 0), "mult": 3.4},
    {"name": "Legendary Bizzar Mode", "hair": (0, 255, 0), "mult": 4.0},
]
