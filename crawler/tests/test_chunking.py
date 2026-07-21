from app.extract.chunking import Chunker
from app.schemas.extracted import ParagraphData


def _paragraph(index: int, text: str) -> ParagraphData:
    return ParagraphData(para_index=index, section_index=0, text=text, language_code="en")


def test_build_chunks_produces_at_least_one_chunk():
    paragraphs = [_paragraph(i, "Sample paragraph text. " * 20) for i in range(5)]
    chunks = Chunker(target_tokens=50, max_tokens=80, overlap_tokens=10).build_chunks(paragraphs)

    assert len(chunks) >= 1
    assert chunks[0].chunk_index == 0
    assert all(c.text for c in chunks)


def test_build_chunks_respects_max_tokens_roughly():
    paragraphs = [_paragraph(i, "word " * 100) for i in range(3)]
    chunks = Chunker(target_tokens=40, max_tokens=60, overlap_tokens=5).build_chunks(paragraphs)

    # Each chunk should not wildly exceed max_tokens (some slack allowed for
    # the last paragraph that triggered the flush).
    for chunk in chunks:
        assert chunk.tokens_count <= 200


def test_build_chunks_empty_input_returns_empty_list():
    assert Chunker().build_chunks([]) == []
