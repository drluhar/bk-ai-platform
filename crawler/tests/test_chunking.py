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


def test_build_chunks_overlap_carries_last_paragraph_forward():
    paragraphs = [_paragraph(i, "Sample paragraph text. " * 10) for i in range(4)]
    chunks = Chunker(target_tokens=50, max_tokens=80, overlap_tokens=10).build_chunks(paragraphs)

    assert len(chunks) >= 2
    # chunk_index should be sequential starting at 0
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))
    # overlap: the last paragraph of one chunk should also open the next chunk
    for earlier, later in zip(chunks, chunks[1:]):
        assert later.first_para_index == earlier.last_para_index


def test_build_chunks_empty_input_returns_empty_list():
    assert Chunker().build_chunks([]) == []
