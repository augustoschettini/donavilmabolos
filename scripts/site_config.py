"""Configuração comercial e manifesto editável de mídias."""
from dataclasses import dataclass

NAME = "Dona Vilma Bolos"
LOCATION = "Caieiras – SP"
WHATSAPP = "5511982584393"
INSTAGRAM = "https://www.instagram.com/donavilmabolos/"
GALLERY_ENABLED = False

@dataclass(frozen=True)
class Photo:
    file: str
    width: int
    height: int
    alt: str
    category: str
    variants: tuple[tuple[str, int], ...] = ()

# Somente fotos reais autorizadas, na pasta src/images.
PHOTOS: tuple[Photo, ...] = ()
