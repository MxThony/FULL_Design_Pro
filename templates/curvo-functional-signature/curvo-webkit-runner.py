#!/usr/bin/env python3
"""
CURVO & LAB.GENS 2027 — Real WebKit (Playwright) QA Runner
Used by curvo-qa-audit.mjs to audit pages in real WebKit:
  - Desktop Safari (1440x900)
  - iPhone 15 Pro (390x844, has_touch=True, is_mobile=True, 80px Safari iOS bottom bar margin check)
"""
from __future__ import annotations
import argparse
import json
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright


AUDIT_JS = r"""
(opts) => {
  const isMobile = !!opts.isMobile;
  const safariBarMargin = opts.safariBarMargin || 0;
  const docEl = document.documentElement;
  const body = document.body;

  const horizontalOverflow = Math.max(
    0,
    Math.round((docEl ? docEl.scrollWidth : 0) - window.innerWidth),
    Math.round((body ? body.scrollWidth : 0) - window.innerWidth)
  );

  // Broken images (skip unloaded native lazy images below the fold)
  const brokenImages = [];
  for (const img of Array.from(document.querySelectorAll('img'))) {
    if (img.id === 'mock-lb-img' || img.id === 'lb-img') continue;
    const style = window.getComputedStyle(img);
    if (style.display === 'none' || style.visibility === 'hidden') continue;
    const rect = img.getBoundingClientRect();
    if (rect.width === 0 && rect.height === 0) continue;
    if (img.getAttribute('loading') === 'lazy' && !img.complete && rect.top > window.innerHeight) continue;
    const src = img.getAttribute('src') || '';
    if (!src || !img.complete || img.naturalWidth === 0) {
      brokenImages.push({ id: img.id || '', alt: img.alt || '', src: src.slice(0, 120) });
    }
  }

  // Inputs below 16px on mobile (Safari iOS auto-zoom bug)
  const inputsBelow16px = [];
  if (isMobile) {
    for (const el of Array.from(document.querySelectorAll('input, textarea, select'))) {
      const type = (el.getAttribute('type') || '').toLowerCase();
      if (['hidden', 'checkbox', 'radio', 'range', 'file', 'submit', 'button'].includes(type)) continue;
      const st = window.getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden') continue;
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) continue;
      const fs = parseFloat(st.fontSize || '0');
      if (fs > 0 && fs < 15.9) {
        inputsBelow16px.push({
          tag: el.tagName.toLowerCase(),
          id: el.id || '',
          name: el.getAttribute('name') || '',
          fontSize: fs
        });
      }
    }
  }

  // Invalid Date visible anywhere in rendered text
  const visibleText = (body ? body.innerText : '') || '';
  const invalidDateMatches = visibleText.match(/Invalid\s+Date/gi) || [];

  // Bottom action buttons visibility check (if any modal/decision footer is currently open)
  const actionSelectors = [
    '#mp-btn-approve',
    '#mp-btn-adjust',
    '.mp-decision-btn',
    '[data-qa-bottom-action]'
  ];
  const visibleActionBtns = [];
  const clippedActionBtns = [];
  const effectiveBottom = window.innerHeight - safariBarMargin;
  for (const sel of actionSelectors) {
    for (const btn of Array.from(document.querySelectorAll(sel))) {
      const st = window.getComputedStyle(btn);
      if (st.display === 'none' || st.visibility === 'hidden') continue;
      const r = btn.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) continue;
      const info = {
        id: btn.id || '',
        text: (btn.innerText || '').trim().slice(0, 40),
        top: Math.round(r.top),
        bottom: Math.round(r.bottom),
        height: Math.round(r.height),
        effectiveBottom: Math.round(effectiveBottom),
        viewportHeight: window.innerHeight
      };
      if (r.top >= 0 && r.bottom <= window.innerHeight + 1) {
        visibleActionBtns.push(info);
      } else {
        clippedActionBtns.push(info);
      }
    }
  }
  const bottomActionButtonsVisible = clippedActionBtns.length === 0;

  return {
    viewport: { width: window.innerWidth, height: window.innerHeight },
    horizontalOverflow,
    brokenImagesCount: brokenImages.length,
    brokenImages: brokenImages.slice(0, 10),
    inputsBelow16pxCount: inputsBelow16px.length,
    inputsBelow16px: inputsBelow16px.slice(0, 15),
    invalidDateCount: invalidDateMatches.length,
    bottomActionButtonsVisible,
    visibleActionBtns,
    clippedActionBtns
  };
}
"""


def run_webkit_audit(target_url: str, screenshots_dir: str | None = None):
    results = {}
    profiles = [
        {
            "label": "webkit-desktop-1440x900",
            "viewport": {"width": 1440, "height": 900},
            "is_mobile": False,
            "has_touch": False,
            "device_scale_factor": 2,
            "safari_bar_margin": 0,
            "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15",
        },
        {
            "label": "webkit-iphone15pro-390x844",
            "viewport": {"width": 390, "height": 844},
            "is_mobile": True,
            "has_touch": True,
            "device_scale_factor": 3,
            "safari_bar_margin": 80,
            "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
        },
        {
            "label": "webkit-iphone15pro-safari-bar-390x764",
            "viewport": {"width": 390, "height": 764},
            "is_mobile": True,
            "has_touch": True,
            "device_scale_factor": 3,
            "safari_bar_margin": 0,
            "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
        },
    ]

    with sync_playwright() as p:
        browser = p.webkit.launch(headless=True)
        try:
            for prof in profiles:
                console_errors = []
                page_errors = []
                context = browser.new_context(
                    viewport=prof["viewport"],
                    is_mobile=prof["is_mobile"],
                    has_touch=prof["has_touch"],
                    device_scale_factor=prof["device_scale_factor"],
                    user_agent=prof["user_agent"],
                )
                page = context.new_page()
                page.on(
                    "console",
                    lambda msg, errs=console_errors: errs.append(msg.text)
                    if msg.type == "error"
                    else None,
                )
                page.on("pageerror", lambda exc, errs=page_errors: errs.append(str(exc)))

                page.goto(target_url, wait_until="networkidle", timeout=30000)
                page.wait_for_timeout(400)

                metrics = page.evaluate(
                    AUDIT_JS,
                    {
                        "isMobile": prof["is_mobile"],
                        "safariBarMargin": prof["safari_bar_margin"],
                    },
                )

                if screenshots_dir:
                    os.makedirs(screenshots_dir, exist_ok=True)
                    out_png = os.path.join(screenshots_dir, f"{prof['label']}.png")
                    page.screenshot(path=out_png, full_page=False)

                results[prof["label"]] = {
                    "consoleErrorsCount": len(console_errors),
                    "consoleErrors": console_errors[:10],
                    "pageErrorsCount": len(page_errors),
                    "pageErrors": page_errors[:10],
                    **metrics,
                }
                context.close()
        finally:
            browser.close()

    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("target", help="URL or local HTML file path")
    parser.add_argument("--screenshots", default=None)
    args = parser.parse_args()

    target = args.target
    if not target.startswith(("http://", "https://", "file://")):
        target = Path(target).resolve().as_uri()

    data = run_webkit_audit(target, args.screenshots)
    print(json.dumps(data, ensure_ascii=False))


if __name__ == "__main__":
    main()
