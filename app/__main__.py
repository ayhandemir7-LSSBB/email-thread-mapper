import logging
import os
from pathlib import Path

os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
import gradio as gr
from dotenv import load_dotenv

from .service import exchange

WEB = Path(__file__).with_name("web")


def page():
    with gr.Blocks(title="Email Thread Mapper", analytics_enabled=False, fill_width=True) as ui:
        gr.HTML(
            html_template=(WEB / "page.html").read_text(encoding="utf-8"),
            js_on_load="\n".join(
                (WEB / f).read_text(encoding="utf-8")
                for f in ("plan.js", "draft.js", "flow.js", "view.js")
            ),
            apply_default_css=False,
            server_functions=[exchange],
            elem_id="mapper",
        )
    return ui


if __name__ == "__main__":
    load_dotenv(WEB.parent.parent / ".env")
    for name in ("openai", "httpx", "httpx2"):
        logging.getLogger(name).setLevel(logging.WARNING)
    page().launch(
        server_name="127.0.0.1",
        share=False,
        show_error=False,
        enable_monitoring=False,
        footer_links=[],
        run_history=False,
        ssr_mode=False,
        css="\n".join((WEB / f).read_text(encoding="utf-8") for f in ("style.css", "flow.css")),
        theme=gr.themes.Base(font=["Inter", "system-ui", "sans-serif"], font_mono=["monospace"]),
    )
