/**
 * FRIDAY Desktop HUD - Electron Floating Capsule & Minimal Popup Shell.
 * Defaults to a compact, frameless, transparent, always-on-top capsule at bottom-center
 * (zero click-through bugs, zero interference with desktop windows) and dynamically expands
 * into a minimal popup card or full HUD on toggle.
 */

const { app, BrowserWindow, globalShortcut, ipcMain, screen, Tray, Menu, session } = require('electron');
const path = require('path');
const fs = require('fs');

// Audio & WebSpeech Chromium flags for frictionless microphone access
app.commandLine.appendSwitch('enable-features', 'WebSpeechAPI');
app.commandLine.appendSwitch('use-fake-ui-for-media-stream');
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');

let mainWindow = null;
let tray = null;
let currentUiMode = 'capsule';
const BACKEND_URL = process.env.FRIDAY_URL || 'http://127.0.0.1:9999';

function getBoundsForMode(mode) {
  const display = mainWindow && !mainWindow.isDestroyed()
    ? screen.getDisplayMatching(mainWindow.getBounds())
    : screen.getPrimaryDisplay();
  const area = display.workArea;

  if (mode === 'popup') {
    const width = 440;
    const height = Math.min(580, area.height - 32);
    return {
      width,
      height,
      x: Math.round(area.x + (area.width - width) / 2),
      y: Math.round(area.y + area.height - height - 16),
    };
  }

  if (mode === 'hud') {
    const width = Math.min(1280, Math.floor(area.width * 0.85));
    const height = Math.min(840, Math.floor(area.height * 0.88));
    return {
      width,
      height,
      x: Math.round(area.x + (area.width - width) / 2),
      y: Math.round(area.y + (area.height - height) / 2),
    };
  }

  // Default: compact floating capsule at bottom-center
  const width = 368;
  const height = 88;
  return {
    width,
    height,
    x: Math.round(area.x + (area.width - width) / 2),
    y: Math.round(area.y + area.height - height - 16),
  };
}

function applyUiMode(mode) {
  if (!mainWindow || mainWindow.isDestroyed()) return;
  const normalized = mode === 'popup' || mode === 'hud' ? mode : 'capsule';
  currentUiMode = normalized;
  const bounds = getBoundsForMode(normalized);
  mainWindow.setResizable(normalized === 'hud');
  mainWindow.setAlwaysOnTop(normalized !== 'hud', 'floating');
  mainWindow.setBounds(bounds, true);
}

function createWindow() {
  const initialBounds = getBoundsForMode('capsule');

  mainWindow = new BrowserWindow({
    width: initialBounds.width,
    height: initialBounds.height,
    x: initialBounds.x,
    y: initialBounds.y,
    frame: false,
    transparent: true,
    hasShadow: false,
    resizable: false,
    skipTaskbar: true,
    alwaysOnTop: true,
    backgroundColor: '#00000000',
    title: 'FRIDAY AI Assistant',
    webPreferences: {
      preload: path.join(__dirname, 'preload.cjs'),
      nodeIntegration: false,
      contextIsolation: true,
    },
  });

  mainWindow.setMenuBarVisibility(false);
  mainWindow.setAlwaysOnTop(true, 'floating');

  // Load backend server URL (falls back to built static dist if server is starting)
  mainWindow.loadURL(BACKEND_URL).catch(() => {
    mainWindow.loadFile(path.join(__dirname, '..', 'dist', 'index.html')).catch((err) => {
      console.error('Failed to load FRIDAY UI:', err);
    });
  });

  ipcMain.on('set-ui-mode', (_e, mode) => {
    applyUiMode(mode);
  });

  ipcMain.on('minimize-window', () => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      applyUiMode('capsule');
    }
  });

  ipcMain.on('maximize-window', () => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      applyUiMode(currentUiMode === 'hud' ? 'popup' : 'hud');
    }
  });

  ipcMain.on('close-window', () => {
    if (mainWindow && !mainWindow.isDestroyed()) mainWindow.hide();
  });

  // Global Voice Toggle (Alt+Space)
  try {
    globalShortcut.register('Alt+Space', () => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        if (!mainWindow.isVisible()) mainWindow.show();
        mainWindow.focus();
        mainWindow.webContents.send('toggle-voice');
      }
    });
  } catch (err) {
    console.debug('Global Alt+Space shortcut note:', err.message);
  }

  // Global Capsule/Popup Toggle (Ctrl+Shift+F)
  try {
    globalShortcut.register('CommandOrControl+Shift+F', () => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        if (!mainWindow.isVisible()) mainWindow.show();
        mainWindow.focus();
        mainWindow.webContents.send('toggle-popup');
      }
    });
  } catch (err) {
    console.debug('Global Ctrl+Shift+F shortcut note:', err.message);
  }
}

function createTray() {
  try {
    const iconPath = path.join(__dirname, '..', 'public', 'vite.svg');
    if (!fs.existsSync(iconPath)) return;
    tray = new Tray(iconPath);
    const contextMenu = Menu.buildFromTemplate([
      { label: 'FRIDAY AI Assistant', enabled: false },
      { type: 'separator' },
      {
        label: 'Toggle Popup (Ctrl+Shift+F)',
        click: () => {
          if (mainWindow && !mainWindow.isDestroyed()) {
            if (!mainWindow.isVisible()) mainWindow.show();
            mainWindow.focus();
            mainWindow.webContents.send('toggle-popup');
          }
        },
      },
      {
        label: 'Toggle Voice (Alt+Space)',
        click: () => {
          if (mainWindow && !mainWindow.isDestroyed()) {
            if (!mainWindow.isVisible()) mainWindow.show();
            mainWindow.focus();
            mainWindow.webContents.send('toggle-voice');
          }
        },
      },
      { type: 'separator' },
      {
        label: 'Quit',
        click: () => {
          app.quit();
        },
      },
    ]);
    tray.setToolTip('FRIDAY AI Assistant');
    tray.setContextMenu(contextMenu);
    tray.on('click', () => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        if (mainWindow.isVisible()) {
          mainWindow.webContents.send('toggle-popup');
        } else {
          mainWindow.show();
          mainWindow.focus();
        }
      }
    });
  } catch (err) {
    console.debug('Tray setup note:', err.message);
  }
}

app.whenReady().then(() => {
  // Grant microphone and media permissions without OS prompts
  session.defaultSession.setPermissionRequestHandler((_webContents, permission, callback) => {
    if (permission === 'media' || permission === 'microphone') {
      return callback(true);
    }
    callback(false);
  });
  session.defaultSession.setPermissionCheckHandler((_webContents, permission) => {
    if (permission === 'media' || permission === 'microphone') {
      return true;
    }
    return false;
  });

  createWindow();
  createTray();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('will-quit', () => {
  globalShortcut.unregisterAll();
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});
