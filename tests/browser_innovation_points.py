import argparse
import json
from pathlib import Path
import re

from playwright.sync_api import expect, sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    base = args.base_url.rstrip("/")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        desktop = browser.new_context(viewport={"width": 1440, "height": 900})
        long_title = "WENO-AS 创新点验收与论文标题窄屏布局测试 " * 4
        paper = desktop.request.post(base + "/api/projects", data={"name": long_title.strip()}).json()["project"]["id"]
        other = desktop.request.post(base + "/api/projects", data={"name": "创新点隔离验收"}).json()["project"]["id"]
        prepared = desktop.request.put(base + f"/api/projects/{other}/files", data={
            "path": "main.tex", "base_version": 1, "content": "\\section{Introduction}\n本文提出有原文定位的方案。"
        })
        assert prepared.ok, prepared.text()
        authored = desktop.request.put(base + f"/api/projects/{paper}/files", data={
            "path": "main.tex", "base_version": 1, "content": "\\section{Method}\n本文提出局部传感器。"
        })
        assert authored.ok, authored.text()
        graph = desktop.request.get(base + f"/api/projects/{paper}/outline/structured").json()
        chapter = desktop.request.post(base + f"/api/projects/{paper}/outline/nodes", data={
            "command": "create", "base_version": graph["version"], "request_id": "innovation-browser-outline",
            "node": {"title": "引言", "purpose": "交代传感器的动机"}
        })
        assert chapter.ok, chapter.text()
        page = desktop.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(base + f"/innovations?project={paper}")
        page.get_by_role("button", name="新建草稿").click()
        page.get_by_label("创新主张").fill("一条待证据支撑的创新主张")
        page.get_by_role("button", name="添加支撑工作").click()
        page.get_by_label("需要做什么").fill("与一个既有方法做对照")
        page.get_by_role("button", name="保存草稿").click()
        page.get_by_role("button", name="确认此版本").click()
        expect(page.get_by_text("创新点已确认。")).to_be_visible()
        expect(page.get_by_text("待关联实际工作或产物")).to_be_visible()
        page.reload()
        expect(page.get_by_role("heading", name="主创新 · v1")).to_be_visible()
        page.get_by_role("link", name="返回论文").click()
        page.locator("#openPaperTools").click()
        tool = page.get_by_text("论文创新点", exact=True)
        expect(tool).to_be_visible()
        expect(page.get_by_role("dialog")).to_be_visible()
        directory_row = page.locator('[data-tool-id="innovations"]')
        directory_row.get_by_role("button", name="交给 Agent").click()
        expect(page.locator("#agentInput")).to_have_value(re.compile("请梳理这篇论文的创新点候选"))
        expect(page.locator("#agentSend")).to_be_enabled(timeout=20000)
        page.locator("#agentSend").click()
        gate = page.locator("#agentComposeGate")
        expect(gate).to_be_visible(timeout=15000)
        expect(page.locator("#paperAgentSettings")).to_be_hidden()
        gate.get_by_text("发送范围与预算", exact=True).click()
        expect(gate.get_by_text("创新点任务允许 Agent", exact=False)).to_be_visible()
        gate.get_by_role("button", name="同意并发送").click()
        card = page.locator(".paper-innovation-card")
        expect(card).to_contain_text("1 项工作支撑", timeout=45000)
        expect(card).to_contain_text("main.tex")
        card.get_by_role("link", name="审阅创新点候选").click()
        module = page.locator(".innovation-embedded")
        expect(module.get_by_label("创新主张")).to_have_value(re.compile("通过局部传感器"))
        expect(page.locator("#agentThread")).to_be_visible()
        expect(page).to_have_url(re.compile(r"#chat/innovations/[0-9a-f]{32}$"))
        module.get_by_text("查看原文来源", exact=True).click()
        expect(module.get_by_text("本文提出局部传感器。")).to_be_visible()
        module.get_by_text("查看工作支撑与模块关联", exact=True).click()
        expect(module.get_by_role("link", name="引言", exact=True)).to_be_visible()
        page.screenshot(path=output / "innovation-desktop.png")
        module.get_by_role("button", name="确认此版本").click()
        expect(module.get_by_role("heading", name="副创新 · v1")).to_be_visible()
        point_location = page.url
        page.reload()
        expect(module.get_by_role("heading", name="副创新 · v1")).to_be_visible(timeout=15000)
        page.get_by_role("button", name="返回对话").click()
        expect(card).to_be_visible()
        expect(page.locator("#agentInput")).to_be_focused()
        page.locator("#openPaperTools").click()
        directory_row.get_by_role("button", name="打开").click()
        expect(module.get_by_role("button", name="一条待证据支撑的创新主张 · v1")).to_be_visible()
        with desktop.expect_page() as independent:
            module.get_by_role("link", name="独立页").click()
        page = independent.value
        page.get_by_label("当前论文").select_option(other)
        expect(page.get_by_text("这篇论文还没有创新点。")).to_be_visible()
        page.get_by_text("从现有材料提取", exact=True).click()
        page.get_by_label("来源", exact=True).select_option(label="main.tex")
        page.get_by_role("button", name="查看原文候选").click()
        page.get_by_role("button", name="作为候选", exact=True).click()
        expect(page.get_by_label("创新主张")).to_have_value("本文提出有原文定位的方案。")
        page.get_by_role("button", name="确认此版本").click()
        expect(page.get_by_role("heading", name="主创新 · v1")).to_be_visible()
        mobile = browser.new_page(viewport={"width": 390, "height": 840})
        mobile.goto(base + f"/innovations?project={paper}")
        mobile.get_by_role("button", name="一条待证据支撑的创新主张 · v1").focus()
        mobile.keyboard.press("Enter")
        expect(mobile.get_by_role("heading", name="主创新 · v1")).to_be_visible()
        assert mobile.evaluate("document.documentElement.scrollWidth === innerWidth")
        for width in (390, 320):
            mobile.set_viewport_size({"width": width, "height": 840})
            mobile.goto(point_location)
            expect(mobile.locator(".innovation-embedded").get_by_role("heading", name="副创新 · v1")).to_be_visible(timeout=15000)
            assert mobile.evaluate("document.documentElement.scrollWidth === innerWidth")
            assert mobile.locator(".cf-innovation-pane").evaluate("(pane) => pane.scrollWidth === pane.clientWidth")
        mobile.screenshot(path=output / "innovation-mobile.png")
        assert not errors, errors
        (output / "innovation-browser.json").write_text(json.dumps({
            "mode": "real_browser_synthetic_data_and_model",
            "desktop": ["draft", "confirmation_before_results", "agent_delegation", "send_consent",
                        "pinned_source", "outline_support", "embedded_confirmation", "reload", "conversation_return",
                        "standalone_open", "paper_isolation", "manuscript_extraction"],
            "mobile": ["keyboard_open", "long_title", "embedded_390_and_320_no_horizontal_overflow"],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        browser.close()


if __name__ == "__main__":
    main()
