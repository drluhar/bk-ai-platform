from app.crawler.pipeline import PageProcessor
from app.sites.bkdrluhar import BKDRLuharAdapter

SAMPLE_MURLI_HTML = """
<html lang="en">
<head><title>Murli 01-01-2026</title></head>
<body>
  <nav>Home | About</nav>
  <article>
    <h1>Avyakt Murli 01-01-2026</h1>
    <p>Om shanti. This is the opening blessing paragraph of the murli.</p>
    <h2>Essence for dharna</h2>
    <p>This is a longer paragraph with enough characters to survive the
    junk-paragraph filter used by the extraction pipeline for testing.</p>
  </article>
  <footer>All rights reserved.</footer>
</body>
</html>
"""


def test_extract_page_produces_document_with_sections_and_paragraphs():
    processor = PageProcessor(BKDRLuharAdapter())
    extracted = processor.extract_page(SAMPLE_MURLI_HTML, "https://bkdrluhar.com/murli-01-01-2026")

    assert extracted.doc_type == "murli"
    assert extracted.title == "Avyakt Murli 01-01-2026"
    assert extracted.language_code == "en"
    assert len(extracted.sections) >= 1
    assert len(extracted.paragraphs) >= 1
    # boilerplate from nav/footer should not leak into paragraphs
    assert all("all rights reserved" not in p.text.lower() for p in extracted.paragraphs)
