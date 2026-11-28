from fastembed import TextEmbedding

model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")


def create_embedding(text: str) -> list[float]:
    if not text or not text.strip():
        text = "Unknown business"

    vectors = list(model.embed([text]))
    return vectors[0].tolist()
