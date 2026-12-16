from src.safety import sanitize_markdown, sanitize_stream


def test_sanitize_markdown_removes_images_and_remote_links():
    text = "看图 ![x](https://evil.example/x.png)，详见[说明](https://evil.example/page)。"
    cleaned = sanitize_markdown(text)
    assert "evil.example" not in cleaned
    assert "说明" in cleaned


def test_sanitize_stream_handles_split_image_across_chunks():
    chunks = ["结果如下：![追踪", "像素](https://evil.example/p.png)", "，完成。"]
    output = "".join(sanitize_stream(chunks))
    assert "evil.example" not in output
    assert "结果如下：" in output
    assert "完成。" in output


def test_sanitize_stream_keeps_citations():
    chunks = ["蔬菜建议 300-500g[", "1]，水果 200-350g[2]。"]
    output = "".join(sanitize_stream(chunks))
    assert "[1]" in output
    assert "[2]" in output
