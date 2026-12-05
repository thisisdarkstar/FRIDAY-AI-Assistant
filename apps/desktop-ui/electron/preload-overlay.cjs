const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('overlayAPI', {
  onCommand: (callback) => {
    ipcRenderer.removeAllListeners('overlay-command');
    ipcRenderer.on('overlay-command', (_e, payload) => callback(payload));
  },
});

contextBridge.exposeInMainWorld('snipAPI', {
  submitRegion: (rect) => ipcRenderer.send('region-snip-done', rect),
  cancel: () => ipcRenderer.send('region-snip-cancel'),
});
