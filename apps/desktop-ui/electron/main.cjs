/**
 * FRIDAY Desktop HUD - Electron Floating Capsule & Minimal Popup Shell.
 * Defaults to a compact, frameless, transparent, always-on-top capsule at bottom-center
 * (zero click-through bugs, zero interference with desktop windows) and dynamically expands
 * into a minimal popup card or full HUD on toggle.
 */

const { app, BrowserWindow, globalShortcut, ipcMain, screen, Tray, Menu, session, nativeImage } = require('electron');
const { exec } = require('child_process');
const path = require('path');
const fs = require('fs');

// Audio & WebSpeech Chromium flags for frictionless microphone access
app.commandLine.appendSwitch('enable-features', 'WebSpeechAPI');
app.commandLine.appendSwitch('use-fake-ui-for-media-stream');
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');

let mainWindow = null;
let tray = null;
let currentUiMode = 'capsule';
let capsuleAnchor = null; // { centerX, bottomY }
const BACKEND_URL = process.env.FRIDAY_URL || 'http://127.0.0.1:9999';

function getPosFile() {
  return path.join(app.getPath('userData'), 'capsule-pos.json');
}

function loadCapsuleAnchor() {
  try {
    const p = getPosFile();
    if (fs.existsSync(p)) {
      const data = JSON.parse(fs.readFileSync(p, 'utf8'));
      if (typeof data.centerX === 'number' && typeof data.bottomY === 'number') {
        capsuleAnchor = data;
      }
    }
  } catch (_) {}
}

function saveCapsuleAnchor() {
  if (!capsuleAnchor) return;
  try {
    fs.writeFileSync(getPosFile(), JSON.stringify(capsuleAnchor), 'utf8');
  } catch (_) {}
}

function clampBoundsToArea(bounds, area) {
  const x = Math.max(area.x, Math.min(area.x + area.width - bounds.width, bounds.x));
  const y = Math.max(area.y, Math.min(area.y + area.height - bounds.height, bounds.y));
  return { ...bounds, x: Math.round(x), y: Math.round(y) };
}

function getBoundsForMode(mode) {
  const display = mainWindow && !mainWindow.isDestroyed()
    ? screen.getDisplayMatching(mainWindow.getBounds())
    : screen.getPrimaryDisplay();
  const area = display.workArea;

  const anchor = capsuleAnchor || {
    centerX: Math.round(area.x + area.width / 2),
    bottomY: Math.round(area.y + area.height - 16),
  };

  if (mode === 'popup') {
    const width = 440;
    const height = Math.min(580, area.height - 32);
    return clampBoundsToArea(
      {
        width,
        height,
        x: Math.round(anchor.centerX - width / 2),
        y: Math.round(anchor.bottomY - height),
      },
      area
    );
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

  // Default: compact floating capsule anchored at user's chosen position
  const width = 368;
  const height = 88;
  return clampBoundsToArea(
    {
      width,
      height,
      x: Math.round(anchor.centerX - width / 2),
      y: Math.round(anchor.bottomY - height),
    },
    area
  );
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
    icon: path.join(__dirname, 'friday.ico'),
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

  ipcMain.on('move-window-by', (_e, delta) => {
    if (!mainWindow || mainWindow.isDestroyed() || currentUiMode === 'hud') return;
    const dx = Math.round(Number(delta && delta.dx) || 0);
    const dy = Math.round(Number(delta && delta.dy) || 0);
    if (dx === 0 && dy === 0) return;
    const b = mainWindow.getBounds();
    const display = screen.getDisplayMatching(b);
    const next = clampBoundsToArea({ ...b, x: b.x + dx, y: b.y + dy }, display.workArea);
    mainWindow.setBounds(next);
    capsuleAnchor = {
      centerX: Math.round(next.x + next.width / 2),
      bottomY: Math.round(next.y + next.height),
    };
    saveCapsuleAnchor();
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

  // Global Voice Toggle (Ctrl+Shift+Space — avoids Alt+Space collisions)
  try {
    globalShortcut.register('CommandOrControl+Shift+Space', () => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        if (!mainWindow.isVisible()) mainWindow.show();
        mainWindow.focus();
        mainWindow.webContents.send('toggle-voice');
      }
    });
  } catch (err) {
    console.debug('Global Ctrl+Shift+Space shortcut note:', err.message);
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

function quitFridayAll() {
  const backendPid = process.env.FRIDAY_BACKEND_PID;
  if (backendPid && /^\d+$/.test(backendPid)) {
    try {
      if (process.platform === 'win32') {
        exec(`taskkill /PID ${backendPid} /T /F`, () => {});
      } else {
        process.kill(Number(backendPid), 'SIGTERM');
      }
    } catch (_) {}
  }
  app.quit();
}

function createTray() {
  try {
    const iconPath = path.join(__dirname, 'tray-icon.png');
    if (!fs.existsSync(iconPath)) {
      console.warn('Tray icon not found at:', iconPath);
      return;
    }
    const icon = nativeImage.createFromPath(iconPath).resize({ width: 18, height: 18 });
    tray = new Tray(icon);
    const contextMenu = Menu.buildFromTemplate([
      { label: 'FRIDAY AI Assistant', enabled: false },
      { type: 'separator' },
      {
        label: 'Show / Hide Capsule',
        click: () => {
          if (mainWindow && !mainWindow.isDestroyed()) {
            if (mainWindow.isVisible()) {
              mainWindow.hide();
            } else {
              mainWindow.show();
              mainWindow.focus();
            }
          }
        },
      },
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
        label: 'Toggle Voice (Ctrl+Shift+Space)',
        click: () => {
          if (mainWindow && !mainWindow.isDestroyed()) {
            if (!mainWindow.isVisible()) mainWindow.show();
            mainWindow.focus();
            mainWindow.webContents.send('toggle-voice');
          }
        },
      },
      {
        label: 'Reload UI',
        click: () => {
          if (mainWindow && !mainWindow.isDestroyed()) {
            mainWindow.loadURL(BACKEND_URL).catch(() => {});
          }
        },
      },
      { type: 'separator' },
      {
        label: 'Quit FRIDAY',
        click: () => {
          quitFridayAll();
        },
      },
    ]);
    tray.setToolTip('FRIDAY AI Assistant');
    tray.setContextMenu(contextMenu);
    tray.on('click', () => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        if (!mainWindow.isVisible()) {
          mainWindow.show();
          mainWindow.focus();
        } else {
          mainWindow.webContents.send('toggle-popup');
        }
      }
    });
  } catch (err) {
    console.debug('Tray setup note:', err.message);
  }
}

app.whenReady().then(() => {
  loadCapsuleAnchor();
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
