"use strict";
document.querySelectorAll("[data-prompt]").forEach(button => {
  button.addEventListener("click", () => {
    document.querySelectorAll("[data-prompt]").forEach(item => item.setAttribute("aria-pressed", String(item === button)));
    document.querySelectorAll(".task-prompt").forEach(panel => { panel.hidden = panel.id !== `prompt-${button.dataset.prompt}`; });
  });
});

const demo = document.querySelector(".mission-example");
if (demo) {
  const steps = demo.querySelectorAll("[data-action]");
  const items = demo.querySelectorAll("li");
  const advance = demo.querySelector("button");
  const show = index => {
    steps.forEach((step, i) => { step.hidden = i !== index; });
    items.forEach((item, i) => { item.hidden = i >= Math.max(1, index); });
    advance.textContent = steps[index].dataset.action;
  };
  let index = 0;
  advance.addEventListener("click", () => {
    index = (index + 1) % steps.length;
    show(index);
  });
  show(index);
  advance.hidden = false;
}

const [copy, copied, failed] = {
  en: ["Copy", "Copied", "Select and copy"],
  ko: ["복사", "복사됨", "선택한 내용을 복사하세요"],
  ja: ["コピー", "コピーしました", "選択した内容をコピーしてください"],
  zh: ["复制", "已复制", "请复制选中的内容"],
}[document.documentElement.lang];
document.querySelectorAll(".install-code, main .language-sh pre, main .language-text pre").forEach(pre => {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "copy-command";
  button.textContent = copy;
  button.setAttribute("aria-live", "polite");
  button.addEventListener("click", async () => {
    const code = pre.querySelector("code");
    try {
      await navigator.clipboard.writeText(code.textContent.trim());
      button.textContent = copied;
    } catch {
      window.getSelection().selectAllChildren(code);
      button.textContent = failed;
    }
    setTimeout(() => { button.textContent = copy; }, 2200);
  });
  pre.after(button);
});
