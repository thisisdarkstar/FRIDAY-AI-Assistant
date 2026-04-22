const { app, BrowserWindow } = require('electron');
const http = require('http');
const log = require('electron-log');

process.env.ELECTRON_DISABLE_SECURITY_WARNINGS = 'true';

log.transports.file.level = 'info';
log.transports.console.level = 'debug';
log.info('FRIDAY AI starting...');

const FLASK_URL = 'http://localhost:5173';
let mainWindow;
let _loadRetryCount = 0;
const MAX_LOAD_RETRIES = 5;

function waitForFlask(maxAttempts = 30, intervalMs = 500) {
  return new Promise((resolve) => {
    let attempts = 0;
    const check = () => {
      attempts++;
      const req = http.get(`${FLASK_URL}/api/system`, (res) => {
        if (res.statusCode === 200) {
          res.resume();
          resolve(true);
        } else {
          res.resume();
          retry();
        }
      });
      req.on('error', retry);
      req.setTimeout(1000, () => { req.destroy(); retry(); });
    };
    const retry = () => {
      if (attempts < maxAttempts) {
        setTimeout(check, intervalMs);
      } else {
        log.warn('Flask not ready after all retries — loading anyway');
        resolve(false);
      }
    };
    check();
  });
}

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
    show: false,
  });

  mainWindow.webContents.session.setPermissionRequestHandler((webContents, permission, callback) => {
    log.info('Permission request:', permission);
    const allowed = ['media', 'mediaKeySystem', 'microphone', 'speechRecognition', 'speechRecognitionPrivate'];
    callback(allowed.includes(permission));
  });

  mainWindow.webContents.session.setPermissionCheckHandler((webContents, permission) => {
    return ['media', 'microphone', 'speechRecognition'].includes(permission);
  });

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    log.info('Window ready');
  });

  // Wait for Flask before loading, then retry on failure.
  waitForFlask().then(() => {
    _loadRetryCount = 0;
    mainWindow.loadURL(FLASK_URL)
      .then(() => log.info('Page loaded successfully'))
      .catch((err) => log.error('Failed to load page:', err));
  });

  mainWindow.webContents.on('did-fail-load', (event, errorCode, errorDescription) => {
    log.error('Page load failed:', errorCode, errorDescription);
    if (_loadRetryCount < MAX_LOAD_RETRIES) {
      _loadRetryCount++;
      log.info(`Retrying page load (attempt ${_loadRetryCount})...`);
      setTimeout(() => {
        mainWindow.loadURL(FLASK_URL).catch(err => log.error('Retry failed:', err));
      }, 1500);
    } else {
      log.error('Max load retries reached. Flask may not be running.');
    }
  });

  mainWindow.webContents.on('console-message', (event, level, message) => {
    if (level >= 2) log.warn('Console:', message);
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
    app.quit();
  });

  log.info('Waiting for FRIDAY server...');
}

// Web Speech API: only the WebSpeechAPI feature flag is valid in Chromium.
// SpeechRecognition is NOT a Chromium feature name. The old --js-flags entry
// with --enable-web-speech-api is not a V8 flag and was breaking the switch.
app.commandLine.appendSwitch('enable-features', 'WebSpeechAPI');
app.commandLine.appendSwitch('enable-experimental-web-platform-features');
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
