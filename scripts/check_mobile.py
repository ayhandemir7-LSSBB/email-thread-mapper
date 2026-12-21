"""Test the locally built UI at phone and desktop sizes using fictional material only."""

import argparse
import os
import secrets
import socket
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from unittest.mock import patch

import uvicorn
from playwright.sync_api import sync_playwright

from app.access import HASHER
from app.hosted import create_app
from scripts.thread_samples import exports


def exercise(site: str, password: str, target: Path | None, browser: str) -> None:
    def capture(page, name):
        if target:
            target.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=target / (name + ".png"), animations="disabled")

    errors = []
    with sync_playwright() as pw:
        engine = getattr(pw, browser)
        app = engine.launch(executable_path=os.getenv("BROWSER_BINARY") or None)
        for width, height, key, branches in [
            (320, 568, "quay", 4),
            (375, 667, "cedar", 5),
            (390, 844, "", 3),
            (430, 932, "harbour", 3),
            (1440, 900, "harbour", 3),
        ]:
            p = app.new_page(
                ignore_https_errors=True,
                viewport={"width": width, "height": height},
                is_mobile=width < 600,
                has_touch=width < 600,
                reduced_motion="reduce",
            )
            p.set_default_timeout(5000)
            p.on("pageerror", lambda e: errors.append(str(e)))
            p.goto(site + "/?example=" + key)
            p.wait_for_selector(".tree")
            assert p.locator(".branch-node").count() == branches
            assert p.locator(".connectors path").count() >= branches
            assert p.locator("body").evaluate("(e)=>e.scrollWidth<=e.clientWidth")
            end = p.locator(".terminus").bounding_box()
            assert end["y"] + end["height"] <= height
            positions = [n.bounding_box() for n in p.locator(".branch-node").all()]
            assert positions[0]["x"] < positions[1]["x"] and positions[0]["y"] == positions[1]["y"]
            assert all(0 <= n["x"] and n["width"] + n["x"] <= width + 1 for n in positions)
            print(
                width,
                height,
                key or "main",
                branches,
                "branches, tree ends at",
                round(
                    p.locator(".terminus").bounding_box()["y"]
                    + p.locator(".terminus").bounding_box()["height"]
                ),
            )
            if width == 375:
                capture(p, "five-branches")
            if width == 1440:
                capture(p, "desktop")
            if width != 390:
                p.close()
                continue
            capture(p, "phone")
            p.tap('[data-branch="1"]')
            assert p.locator("dialog .station").count() == 2
            capture(p, "branch")
            p.tap("dialog .cite")
            assert "permit" in p.locator("blockquote").inner_text()
            p.tap('[aria-label="Back"]')
            p.tap('[aria-label="Close"]')
            p.tap('[data-view="actions"]')
            assert p.locator(".matrix [data-cell='High-High']").inner_text() == "2"
            p.tap(".matrix [data-cell='High-High']")
            assert p.locator(".decision:visible").count() == 2
            p.tap(".matrix-filter button")
            assert p.locator(".decision:visible").count() == 4
            p.tap("#open-only")
            assert not p.locator("#done").is_visible()
            p.tap('section.decisions [data-decision="0"]')
            p.select_option("[name=state]", "Decided")
            p.tap("#correction [type=submit]")
            p.tap("#confirm")
            p.tap("#accept")
            assert "CONFIRMED" in p.locator(".brief-line").inner_text().upper()
            p.tap("[data-view=flow]")
            assert p.locator(".terminus").inner_text() == "Waiting on Cost split"
            p.tap("[data-view=inbox]")
            p.tap("#find")
            p.fill("#filter", "permit")
            assert p.locator(".email-tile").count() == 1
            p.tap(".heart")
            p.tap("#saved")
            p.tap("#find")
            assert p.locator(".email-tile").count() == 1
            p.tap("#clear")
            p.wait_for_selector(".tree")
            assert "Utilities" in p.locator(".terminus").inner_text()
            p.tap("#cases")
            assert p.locator("dialog a[download]").count() == 4
            p.tap('[aria-label="Close"]')
            p.close()
        p = app.new_page(
            ignore_https_errors=True,
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
        )
        p.set_default_timeout(6500)
        p.on("pageerror", lambda e: errors.append(str(e)))
        # Capture even short phases without relying on the locator polling interval.
        p.add_init_script("""
            window.phaseIndices = [];
            new MutationObserver(() => {
                const item = document.querySelector('#notice li.current');
                if (!item) return;
                const index = Array.from(item.parentElement.children).indexOf(item);
                if (window.phaseIndices.at(-1) !== index) window.phaseIndices.push(index);
            }).observe(document, {subtree:true, childList:true, attributes:true});
        """)
        p.goto(site + "/?example=cedar", wait_until="commit")
        p.wait_for_function("() => window.phaseIndices?.includes(3)")
        capture(p, "loading")
        p.wait_for_selector(".tree")
        assert p.evaluate("window.phaseIndices") == [0, 1, 2, 3, 4]
        p.tap("[data-view=actions]")
        btn = p.locator("#confirm")
        btn.scroll_into_view_if_needed()
        box = btn.bounding_box()
        p.mouse.move(box["x"] + 50, box["y"] + 20)
        p.mouse.down()
        p.wait_for_selector("#confirm[disabled]")
        p.mouse.up()
        p.goto(site + "/workspace")
        p.fill("#password", password)
        p.click("form:has(#password) button")
        p.wait_for_selector("#preview", state="attached")
        for slug, idx, ext, n in [
            ("harbour", 2, "pdf", 3),
            ("quay", 1, "eml", 4),
            ("cedar", 0, "txt", 5),
        ]:
            source = exports(slug)[idx]
            if idx:
                p.set_input_files(
                    "#file",
                    {
                        "name": slug + "." + ext,
                        "mimeType": "application/pdf" if idx == 2 else "message/rfc822",
                        "buffer": source,
                    },
                )
            else:
                p.tap("[data-tab=text]")
                p.fill("#paste", source.decode())
            p.tap("#preview")
            p.wait_for_selector("#quick")
            assert p.locator(".mail").count() == 24
            p.tap("#quick")
            p.wait_for_selector(".tree")
            assert p.locator(".branch-node").count() == n
            p.tap("#clear")
        # A separate fictional case exercises the whole matrix with no model request.
        p.tap("[data-tab=text]")
        p.fill("#paste", Path("examples/priority-demo.txt").read_text(encoding="utf-8"))
        p.tap("#preview")
        p.wait_for_selector("#quick")
        assert p.locator(".mail").count() == 12
        p.tap("#quick")
        p.tap("[data-view=actions]")
        assert p.locator("[data-rating] .rank-tag").all_text_contents() == [
            "Critical 90/100",
            "Medium 50/100",
            "Low 18/100",
        ]
        first = p.locator("[data-rating]").first
        assert "Quoted EUR 480" in first.inner_text()
        capture(p, "priority-matrix")
        p.tap('[data-cell="Low-Low"]')
        assert p.locator(".decision:visible").count() == 1
        p.tap(".decision:visible .edit")
        for key in ["impact", "deadline", "dependency", "risk"]:
            p.select_option(f"select[name={key}]", "4")
        assert "Critical · 100/100" in p.locator("#score-preview").inner_text()
        p.select_option("select[name=effort]", "Small")
        p.select_option("select[name=cost]", "$$")
        p.tap("#correction [type=submit]")
        assert "badge colour" in first.inner_text()
        assert "100/100" in first.inner_text() and "Effort Small" in first.inner_text()
        assert "Estimate $$" in first.inner_text()
        first.locator(".score-breakdown summary").tap()
        assert "Business impact" in first.inner_text()
        first.locator(".cite").first.tap()
        assert "Optional cosmetic" in p.locator("blockquote").inner_text()
        p.tap('[aria-label="Close"]')
        p.tap("[data-view=flow]")
        assert "Noor" in p.locator(".next-card").inner_text()
        p.tap("#clear")
        p.tap('form[action="/logout"] button')
        p.wait_for_selector(".tree")
        app.close()
    assert not errors, errors
    print(
        "Passed touch, search, favourites, correction, confirmation, reset, loading, login, 3 previews and logout"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenshots", type=Path)
    parser.add_argument("--browser", choices=["chromium", "webkit"], default="chromium")
    args = parser.parse_args()
    password = secrets.token_urlsafe(27)
    with socket.socket() as sock, tempfile.TemporaryDirectory() as temp:
        # Keep the same Secure session cookie as production on both browsers.
        cert, key = str(Path(temp) / "cert.pem"), str(Path(temp) / "key.pem")
        subprocess.run(
            [
                "openssl",
                "req",
                "-x509",
                "-newkey",
                "rsa:2048",
                "-nodes",
                "-days",
                "1",
                "-subj",
                "/CN=localhost",
                "-keyout",
                key,
                "-out",
                cert,
            ],
            check=True,
            capture_output=True,
        )
        sock.bind(("127.0.0.1", 0))
        site = "https://127.0.0.1:" + str(sock.getsockname()[1])
        cfg = {
            "RENDER_EXTERNAL_URL": site,
            "MAPPER_PASSWORD_HASH": HASHER.hash(password),
            "MAPPER_ACCESS_CODE": secrets.token_urlsafe(32),
            "OPENAI_API_KEY": "",
        }
        with patch.dict(os.environ, cfg):
            server = uvicorn.Server(
                uvicorn.Config(
                    create_app(),
                    ssl_keyfile=key,
                    ssl_certfile=cert,
                    log_level="error",
                    access_log=False,
                )
            )
            worker = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
            worker.start()
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            try:
                exercise(site, password, args.screenshots, args.browser)
            finally:
                server.should_exit = True
                worker.join(5)


if __name__ == "__main__":
    main()
