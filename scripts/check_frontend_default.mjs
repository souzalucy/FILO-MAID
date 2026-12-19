import { spawn } from "node:child_process";
import { setTimeout as sleep } from "node:timers/promises";

const edgePath = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";
const port = 9333;
const base = process.env.FILOMAID_BASE || "http://127.0.0.1:8010";
const matrix = "C:\\Users\\souza\\OneDrive\\Desktop\\inferencia_filogenetica\\homologos_matriz_presenca.csv";
const profile = `${process.env.TEMP || "C:\\Temp"}\\filomaid-edge-profile-${Date.now()}`;

const edge = spawn(
  edgePath,
  [
    "--headless=new",
    `--remote-debugging-port=${port}`,
    "--remote-allow-origins=*",
    `--user-data-dir=${profile}`,
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-gpu",
    "--window-size=1400,1000",
    "about:blank",
  ],
  { stdio: "ignore" }
);

async function waitForJson(url, timeoutMs = 20000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const response = await fetch(url);
      if (response.ok) return await response.json();
    } catch {
      // ainda iniciando
    }
    await sleep(300);
  }
  throw new Error(`timeout aguardando ${url}`);
}

let socket;
try {
  await waitForJson(`http://127.0.0.1:${port}/json/version`);
  const targets = await waitForJson(`http://127.0.0.1:${port}/json/list`);
  const page = targets.find((target) => target.type === "page");
  if (!page) throw new Error("pagina do Edge nao encontrada");
  socket = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    socket.addEventListener("open", resolve, { once: true });
    socket.addEventListener("error", reject, { once: true });
  });
  let sequence = 0;
  const pending = new Map();
  const events = [];
  socket.addEventListener("message", (event) => {
    const message = JSON.parse(event.data);
    if (message.id) {
      const callback = pending.get(message.id);
      if (callback) {
        pending.delete(message.id);
        if (message.error) callback.reject(new Error(message.error.message));
        else callback.resolve(message.result);
      }
      return;
    }
    if (
      message.method === "Runtime.exceptionThrown" ||
      message.method === "Log.entryAdded" ||
      message.method === "Runtime.consoleAPICalled"
    ) {
      events.push(message);
    }
  });
  function send(method, params = {}) {
    return new Promise((resolve, reject) => {
      const id = ++sequence;
      pending.set(id, { resolve, reject });
      socket.send(JSON.stringify({ id, method, params }));
    });
  }
  await send("Page.enable");
  await send("Runtime.enable");
  await send("Log.enable");
  await send("DOM.enable");
  await send("Page.navigate", { url: base });
  await sleep(2500);
  const document = await send("DOM.getDocument", { depth: -1 });
  const input = await send("DOM.querySelector", {
    nodeId: document.root.nodeId,
    selector: "#csv-file",
  });
  await send("DOM.setFileInputFiles", {
    files: [matrix],
    nodeId: input.nodeId,
  });
  await send("Runtime.evaluate", {
    expression: "document.getElementById('run-btn').click()",
    returnByValue: true,
  });
  let finalState = null;
  for (let i = 0; i < 180; i += 1) {
    await sleep(1000);
    const stateResponse = await send("Runtime.evaluate", {
      expression: `JSON.stringify({
        status: document.getElementById('status').textContent,
        errors: document.getElementById('status').className,
        hidden: document.getElementById('results').hidden,
        svg: !!document.querySelector('#tree-container svg'),
        title: document.getElementById('tree-title').textContent,
        version: document.getElementById('app-version')?.textContent,
        summary: document.getElementById('summary').innerText,
        search: document.getElementById('search-info').innerText.slice(0, 300)
      })`,
      returnByValue: true,
    });
    const state = JSON.parse(stateResponse.result.value);
    if (state.status.startsWith("Concluído") || state.status.startsWith("Erro")) {
      finalState = state;
      break;
    }
    if (i % 10 === 0) console.log(`aguardando... (${i}s) ${state.status}`);
  }
  console.log("FINAL", JSON.stringify(finalState, null, 2));
  const tabsBeforeResponse = await send("Runtime.evaluate", {
    expression: `(() => {
      document.querySelector('[data-tab="logs"]').click();
      const logs = document.getElementById('logs-content').textContent;
      const logsVisible = !document.getElementById('panel-logs').hidden;
      document.querySelector('[data-tab="timeline"]').click();
      return JSON.stringify({
        logsLength: logs.trim().length,
        logsSample: logs.slice(0, 160),
        logsVisible,
        timelineSvg: !!document.querySelector('#timeline-container svg'),
        timelineVisible: !document.getElementById('panel-timeline').hidden,
        caption: document.getElementById('timeline-caption').textContent
      });
    })()`,
    returnByValue: true,
  });
  const tabsBefore = JSON.parse(tabsBeforeResponse.result.value);
  await sleep(5600);
  const tabsAfterResponse = await send("Runtime.evaluate", {
    expression: `JSON.stringify({
      timelineSvg: !!document.querySelector('#timeline-container svg'),
      caption: document.getElementById('timeline-caption').textContent
    })`,
    returnByValue: true,
  });
  const tabsAfter = JSON.parse(tabsAfterResponse.result.value);
  console.log("ABAS", JSON.stringify({ before: tabsBefore, after: tabsAfter }, null, 2));
  const tabsOk =
    tabsBefore.logsLength > 0 &&
    tabsBefore.logsVisible &&
    tabsBefore.timelineVisible &&
    tabsBefore.timelineSvg &&
    tabsAfter.timelineSvg &&
    tabsAfter.caption !== tabsBefore.caption;
  const problems = events.filter((event) => {
    if (event.method === "Runtime.exceptionThrown") return true;
    if (event.method !== "Log.entryAdded") return false;
    const level = event.params?.entry?.level;
    return level === "error";
  });
  console.log("EVENTOS_ERRO", problems.length);
  for (const event of problems.slice(0, 10)) {
    console.log(JSON.stringify(event).slice(0, 1500));
  }
  if (
    !finalState ||
    !finalState.status.startsWith("Concluído") ||
    finalState.hidden ||
    !finalState.svg ||
    !finalState.version ||
    !finalState.version.includes("alpha 1.1") ||
    !tabsOk
  ) {
    process.exitCode = 1;
  }
} finally {
  if (socket) socket.close();
  edge.kill();
}
