from __future__ import annotations

from .composition import create_app
from .config import get_settings

app = create_app(get_settings())
