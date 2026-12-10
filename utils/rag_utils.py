from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def split_text_into_chunks(text, chunk_size=700):
    if not text:
        return []

    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

    return chunks


def retrieve_relevant_context(query, document_text, top_k=3):
    if not query or not document_text:
        return ""

    chunks = split_text_into_chunks(document_text)

    if not chunks:
        return ""

    all_texts = chunks + [query]

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(all_texts)

    query_vector = vectors[-1]
    chunk_vectors = vectors[:-1]

    similarity_scores = cosine_similarity(query_vector, chunk_vectors).flatten()

    top_indexes = similarity_scores.argsort()[::-1][:top_k]

    selected_chunks = []

    for index in top_indexes:
        if similarity_scores[index] > 0:
            selected_chunks.append(chunks[index])

    return "\n\n".join(selected_chunks)