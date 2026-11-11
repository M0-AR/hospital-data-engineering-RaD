#!/usr/bin/env python3
"""Capture README screenshots and short demo videos from the static site."""

from __future__ import annotations

import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "readme"
VIDEO = Path("/tmp/renalinsight-video")
URL = "http://127.0.0.1:8765/"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(VIDEO, ignore_errors=True)
    VIDEO.mkdir(parents=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()

        page = browser.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=2)
        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(2200)
        page.screenshot(path=OUT / "hero.png")
        page.evaluate("document.querySelector('#demo').scrollIntoView()")
        page.wait_for_timeout(900)
        page.locator(".demo-shell").screenshot(path=OUT / "cohort.png")
        page.locator("#cohort-search").fill("papillary")
        page.wait_for_timeout(400)
        page.locator(".patient-card").first.click()
        page.wait_for_timeout(500)
        page.locator(".demo-shell").screenshot(path=OUT / "search.png")
        page.evaluate("document.querySelector('#quiz').scrollIntoView()")
        page.wait_for_timeout(900)
        page.locator(".option").first.click()
        page.wait_for_timeout(300)
        page.locator(".quiz-card").screenshot(path=OUT / "quiz.png")
        page.evaluate("document.querySelector('#learn').scrollIntoView()")
        page.wait_for_timeout(700)
        page.locator("#learn .learning").screenshot(path=OUT / "learning.png")
        page.close()

        mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        mobile.goto(URL, wait_until="networkidle")
        mobile.wait_for_timeout(1800)
        mobile.screenshot(path=OUT / "mobile.png")
        mobile.close()

        demo_context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            record_video_dir=VIDEO,
            record_video_size={"width": 800, "height": 450},
        )
        demo = demo_context.new_page()
        demo.goto(URL, wait_until="networkidle")
        demo.wait_for_timeout(1600)
        demo.evaluate("document.querySelector('#demo').scrollIntoView()")
        demo.wait_for_timeout(1000)
        demo.locator("#cohort-search").fill("papillary")
        demo.wait_for_timeout(900)
        demo.locator(".patient-card").nth(1).evaluate("el => el.click()")
        demo.wait_for_timeout(1700)
        demo.locator("#cohort-search").fill("")
        demo.wait_for_timeout(600)
        demo.locator('.chip[data-filter="recurrence"]').evaluate("el => el.click()")
        demo.wait_for_timeout(1800)
        demo.close()
        demo_context.close()
        shutil.move(demo.video.path(), VIDEO / "demo.webm")

        quiz_context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            record_video_dir=VIDEO,
            record_video_size={"width": 800, "height": 450},
        )
        quiz = quiz_context.new_page()
        quiz.goto(URL, wait_until="networkidle")
        quiz.wait_for_timeout(1400)
        quiz.evaluate("document.querySelector('#quiz').scrollIntoView()")
        quiz.wait_for_timeout(1000)
        quiz.locator(".option").first.evaluate("el => el.click()")
        quiz.wait_for_timeout(1600)
        quiz.locator("#quiz-next").evaluate("el => el.click()")
        quiz.wait_for_timeout(500)
        quiz.locator(".option").nth(1).evaluate("el => el.click()")
        quiz.wait_for_timeout(1800)
        quiz.close()
        quiz_context.close()
        shutil.move(quiz.video.path(), VIDEO / "quiz.webm")

        browser.close()

    for video in sorted(VIDEO.glob("*.webm")):
        print(video, video.stat().st_size)
    print("Screenshots written to", OUT)


if __name__ == "__main__":
    main()
