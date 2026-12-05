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
let overlayWindow = null;
let overlayHideTimer = null;
let snipWindow = null;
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

  // Global Region-to-Ask Snip Shortcut (Ctrl+Shift+A)
  try {
    globalShortcut.register('CommandOrControl+Shift+A', () => {
      openRegionSnip();
    });
  } catch (err) {
    console.debug('Global Ctrl+Shift+A shortcut note:', err.message);
  }

  ipcMain.on('overlay-command', (_e, payload) => {
    handleOverlayCommand(payload);
  });

  ipcMain.on('start-region-snip', () => {
    openRegionSnip();
  });

  ipcMain.on('region-snip-cancel', () => {
    if (snipWindow && !snipWindow.isDestroyed()) {
      snipWindow.close();
      snipWindow = null;
    }
  });

  ipcMain.on('region-snip-done', (_e, rect) => {
    const display = snipWindow && !snipWindow.isDestroyed()
      ? screen.getDisplayMatching(snipWindow.getBounds())
      : screen.getPrimaryDisplay();
    const scale = display.scaleFactor || 1;
    const originX = display.bounds.x || 0;
    const originY = display.bounds.y || 0;

    if (snipWindow && !snipWindow.isDestroyed()) {
      snipWindow.close();
      snipWindow = null;
    }

    if (!rect || !mainWindow || mainWindow.isDestroyed()) return;
    const physicalRect = {
      x: Math.round((originX + Number(rect.x || 0)) * scale),
      y: Math.round((originY + Number(rect.y || 0)) * scale),
      width: Math.max(12, Math.round(Number(rect.width || 0) * scale)),
      height: Math.max(12, Math.round(Number(rect.height || 0) * scale)),
    };
    if (!mainWindow.isVisible()) mainWindow.show();
    mainWindow.focus();
    mainWindow.webContents.send('region-selected', physicalRect);
  });
}

function ensureOverlayWindow() {
  if (overlayWindow && !overlayWindow.isDestroyed()) return overlayWindow;
  const primary = screen.getPrimaryDisplay();
  const { x, y, width, height } = primary.bounds;
  overlayWindow = new BrowserWindow({
    x,
    y,
    width,
    height,
    frame: false,
    transparent: true,
    hasShadow: false,
    resizable: false,
    movable: false,
    focusable: false,
    skipTaskbar: true,
    alwaysOnTop: true,
    backgroundColor: '#00000000',
    webPreferences: {
      preload: path.join(__dirname, 'preload-overlay.cjs'),
      nodeIntegration: false,
      contextIsolation: true,
    },
  });
  overlayWindow.setMenuBarVisibility(false);
  overlayWindow.setIgnoreMouseEvents(true, { forward: true });
  overlayWindow.setAlwaysOnTop(true, 'screen-saver');
  overlayWindow.loadFile(path.join(__dirname, 'overlay.html')).catch((err) => {
    console.error('Failed to load overlay.html:', err);
  });
  overlayWindow.hide();
  return overlayWindow;
}

function handleOverlayCommand(payload) {
  if (!payload) return;
  const win = ensureOverlayWindow();
  if (overlayHideTimer) {
    clearTimeout(overlayHideTimer);
    overlayHideTimer = null;
  }
  if (payload.action === 'clear') {
    if (!win.isDestroyed()) {
      win.webContents.send('overlay-command', { action: 'clear' });
      win.hide();
    }
    return;
  }

  const primary = screen.getPrimaryDisplay();
  const scale = primary.scaleFactor || 1;
  const scaledPayload = {
    ...payload,
    annotations: (Array.isArray(payload.annotations) ? payload.annotations : []).map((a) => ({
      ...a,
      x: Math.round((Number(a.x) || 0) / scale),
      y: Math.round((Number(a.y) || 0) / scale),
      width: Math.round((Number(a.width) || 96) / scale),
      height: Math.round((Number(a.height) || 44) / scale),
    })),
  };

  const sendAndShow = () => {
    if (win.isDestroyed()) return;
    win.showInactive();
    win.webContents.send('overlay-command', scaledPayload);
    const duration = Math.max(800, Number(payload.duration_ms) || 5000);
    overlayHideTimer = setTimeout(() => {
      if (win && !win.isDestroyed()) {
        win.webContents.send('overlay-command', { action: 'clear' });
        win.hide();
      }
    }, duration + 150);
  };

  if (win.webContents.isLoading()) {
    win.webContents.once('did-finish-load', sendAndShow);
  } else {
    sendAndShow();
  }
}

function openRegionSnip() {
  if (snipWindow && !snipWindow.isDestroyed()) {
    snipWindow.focus();
    return;
  }
  const cursorPt = screen.getCursorScreenPoint();
  const display = screen.getDisplayNearestPoint(cursorPt);
  const { x, y, width, height } = display.bounds;
  snipWindow = new BrowserWindow({
    x,
    y,
    width,
    height,
    frame: false,
    transparent: true,
    hasShadow: false,
    resizable: false,
    movable: false,
    skipTaskbar: true,
    alwaysOnTop: true,
    backgroundColor: '#00000000',
    webPreferences: {
      preload: path.join(__dirname, 'preload-overlay.cjs'),
      nodeIntegration: false,
      contextIsolation: true,
    },
  });
  snipWindow.setMenuBarVisibility(false);
  snipWindow.setAlwaysOnTop(true, 'screen-saver');
  snipWindow.loadFile(path.join(__dirname, 'snip.html')).catch((err) => {
    console.error('Failed to load snip.html:', err);
  });
  snipWindow.on('closed', () => {
    snipWindow = null;
  });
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
        label: 'Region-to-Ask (Ctrl+Shift+A)',
        click: () => {
          openRegionSnip();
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
