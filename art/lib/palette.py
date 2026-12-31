"""The color bible by token name. art/palette.json is exported from src/data/palette.ts."""
import json

COLOURS = {}


def load(path):
    with open(path, encoding='utf-8') as f:
        for token, value in json.load(f).items():
            COLOURS[token] = tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def rgba(token):
    return COLOURS[token] + (255,)
