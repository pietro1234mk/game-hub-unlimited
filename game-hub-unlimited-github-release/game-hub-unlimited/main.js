const { app, BrowserWindow, ipcMain, shell } = require('electron');
const path = require('path');
const fs = require('fs/promises');

const MOD_EXTENSIONS = new Set(['.zip', '.7z', '.rar']);
const MAX_MOD_BYTES = 500 * 1024 * 1024;
function modsDirectory() { return path.join(app.getPath('userData'), 'mods'); }
async function ensureModsDirectory() { await fs.mkdir(modsDirectory(), { recursive: true }); }
function safeModName(name) {
  const base = path.basename(String(name || 'mod')).replace(/[^a-zA-Z0-9._ -]/g, '_').slice(0, 100);
  return base || 'mod';
}
function createWindow() {
  const win = new BrowserWindow({
    width: 1180, height: 850, minWidth: 760, minHeight: 620,
    backgroundColor: '#080c16',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true, nodeIntegration: false, sandbox: true
    }
  });
  win.loadFile('index.html');
}
app.whenReady().then(() => {
  ipcMain.handle('import-mod', async (_event, sourcePath) => {
    if (typeof sourcePath !== 'string' || !path.isAbsolute(sourcePath)) throw new Error('Percorso file non valido.');
    const ext = path.extname(sourcePath).toLowerCase();
    if (!MOD_EXTENSIONS.has(ext)) throw new Error('Formato non supportato. Usa ZIP, 7Z o RAR.');
    const stat = await fs.stat(sourcePath);
    if (!stat.isFile() || stat.size <= 0 || stat.size > MAX_MOD_BYTES) throw new Error('Il file è vuoto o supera il limite di 500 MB.');
    await ensureModsDirectory();
    let name = safeModName(path.basename(sourcePath));
    let target = path.join(modsDirectory(), name);
    if (target === sourcePath) throw new Error('Il file è già nella libreria.');
    let n = 1;
    while (true) {
      try { await fs.access(target); target = path.join(modsDirectory(), path.parse(name).name + '-' + n++ + ext); }
      catch { break; }
    }
    await fs.copyFile(sourcePath, target, fs.constants.COPYFILE_EXCL);
    return { name: path.basename(target), size: stat.size };
  });
  ipcMain.handle('list-mods', async () => {
    await ensureModsDirectory();
    const entries = await fs.readdir(modsDirectory(), { withFileTypes: true });
    const files = [];
    for (const entry of entries) if (entry.isFile() && MOD_EXTENSIONS.has(path.extname(entry.name).toLowerCase())) {
      const stat = await fs.stat(path.join(modsDirectory(), entry.name));
      files.push({ name: entry.name, size: stat.size });
    }
    return files.sort((a,b) => a.name.localeCompare(b.name));
  });
  ipcMain.handle('remove-mod', async (_event, name) => {
    if (typeof name !== 'string' || path.basename(name) !== name) throw new Error('Nome file non valido.');
    const target = path.join(modsDirectory(), name);
    if (!MOD_EXTENSIONS.has(path.extname(name).toLowerCase())) throw new Error('Formato non valido.');
    await fs.rm(target, { force: true });
    return true;
  });
  createWindow();
  app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
