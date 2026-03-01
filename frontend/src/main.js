const state = { mode: 'local', diagnostics: null, agents: [], logs: [] };

const api = async (path, method = 'GET', body) => {
  const response = await fetch(`/api${path}`, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
};

const render = () => {
  document.querySelector('#app').innerHTML = `
    <div class="container">
      <h1>OpenClaw Control Panel</h1>
      <div class="grid">
        <div class="card"><h2>Mode</h2><div class="badge">${state.mode}</div></div>
        <div class="card"><h2>CPU</h2><div>${state.diagnostics?.resource?.cpu_percent ?? '-'}%</div></div>
        <div class="card"><h2>Memory</h2><div>${state.diagnostics?.resource?.memory_percent ?? '-'}%</div></div>
        <div class="card"><h2>Available RAM</h2><div>${state.diagnostics?.resource?.memory_available_mb ?? '-'} MB</div></div>
      </div>

      <div class="row">
        <div class="card">
          <h2>Installation Wizard</h2>
          <input id="installVersion" placeholder="latest or version" value="latest" />
          <div style="margin-top:8px;display:flex;gap:8px;">
            <button id="btnInstall">Install / Upgrade</button>
            <button class="secondary" id="btnRepair">Repair</button>
            <button class="secondary" id="btnUninstall">Uninstall</button>
          </div>
          <pre id="installOutput"></pre>
        </div>
        <div class="card">
          <h2>Agent Management</h2>
          <input id="agentName" placeholder="agent name" />
          <input id="agentVersion" placeholder="version" value="latest" style="margin-top:8px;" />
          <textarea id="agentConfig" rows="6" style="margin-top:8px;">workers: 2
sandbox: true</textarea>
          <button id="btnSaveAgent" style="margin-top:8px;">Save Agent</button>
          <table class="table" style="margin-top:12px;">
            <thead><tr><th>Name</th><th>Version</th><th>Status</th></tr></thead>
            <tbody>${state.agents.map(a => `<tr><td>${a.name}</td><td>${a.version}</td><td>${a.status}</td></tr>`).join('')}</tbody>
          </table>
        </div>
      </div>

      <div class="row" style="margin-top:12px;">
        <div class="card">
          <h2>Logs Viewer (WebSocket)</h2>
          <button id="btnLogs">Start Stream</button>
          <pre>${state.logs.join('\n')}</pre>
        </div>
        <div class="card">
          <h2>Backup Manager</h2>
          <input id="backupLabel" placeholder="label" value="daily" />
          <input id="backupSource" placeholder="source path" value="./runtime/openclaw" style="margin-top:8px;" />
          <button id="btnBackup" style="margin-top:8px;">Create Backup</button>
          <pre id="backupOutput"></pre>
        </div>
      </div>
    </div>`;

  wire();
};

const refresh = async () => {
  const health = await api('/health');
  state.mode = health.mode;
  state.diagnostics = await api('/diagnostics');
  state.agents = await api('/agents');
  render();
};

const wire = () => {
  document.querySelector('#btnInstall').onclick = async () => {
    const out = await api('/install', 'POST', { target_version: document.querySelector('#installVersion').value });
    document.querySelector('#installOutput').textContent = JSON.stringify(out, null, 2);
  };
  document.querySelector('#btnRepair').onclick = async () => {
    const out = await api('/repair', 'POST');
    document.querySelector('#installOutput').textContent = JSON.stringify(out, null, 2);
  };
  document.querySelector('#btnUninstall').onclick = async () => {
    const out = await api('/uninstall', 'DELETE');
    document.querySelector('#installOutput').textContent = JSON.stringify(out, null, 2);
  };
  document.querySelector('#btnSaveAgent').onclick = async () => {
    await api('/agents', 'POST', {
      name: document.querySelector('#agentName').value,
      version: document.querySelector('#agentVersion').value,
      config_yaml: document.querySelector('#agentConfig').value,
    });
    await refresh();
  };
  document.querySelector('#btnLogs').onclick = () => {
    state.logs = [];
    const ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/api/ws/logs`);
    ws.onmessage = evt => {
      const item = JSON.parse(evt.data);
      state.logs.push(`[${item.ts}] ${item.line}`);
      render();
    };
  };
  document.querySelector('#btnBackup').onclick = async () => {
    const out = await api('/backup', 'POST', {
      label: document.querySelector('#backupLabel').value,
      source_path: document.querySelector('#backupSource').value,
    });
    document.querySelector('#backupOutput').textContent = JSON.stringify(out, null, 2);
  };
};

refresh().catch(err => {
  document.querySelector('#app').innerHTML = `<pre>Bootstrap error: ${err.message}</pre>`;
});
