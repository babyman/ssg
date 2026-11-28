const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync(new URL("../themes/slug-docs/assets/code-copy.js", `file://${__filename}`), "utf8");

class Element {
  constructor(tag) {
    this.tagName = tag.toUpperCase(); this.children = []; this.parentNode = null;
    this.dataset = {}; this.attributes = {}; this.events = {}; this.text = "";
  }
  get parentElement() { return this.parentNode; }
  set textContent(value) { this.replaceChildren(); this.text = String(value); }
  get textContent() { return this.text + this.children.map(child => child.textContent).join(""); }
  set innerHTML(_) { throw new Error("Copy enhancement must preserve the existing code DOM"); }
  append(...nodes) {
    for (const node of nodes) {
      if (node.parentNode) node.parentNode.children.splice(node.parentNode.children.indexOf(node), 1);
      node.parentNode = this; this.children.push(node);
    }
  }
  insertBefore(node, reference) {
    const index = this.children.indexOf(reference);
    assert.ok(index >= 0);
    node.parentNode = this; this.children.splice(index, 0, node);
  }
  replaceChildren(...nodes) {
    for (const child of this.children) child.parentNode = null;
    this.children = []; this.text = ""; this.append(...nodes);
  }
  setAttribute(name, value) { this.attributes[name] = value; }
  getAttribute(name) { return this.attributes[name]; }
  removeAttribute(name) { delete this.attributes[name]; }
  addEventListener(name, handler) { this.events[name] = handler; }
}

function setup(texts = ["const x = 1;\n"], write = async () => {}) {
  const root = new Element("main");
  const codes = texts.map(text => {
    const pre = new Element("pre"), code = new Element("code");
    if (Array.isArray(text)) {
      for (const part of text) { const span = new Element("span"); span.textContent = part; code.append(span); }
    } else code.textContent = text;
    pre.append(code); root.append(pre); return code;
  });
  const inline = new Element("code"); inline.textContent = "inline code"; root.append(inline);
  const timers = new Map(); let id = 0;
  const context = vm.createContext({
    navigator: write ? {clipboard: {writeText: write}} : {},
    document: {
      querySelectorAll: selector => {
        assert.equal(selector, "pre > code");
        return codes;
      },
      createElement: name => new Element(name),
      createElementNS: (_, name) => new Element(name),
    },
    setTimeout: callback => { timers.set(++id, callback); return id; },
    clearTimeout: timer => timers.delete(timer),
  });
  const run = () => vm.runInContext(source, context);
  run();
  return {root, codes, inline, run,
    controls: index => {
      const wrapper = codes[index].parentNode.parentNode;
      return {wrapper, button: wrapper.children[1], status: wrapper.children[2]};
    },
    reset: () => { for (const [key, callback] of [...timers]) { timers.delete(key); callback(); } },
  };
}

test("copy buttons are accessible, outside code, and initialized only once", () => {
  const app = setup();
  const {wrapper, button, status} = app.controls(0);
  assert.equal(wrapper.className, "code-snippet");
  assert.equal(button.type, "button");
  assert.equal(button.getAttribute("aria-label"), "Copy code");
  assert.equal(button.children[0].getAttribute("aria-hidden"), "true");
  assert.equal(status.getAttribute("role"), "status");
  assert.equal(status.getAttribute("aria-live"), "polite");
  assert.equal(app.codes[0].textContent, "const x = 1;\n");
  assert.equal(app.inline.parentNode, app.root);
  app.run();
  assert.equal(app.root.children.filter(child => child.className === "code-snippet").length, 1);
  assert.equal(wrapper.children.length, 3);
});

test("highlighted code copies decoded text, Unicode, indentation and trailing newlines exactly", async () => {
  const copied = [];
  const app = setup([["val", " café = \"<>&\"\n", "\tprintln(café)\n\n"]], async text => { copied.push(text); });
  const {button, status} = app.controls(0);
  const original = app.codes[0].children.slice();
  await button.events.click();
  assert.deepEqual(copied, ['val café = "<>&"\n\tprintln(café)\n\n']);
  assert.deepEqual(app.codes[0].children, original, "syntax-highlight spans remain intact");
  assert.equal(button.dataset.copyState, "copied");
  assert.equal(button.getAttribute("aria-label"), "Code copied");
  assert.equal(status.textContent, "Copied!");
  app.reset();
  assert.equal(button.getAttribute("aria-label"), "Copy code");
  assert.equal(button.dataset.copyState, undefined);
  assert.equal(status.textContent, "");
});

test("each snippet copies only its own code", async () => {
  const copied = [];
  const app = setup(["first\n", "second\n"], async text => { copied.push(text); });
  await app.controls(1).button.events.click();
  assert.deepEqual(copied, ["second\n"]);
  assert.equal(app.controls(0).status.textContent, "");
  assert.equal(app.controls(1).status.textContent, "Copied!");
});

test("denied and synchronous clipboard failures report a retry without claiming success", async () => {
  for (const failure of [() => Promise.reject(new Error("Denied")), () => { throw new Error("Unavailable"); }]) {
    let attempts = 0;
    const app = setup(["retry\n"], text => ++attempts === 1 ? failure() : Promise.resolve(text));
    const {button, status} = app.controls(0);
    await button.events.click();
    assert.equal(button.dataset.copyState, "error");
    assert.match(status.textContent, /Copy failed/);
    assert.doesNotMatch(status.textContent, /Copied/);
    await button.events.click();
    assert.equal(button.dataset.copyState, "copied");
    assert.equal(status.textContent, "Copied!");
  }
});

test("unsupported clipboard and empty blocks keep the original markup", () => {
  const unsupported = setup(["select manually\n"], null);
  assert.equal(unsupported.codes[0].parentNode.parentNode, unsupported.root);
  const empty = setup([""]);
  assert.equal(empty.codes[0].parentNode.parentNode, empty.root);
});

test("pending writes preserve user activation and ignore duplicate presses", async () => {
  let resolve, calls = 0;
  const app = setup(["pending\n"], () => { calls++; return new Promise(done => { resolve = done; }); });
  const {button, status} = app.controls(0);
  const first = button.events.click();
  assert.equal(calls, 1, "clipboard write begins synchronously in the click handler");
  assert.equal(button.getAttribute("aria-busy"), "true");
  assert.equal(status.textContent, "");
  await button.events.click();
  assert.equal(calls, 1);
  resolve(); await first;
  assert.equal(button.getAttribute("aria-busy"), undefined);
  assert.equal(status.textContent, "Copied!");
});
