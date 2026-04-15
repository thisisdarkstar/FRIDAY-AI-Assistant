const { app, BrowserWindow } = require('electron');
const path = require('path');
const log = require('electron-log');

log.transports.file.level = 'info';
log.info('FRIDAY AI starting...');

let mainWindow;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 900,
    minHeight: 600,
    backgroundColor: '#0a0e17',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true
    },
    title: 'FRIDAY AI',
    show: false
  });

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    log.info('Window ready');
  });

  mainWindow.loadURL('http://localhost:5173');

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  log.info('Loading FRIDAY dashboard...');
}

app.whenReady().then(() => {
  log.info('App ready');
  createWindow();
});

app.on('window-all-closed', () => {
  app.quit();
});

process.on('uncaughtException', (error) => {
  log.error('Uncaught Exception:', error);
});