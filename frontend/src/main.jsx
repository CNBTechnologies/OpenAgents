import React, { useEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './styles.css';

function App() {
  const [mode, setMode] = useState('local');
  const [diagnostics, setDiagnostics] = useState(null);
  const [agents, setAgents] = useState([]);
  const [logs, setLogs] = useState([]);
  const [installVersion, setInstallVersion] = useState('latest');
  const [installOutput, setInstallOutput] = useState('');
  const [backupOutput, setBackupOutput] = useState('');
  const [agentName, setAgentName] = useState('');
  const [agentVersion, setAgentVersion] = useState('latest');
  const [agentConfig, setAgentConfig] = useState('workers: 2\nsandbox: true');
  const [backupLabel, setBackupLabel] = useState('daily');
  const [backupSource, setBackupSource] = useState('./runtime/openclaw');

  const token = useMemo(() => localStorage.getItem('openclaw_token'), []);

  const api = async (path, method = 'GET', body) => {
    const response = await fetch(`/api${path}`, {
      method,
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });

    if (!response.ok) {
      const text = await response.text();
      throw new Error(text || `HTTP ${response.status}`);
    }

    return response.json();
  };

  const refresh = async () => {
    const health = await api('/health');
    setMode(health.mode);

    if (!token && health.mode === 'enterprise') {
      setInstallOutput('Enterprise mode requires Bearer token. Call /api/auth/login first.');
      return;
    }

    const [diag, list] = await Promise.all([api('/diagnostics'), api('/agents')]);
    setDiagnostics(diag);
    setAgents(list);
  };

  useEffect(() => {
    refresh().catch((err) => setInstallOutput(`Bootstrap error: ${err.message}`));
  }, []);

  const handleInstall = async () => {
    const out = await api('/install', 'POST', { target_version: installVersion });
    setInstallOutput(JSON.stringify(out, null, 2));
  };

  const handleRepair = async () => {
    const out = await api('/repair', 'POST');
    setInstallOutput(JSON.stringify(out, null, 2));
  };

  const handleUninstall = async () => {
    const out = await api('/uninstall', 'DELETE');
    setInstallOutput(JSON.stringify(out, null, 2));
  };

  const handleSaveAgent = async () => {
    await api('/agents', 'POST', { name: agentName, version: agentVersion, config_yaml: agentConfig });
    await refresh();
  };

  const handleBackup = async () => {
    const out = await api('/backup', 'POST', { label: backupLabel, source_path: backupSource });
    setBackupOutput(JSON.stringify(out, null, 2));
  };

  const startLogs = () => {
    setLogs([]);
    const ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/api/ws/logs`);
    ws.onmessage = (evt) => {
      const item = JSON.parse(evt.data);
      setLogs((prev) => [...prev.slice(-199), `[${item.ts}] ${item.line}`]);
    };
  };

  return (
    <div className="container">
      <h1>OpenClaw Control Panel</h1>
      <div className="grid">
        <div className="card"><h2>Mode</h2><div className="badge">{mode}</div></div>
        <div className="card"><h2>CPU</h2><div>{diagnostics?.resource?.cpu_percent ?? '-'}%</div></div>
        <div className="card"><h2>Memory</h2><div>{diagnostics?.resource?.memory_percent ?? '-'}%</div></div>
        <div className="card"><h2>Available RAM</h2><div>{diagnostics?.resource?.memory_available_mb ?? '-'} MB</div></div>
      </div>

      <div className="row">
        <div className="card">
          <h2>Installation Wizard</h2>
          <input value={installVersion} onChange={(e) => setInstallVersion(e.target.value)} placeholder="latest or version" />
          <div style={{ marginTop: 8, display: 'flex', gap: 8 }}>
            <button onClick={handleInstall}>Install / Upgrade</button>
            <button className="secondary" onClick={handleRepair}>Repair</button>
            <button className="secondary" onClick={handleUninstall}>Uninstall</button>
          </div>
          <pre>{installOutput}</pre>
        </div>
        <div className="card">
          <h2>Agent Management</h2>
          <input value={agentName} onChange={(e) => setAgentName(e.target.value)} placeholder="agent name" />
          <input style={{ marginTop: 8 }} value={agentVersion} onChange={(e) => setAgentVersion(e.target.value)} placeholder="version" />
          <textarea style={{ marginTop: 8 }} rows={6} value={agentConfig} onChange={(e) => setAgentConfig(e.target.value)} />
          <button style={{ marginTop: 8 }} onClick={handleSaveAgent}>Save Agent</button>
          <table className="table" style={{ marginTop: 12 }}>
            <thead><tr><th>Name</th><th>Version</th><th>Status</th></tr></thead>
            <tbody>{agents.map((a) => <tr key={a.id}><td>{a.name}</td><td>{a.version}</td><td>{a.status}</td></tr>)}</tbody>
          </table>
        </div>
      </div>

      <div className="row" style={{ marginTop: 12 }}>
        <div className="card">
          <h2>Logs Viewer (WebSocket)</h2>
          <button onClick={startLogs}>Start Stream</button>
          <pre>{logs.join('\n')}</pre>
        </div>
        <div className="card">
          <h2>Backup Manager</h2>
          <input value={backupLabel} onChange={(e) => setBackupLabel(e.target.value)} placeholder="label" />
          <input style={{ marginTop: 8 }} value={backupSource} onChange={(e) => setBackupSource(e.target.value)} placeholder="source path" />
          <button style={{ marginTop: 8 }} onClick={handleBackup}>Create Backup</button>
          <pre>{backupOutput}</pre>
        </div>
      </div>
    </div>
  );
}

createRoot(document.getElementById('root')).render(<App />);
