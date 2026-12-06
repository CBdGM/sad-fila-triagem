"""Dados da avaliação: reusa o corte do calibrador e define os repositórios principais."""

from calibrator.data import WINDOW_MONTHS, Parts, load, split  # noqa: F401

# Os três principais (os secundários ficam de fora da avaliação, como na Fase 0).
REPOS = ["microsoft/vscode", "microsoft/TypeScript", "godotengine/godot"]
