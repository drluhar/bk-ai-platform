from app.crawler.pipeline import PageProcessor
from app.sites.babamurli import BabamurliAdapter

SAMPLE_HTML = """
<html lang="en">
<head><title>Sample Article</title></head>
<body>
  <article>
    <h1>Sample teaching article</h1>
    <p>This paragraph has enough length to pass the junk-paragraph filter
    used during extraction, so it should show up as a real paragraph row.</p>
  </article>
</body>
</html>
"""


def test_extract_page_defaults_to_article_doc_type():
    processor = PageProcessor(BabamurliAdapter())
    extracted = processor.extract_page(SAMPLE_HTML, "https://babamurli.com/some-article")

    assert extracted.doc_type == "article"
    assert extracted.title == "Sample teaching article"
    assert len(extracted.paragraphs) >= 1
