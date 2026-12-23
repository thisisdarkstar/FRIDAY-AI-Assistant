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
const overlayWindowsById = new Map();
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

function clampBoundsToArea(bounds, area, padX = 0, padY = 0) {
  const minX = area.x - padX;
  const maxX = area.x + area.width - bounds.width + padX;
  const minY = area.y - padY;
  const maxY = area.y + area.height - bounds.height + padY;
  const x = Math.max(minX, Math.min(maxX, bounds.x));
  const y = Math.max(minY, Math.min(maxY, bounds.y));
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
  // Sized with ~20px margin around the 352x64 pill so rounded shadows never clip at window edges
  const width = 396;
  const height = 104;
  return clampBoundsToArea(
    {
      width,
      height,
      x: Math.round(anchor.centerX - width / 2),
      y: Math.round(anchor.bottomY - height),
    },
    area,
    16,
    14
  );
}

function keepWindowOnTop(win, shouldFocus = false) {
  if (!win || win.isDestroyed()) return;
  try {
    win.setAlwaysOnTop(true, 'screen-saver');
    win.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });
    win.moveTop();
    if (shouldFocus) {
      win.focus();
    }
  } catch (_) {}
}

function applyUiMode(mode) {
  if (!mainWindow || mainWindow.isDestroyed()) return;
  const normalized = mode === 'popup' || mode === 'hud' ? mode : 'capsule';
  currentUiMode = normalized;
  const bounds = getBoundsForMode(normalized);
  mainWindow.setResizable(normalized === 'hud');
  mainWindow.setBounds(bounds);
  keepWindowOnTop(mainWindow, normalized !== 'capsule');
  setTimeout(() => {
    if (mainWindow && !mainWindow.isDestroyed() && mainWindow.isVisible()) {
      keepWindowOnTop(mainWindow, false);
    }
  }, 50);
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
    maximizable: false,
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
  keepWindowOnTop(mainWindow, false);
  mainWindow.on('show', () => {
    keepWindowOnTop(mainWindow, false);
  });
  mainWindow.on('blur', () => {
    if (mainWindow && !mainWindow.isDestroyed() && mainWindow.isVisible()) {
      keepWindowOnTop(mainWindow, false);
    }
  });
  mainWindow.on('maximize', () => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.unmaximize();
      applyUiMode(currentUiMode);
    }
  });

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
    const targetCenter = {
      x: Math.round(b.x + dx + b.width / 2),
      y: Math.round(b.y + dy + b.height / 2),
    };
    const display = screen.getDisplayNearestPoint(targetCenter);
    const padX = currentUiMode === 'capsule' ? 16 : 0;
    const padY = currentUiMode === 'capsule' ? 14 : 0;
    const next = clampBoundsToArea({ ...b, x: b.x + dx, y: b.y + dy }, display.workArea, padX, padY);
    mainWindow.setBounds(next);
    keepWindowOnTop(mainWindow, false);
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

  // Global Voice Toggle (Ctrl+Alt+Space — left-hand friendly, conflict-free)
  try {
    globalShortcut.register('CommandOrControl+Alt+Space', () => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        if (!mainWindow.isVisible()) mainWindow.show();
        mainWindow.focus();
        mainWindow.webContents.send('toggle-voice');
      }
    });
  } catch (err) {
    console.debug('Global Ctrl+Alt+Space shortcut note:', err.message);
  }

  // Global Capsule/Popup Toggle (Ctrl+Alt+F — avoids VS Code Find-in-Files collision)
  try {
    globalShortcut.register('CommandOrControl+Alt+F', () => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        if (!mainWindow.isVisible()) mainWindow.show();
        mainWindow.focus();
        mainWindow.webContents.send('toggle-popup');
      }
    });
  } catch (err) {
    console.debug('Global Ctrl+Alt+F shortcut note:', err.message);
  }

  // Global Region-to-Ask Snip Shortcut (Ctrl+Alt+A — avoids Chrome Search Tabs collision)
  try {
    globalShortcut.register('CommandOrControl+Alt+A', () => {
      openRegionSnip();
    });
  } catch (err) {
    console.debug('Global Ctrl+Alt+A shortcut note:', err.message);
  }

  // Global Show / Hide Capsule Shortcut (Ctrl+Alt+S)
  try {
    globalShortcut.register('CommandOrControl+Alt+S', () => {
      toggleMainWindowVisibility();
    });
  } catch (err) {
    console.debug('Global Ctrl+Alt+S shortcut note:', err.message);
  }

  // Global Emergency Stop Shortcut (Ctrl+Shift+Esc — halts active automation & releases held keys)
  try {
    globalShortcut.register('CommandOrControl+Shift+Escape', () => {
      triggerEmergencyStop('Global Ctrl+Shift+Esc hotkey');
    });
  } catch (err) {
    console.debug('Global Ctrl+Shift+Escape shortcut note:', err.message);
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

function ensureOverlayWindowForDisplay(display) {
  const dispId = display.id;
  const displayBounds = display.bounds;
  const existing = overlayWindowsById.get(dispId);
  if (existing && !existing.isDestroyed()) {
    try {
      const cur = existing.getBounds();
      if (
        cur.x !== displayBounds.x ||
        cur.y !== displayBounds.y ||
        cur.width !== displayBounds.width ||
        cur.height !== displayBounds.height
      ) {
        existing.setResizable(true);
        existing.setBounds(displayBounds);
        existing.setResizable(false);
      }
    } catch (_) {}
    return existing;
  }
  const win = new BrowserWindow({
    x: displayBounds.x,
    y: displayBounds.y,
    width: displayBounds.width,
    height: displayBounds.height,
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
  win.setMenuBarVisibility(false);
  win.setIgnoreMouseEvents(true, { forward: true });
  win.setAlwaysOnTop(true, 'screen-saver');
  win.loadFile(path.join(__dirname, 'overlay.html')).catch((err) => {
    console.error('Failed to load overlay.html:', err);
  });
  win.hide();
  overlayWindowsById.set(dispId, win);
  return win;
}

function resolveOverlayDisplays(payload) {
  if (payload && payload.action === 'border_glow' && Array.isArray(payload.monitors) && payload.monitors.length > 0) {
    const matched = [];
    const seenIds = new Set();
    for (const mon of payload.monitors) {
      const b = mon && mon.bounds;
      if (!b) continue;
      const cx = Math.round((Number(b.left || 0) + Number(b.right || 0)) / 2);
      const cy = Math.round((Number(b.top || 0) + Number(b.bottom || 0)) / 2);
      let dipPt = { x: cx, y: cy };
      try {
        if (typeof screen.screenToDipPoint === 'function') {
          dipPt = screen.screenToDipPoint({ x: cx, y: cy });
        }
      } catch (_) {}
      const disp = screen.getDisplayNearestPoint(dipPt);
      if (disp && !seenIds.has(disp.id)) {
        seenIds.add(disp.id);
        matched.push(disp);
      }
    }
    if (matched.length > 0) return matched;
  }
  return [screen.getPrimaryDisplay()];
}

function clearAllOverlayWindows() {
  for (const win of overlayWindowsById.values()) {
    if (win && !win.isDestroyed()) {
      try {
        win.webContents.send('overlay-command', { action: 'clear' });
        win.hide();
      } catch (_) {}
    }
  }
}

function handleOverlayCommand(payload) {
  if (!payload) return;
  if (overlayHideTimer) {
    clearTimeout(overlayHideTimer);
    overlayHideTimer = null;
  }
  if (payload.action === 'clear') {
    clearAllOverlayWindows();
    return;
  }

  const targetDisplays = resolveOverlayDisplays(payload);
  const targetIds = new Set(targetDisplays.map((d) => d.id));
  for (const [dispId, win] of overlayWindowsById.entries()) {
    if (!targetIds.has(dispId) && win && !win.isDestroyed()) {
      try {
        win.webContents.send('overlay-command', { action: 'clear' });
        win.hide();
      } catch (_) {}
    }
  }

  targetDisplays.forEach((disp) => {
    const win = ensureOverlayWindowForDisplay(disp);
    const scale = disp.scaleFactor || 1;
    const scaledPayload = payload.action === 'border_glow'
      ? payload
      : {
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
    };

    if (win.webContents.isLoading()) {
      win.webContents.once('did-finish-load', sendAndShow);
    } else {
      sendAndShow();
    }
  });

  const duration = Math.max(800, Number(payload.duration_ms) || 5000);
  overlayHideTimer = setTimeout(() => {
    clearAllOverlayWindows();
  }, duration + 150);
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

let mainWindowFadeTimer = null;

function toggleMainWindowVisibility() {
  if (!mainWindow || mainWindow.isDestroyed()) return;
  if (mainWindowFadeTimer) {
    clearInterval(mainWindowFadeTimer);
    mainWindowFadeTimer = null;
  }
  if (mainWindow.isVisible()) {
    let op = mainWindow.getOpacity();
    mainWindowFadeTimer = setInterval(() => {
      if (!mainWindow || mainWindow.isDestroyed()) {
        clearInterval(mainWindowFadeTimer);
        mainWindowFadeTimer = null;
        return;
      }
      op = Math.max(0, op - 0.2);
      mainWindow.setOpacity(op);
      if (op <= 0) {
        clearInterval(mainWindowFadeTimer);
        mainWindowFadeTimer = null;
        mainWindow.hide();
        mainWindow.setOpacity(1);
      }
    }, 18);
  } else {
    mainWindow.setOpacity(0);
    mainWindow.show();
    keepWindowOnTop(mainWindow, true);
    let op = 0;
    mainWindowFadeTimer = setInterval(() => {
      if (!mainWindow || mainWindow.isDestroyed()) {
        clearInterval(mainWindowFadeTimer);
        mainWindowFadeTimer = null;
        return;
      }
      op = Math.min(1, op + 0.2);
      mainWindow.setOpacity(op);
      if (op >= 1) {
        clearInterval(mainWindowFadeTimer);
        mainWindowFadeTimer = null;
      }
    }, 18);
  }
}

async function triggerEmergencyStop(reason = 'Emergency stop') {
  try {
    const headers = { 'Content-Type': 'application/json' };
    try {
      const tokRes = await fetch(`${BACKEND_URL}/api/session/token`);
      if (tokRes.ok) {
        const tokData = await tokRes.json();
        if (tokData && tokData.token) {
          headers['X-Friday-Token'] = tokData.token;
        }
      }
    } catch (_) {}
    await fetch(`${BACKEND_URL}/api/agent/abort`, {
      method: 'POST',
      headers,
      body: JSON.stringify({ reason }),
    });
  } catch (_) {}
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('emergency-stop', { reason });
  }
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
        label: 'Emergency Stop (Ctrl+Shift+Esc)',
        click: () => {
          triggerEmergencyStop('Tray Emergency Stop');
        },
      },
      { type: 'separator' },
      {
        label: 'Show / Hide Capsule (Ctrl+Alt+S)',
        click: () => {
          toggleMainWindowVisibility();
        },
      },
      {
        label: 'Toggle Popup (Ctrl+Alt+F)',
        click: () => {
          if (mainWindow && !mainWindow.isDestroyed()) {
            if (!mainWindow.isVisible()) mainWindow.show();
            mainWindow.focus();
            mainWindow.webContents.send('toggle-popup');
          }
        },
      },
      {
        label: 'Toggle Voice (Ctrl+Alt+Space)',
        click: () => {
          if (mainWindow && !mainWindow.isDestroyed()) {
            if (!mainWindow.isVisible()) mainWindow.show();
            mainWindow.focus();
            mainWindow.webContents.send('toggle-voice');
          }
        },
      },
      {
        label: 'Region-to-Ask (Ctrl+Alt+A)',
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

const gotSingleInstanceLock = app.requestSingleInstanceLock();
if (!gotSingleInstanceLock) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      if (!mainWindow.isVisible()) mainWindow.show();
      mainWindow.focus();
    }
  });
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
