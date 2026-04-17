const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  log: (message) => console.log('[Electron]', message),
  getVersion: () => process.versions.electron,
});