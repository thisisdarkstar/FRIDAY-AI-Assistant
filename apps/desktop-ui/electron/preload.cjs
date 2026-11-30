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
  minimizeWindow: () => {
    ipcRenderer.send('minimize-window');
  },
  maximizeWindow: () => {
    ipcRenderer.send('maximize-window');
  },
  closeWindow: () => {
    ipcRenderer.send('close-window');
  }
});
