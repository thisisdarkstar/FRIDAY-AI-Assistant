const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  toggleVoiceMode: (callback) => {
    ipcRenderer.removeAllListeners('toggle-voice');
    ipcRenderer.on('toggle-voice', () => callback());
  },
  onTogglePopup: (callback) => {
    ipcRenderer.removeAllListeners('toggle-popup');
    ipcRenderer.on('toggle-popup', () => callback());
  },
  setUiMode: (mode) => {
    ipcRenderer.send('set-ui-mode', mode);
  },
  moveWindowBy: (dx, dy) => {
    ipcRenderer.send('move-window-by', { dx, dy });
  },
  minimizeWindow: () => {
    ipcRenderer.send('minimize-window');
  },
  maximizeWindow: () => {
    ipcRenderer.send('maximize-window');
  },
  closeWindow: () => {
    ipcRenderer.send('close-window');
  },
  sendOverlayCommand: (payload) => {
    ipcRenderer.send('overlay-command', payload);
  },
  startRegionSnip: () => {
    ipcRenderer.send('start-region-snip');
  },
  onRegionSelected: (callback) => {
    ipcRenderer.removeAllListeners('region-selected');
    ipcRenderer.on('region-selected', (_e, rect) => callback(rect));
  }
});
