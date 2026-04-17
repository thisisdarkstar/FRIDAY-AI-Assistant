const { app, BrowserWindow } = require('electron');
const log = require('electron-log');

log.transports.file.level = 'info';
log.transports.console.level = 'debug';
log.info('FRIDAY AI starting...');

let mainWindow;

function createWindow() {
  log.info('Creating window...');
  
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 900,
    minHeight: 600,
    backgroundColor: '#0a0e17',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      webSecurity: false,
      allowRunningInsecureContent: true,
      preload: __dirname + '/preload.js',
    },
    title: 'FRIDAY AI',
    show: false
  });

  mainWindow.webContents.session.setPermissionRequestHandler((webContents, permission, callback) => {
    log.info('Permission request:', permission);
    const allowedPermissions = [
      'media',
      'mediaKeySystem',
      'microphone',
      'speechRecognition',
      'speechRecognitionPrivate'
    ];
    callback(allowedPermissions.includes(permission));
  });

  mainWindow.webContents.session.setPermissionCheckHandler((webContents, permission) => {
    log.info('Permission check:', permission);
    return ['media', 'microphone', 'speechRecognition'].includes(permission);
  });

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    log.info('Window ready');
  });

  mainWindow.loadURL('http://localhost:5173').then(() => {
    log.info('Page loaded successfully');
  }).catch((err) => {
    log.error('Failed to load page:', err);
  });

  mainWindow.webContents.on('did-fail-load', (event, errorCode, errorDescription) => {
    log.error('Failed to load:', errorCode, errorDescription);
  });

  mainWindow.webContents.on('console-message', (event, level, message, line, sourceId) => {
    if (level >= 2) { // warnings and errors
      log.warn('Console:', message);
    }
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  log.info('Loading FRIDAY dashboard...');
}

app.commandLine.appendSwitch('js-flags', '--expose-gc --enable-web-speech-api');
app.commandLine.appendSwitch('enable-features', 'WebSpeechAPI,SpeechRecognition');
app.commandLine.appendSwitch('enable-experimental-web-platform-features');
app.commandLine.appendSwitch('allow-file-access-from-files');
app.commandLine.appendSwitch('disable-site-isolation-trials');
app.commandLine.appendSwitch('no-sandbox');
app.commandLine.appendSwitch('disable-gpu-sandbox');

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
