const { app, BrowserWindow } = require('electron');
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

  // Handle ALL permissions (including microphone for speech recognition)
  mainWindow.webContents.session.setPermissionRequestHandler((webContents, permission, callback) => {
    // Allow all permissions for speech recognition
    const allowedPermissions = [
      'media',
      'speechRecognition', 
      'notifications',
      'geolocation',
      'fullscreen',
      'midi',
      'pointerLock'
    ];
    if (allowedPermissions.includes(permission)) {
      callback(true);
    } else {
      callback(true); // Allow all for testing
    }
  });

  // Also set default permissions
  mainWindow.webContents.session.setPermissionCheckHandler((webContents, permission) => {
    return true; // Allow all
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