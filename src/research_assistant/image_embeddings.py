from pathlib import Path

from PIL import Image
from sentence_transformers import SentenceTransformer


IMAGE_EMBEDDING_MODEL = "sentence-transformers/clip-ViT-B-32"

_model = None


def get_image_model() -> SentenceTransformer:
    global _model

    if _model is None:
        _model = SentenceTransformer(IMAGE_EMBEDDING_MODEL)

    return _model


def embed_images(image_paths: list[Path]) -> list[list[float]]:
    model = get_image_model()

    images = []

    for image_path in image_paths:
        with Image.open(image_path) as image:
            images.append(image.convert("RGB"))

    embeddings = model.encode(
        images,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return embeddings.tolist()


def embed_visual_query(query: str) -> list[float]:
    model = get_image_model()

    embedding = model.encode(
        [query],
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return embedding[0].tolist()