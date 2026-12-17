const { app, BrowserWindow, ipcMain, dialog, net } = require('electron');
const path = require('path');
const crypto = require('crypto');
const os = require('os');
const fs = require('fs/promises');
const fsConstants = require('fs').constants;
const AdmZip = require('adm-zip');

const MOD_EXTENSIONS = new Set(['.zip', '.7z', '.rar']);
const MAX_MOD_BYTES = 500 * 1024 * 1024;
const MAX_ZIP_ENTRIES = 5000;
const MAX_UNPACKED_BYTES = 300 * 1024 * 1024;
function modsDirectory() { return path.join(app.getPath('userData'), 'mods'); }
function deploymentFile() { return path.join(app.getPath('userData'), 'mod-deployments.json'); }
function gameFoldersFile() { return path.join(app.getPath('userData'), 'game-folders.json'); }
function cheatsDirectory() { return path.join(app.getPath('userData'), 'cheats'); }
async function readGameFolders() { try { const data = JSON.parse(await fs.readFile(gameFoldersFile(), 'utf8')); return data && typeof data === 'object' && !Array.isArray(data) ? data : {}; } catch { return {}; } }
async function saveGameFolder(appId, folder) { if (!/^\d+$/.test(String(appId || ''))) return; const folders = await readGameFolders(); folders[String(appId)] = folder; await fs.writeFile(gameFoldersFile(), JSON.stringify(folders, null, 2), 'utf8'); }
function disabledDirectory(id) { return path.join(app.getPath('userData'), 'disabled-mods', id); }
async function readDeployments() { try { const data = JSON.parse(await fs.readFile(deploymentFile(), 'utf8')); return Array.isArray(data) ? data : []; } catch { return []; } }
async function writeDeployments(items) { await fs.writeFile(deploymentFile(), JSON.stringify(items, null, 2), 'utf8'); }
function deploymentId(name, folder) { return crypto.createHash('sha256').update(name + '\\0' + folder).digest('hex').slice(0, 24); }
async function ensureModsDirectory() { await fs.mkdir(modsDirectory(), { recursive: true }); }
function safeModName(name) {
  const base = path.basename(String(name || 'mod')).replace(/[^a-zA-Z0-9._ -]/g, '_').slice(0, 100);
  return base || 'mod';
}
function steamRoots() {
  const home = os.homedir();
  const candidates = process.platform === 'win32'
    ? [path.join(process.env['PROGRAMFILES(X86)'] || 'C:\\Program Files (x86)', 'Steam'), path.join(process.env.PROGRAMFILES || 'C:\\Program Files', 'Steam'), 'C:\\Steam']
    : process.platform === 'darwin'
      ? [path.join(home, 'Library/Application Support/Steam')]
      : [path.join(home, '.steam/steam'), path.join(home, '.local/share/Steam'), '/usr/share/steam'];
  return [...new Set(candidates.map(p => path.resolve(p)))];
}
async function findSteamGame(appId) {
  if (!/^\d+$/.test(String(appId || ''))) throw new Error('ID Steam non valido.');
  const roots = steamRoots();
  const libraries = new Set(roots);
  for (const root of roots) {
    const vdf = path.join(root, 'steamapps', 'libraryfolders.vdf');
    try {
      const content = await fs.readFile(vdf, 'utf8');
      for (const match of content.matchAll(/"path"\s+"((?:\\.|[^"])*)"/g)) {
        const library = match[1].replace(/\\\\/g, path.sep).replace(/\\/g, path.sep);
        if (path.isAbsolute(library)) libraries.add(path.resolve(library));
      }
    } catch {}
  }
  for (const library of libraries) {
    const manifest = path.join(library, 'steamapps', 'appmanifest_' + appId + '.acf');
    try {
      const content = await fs.readFile(manifest, 'utf8');
      const match = content.match(/"installdir"\s+"([^"]+)"/i);
      if (!match) continue;
      const folder = path.resolve(library, 'steamapps', 'common', match[1]);
      const stat = await fs.stat(folder);
      if (stat.isDirectory()) return { found: true, folder, appId: String(appId) };
    } catch {}
  }
  return { found: false, folder: null, appId: String(appId) };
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
    const name = safeModName(path.basename(sourcePath));
    let target = path.join(modsDirectory(), name);
    if (path.resolve(target) === path.resolve(sourcePath)) throw new Error('Il file è già nella libreria.');
    let n = 1;
    while (true) {
      try { await fs.access(target); target = path.join(modsDirectory(), path.parse(name).name + '-' + n++ + ext); }
      catch { break; }
    }
    await fs.copyFile(sourcePath, target);
    return { name: path.basename(target), size: stat.size };
  });
  ipcMain.handle('choose-mod-files', async () => {
    const choice = await dialog.showOpenDialog({
      title: 'Scegli gli archivi delle mod',
      buttonLabel: 'Importa nella libreria',
      properties: ['openFile', 'multiSelections'],
      filters: [{ name: 'Archivi mod', extensions: ['zip', '7z', 'rar'] }]
    });
    if (choice.canceled || !choice.filePaths.length) return { canceled: true, imported: [], errors: [] };
    await ensureModsDirectory();
    const imported = [], errors = [];
    for (const sourcePath of choice.filePaths) {
      try {
        const ext = path.extname(sourcePath).toLowerCase();
        if (!MOD_EXTENSIONS.has(ext)) throw new Error('Formato non supportato.');
        const stat = await fs.stat(sourcePath);
        if (!stat.isFile() || stat.size <= 0 || stat.size > MAX_MOD_BYTES) throw new Error('File vuoto o superiore a 500 MB.');
        const name = safeModName(path.basename(sourcePath));
        if (path.resolve(path.join(modsDirectory(), name)) === path.resolve(sourcePath)) throw new Error('File già presente nella libreria.');
        let target = path.join(modsDirectory(), name), n = 1;
        while (true) {
          try { await fs.access(target); target = path.join(modsDirectory(), path.parse(name).name + '-' + n++ + ext); }
          catch { break; }
        }
        await fs.copyFile(sourcePath, target);
        imported.push({ name: path.basename(target), size: stat.size });
      } catch (error) {
        errors.push({ file: path.basename(sourcePath), message: error.message || 'Importazione non riuscita.' });
      }
    }
    return { canceled: false, imported, errors };
  });
  ipcMain.handle('list-mods', async () => {
    await ensureModsDirectory();
    const entries = await fs.readdir(modsDirectory(), { withFileTypes: true });
    const files = [];
    for (const entry of entries) if (entry.isFile() && MOD_EXTENSIONS.has(path.extname(entry.name).toLowerCase())) {
      const stat = await fs.stat(path.join(modsDirectory(), entry.name));
      files.push({ name: entry.name, size: stat.size });
    }
    const deployments = await readDeployments();
    return files.sort((a,b) => a.name.localeCompare(b.name)).map(file => ({ ...file, deployments: deployments.filter(d => d.archive === file.name).map(d => ({ id: d.id, folder: d.folder, enabled: d.enabled, installed: d.files.length })) }));
  });
  ipcMain.handle('remove-mod', async (_event, name) => {
    if (typeof name !== 'string' || path.basename(name) !== name) throw new Error('Nome file non valido.');
    if (!MOD_EXTENSIONS.has(path.extname(name).toLowerCase())) throw new Error('Formato non valido.');
    const deployments = await readDeployments();
    if (deployments.some(d => d.archive === name)) throw new Error('Prima disinstalla questa mod dai giochi.');
    await fs.rm(path.join(modsDirectory(), name), { force: true });
    return true;
  });
  ipcMain.handle('search-steam-games', async (_event, query) => {
    const term = String(query || '').trim().slice(0, 120);
    if (!term) return [];
    const headers = { 'User-Agent': 'Game-Hub-Unlimited/1.0' };
    if (/^\d+$/.test(term)) {
      const detailsResponse = await net.fetch('https://store.steampowered.com/api/appdetails?appids=' + encodeURIComponent(term) + '&l=italian', { headers });
      if (detailsResponse.ok) {
        const details = await detailsResponse.json();
        const appDetails = details[term];
        if (appDetails && appDetails.success && appDetails.data) {
          return [{ id: term, name: String(appDetails.data.name || ('Steam App ' + term)), url: 'https://store.steampowered.com/app/' + encodeURIComponent(term) + '/' }];
        }
      }
    }
    const url = 'https://store.steampowered.com/api/storesearch/?term=' + encodeURIComponent(term) + '&l=italian&cc=it';
    const response = await net.fetch(url, { headers });
    if (!response.ok) throw new Error('Steam non disponibile (HTTP ' + response.status + ').');
    const data = await response.json();
    return (Array.isArray(data.items) ? data.items : []).slice(0, 20).map(item => ({
      id: String(item.id), name: String(item.name || ''),
      url: 'https://store.steampowered.com/app/' + encodeURIComponent(item.id) + '/'
    }));
  });
  ipcMain.handle('find-steam-game', async (_event, appId) => findSteamGame(appId));
  ipcMain.handle('import-cheat-file', async () => {
    const choice = await dialog.showOpenDialog({
      title: 'Importa un file cheat RetroArch',
      buttonLabel: 'Importa cheat',
      properties: ['openFile'],
      filters: [{ name: 'RetroArch cheat files', extensions: ['cht'] }]
    });
    if (choice.canceled || !choice.filePaths[0]) return { canceled: true };
    const source = choice.filePaths[0];
    const stat = await fs.stat(source);
    if (!stat.isFile() || stat.size <= 0 || stat.size > 10 * 1024 * 1024) throw new Error('File .cht vuoto o troppo grande (limite 10 MB).');
    const content = await fs.readFile(source, 'utf8');
    if (!/^cheats\s*=\s*\d+/mi.test(content) || !/^cheat\d+_code\s*=/mi.test(content)) throw new Error('File non riconosciuto: serve un file cheat RetroArch .cht valido.');
    const safeName = path.basename(source).replace(/[^a-zA-Z0-9._ -]/g, '_').slice(0, 100);
    await fs.mkdir(cheatsDirectory(), { recursive: true });
    let target = path.join(cheatsDirectory(), safeName), n = 1;
    while (true) {
      try { await fs.access(target); target = path.join(cheatsDirectory(), path.parse(safeName).name + '-' + n++ + '.cht'); }
      catch { break; }
    }
    await fs.copyFile(source, target);
    return { canceled: false, name: path.basename(target), size: stat.size, entries: Number((content.match(/^cheat\d+_code\s*=/gmi) || []).length) };
  });
  ipcMain.handle('list-cheat-files', async () => {
    await fs.mkdir(cheatsDirectory(), { recursive: true });
    const entries = await fs.readdir(cheatsDirectory(), { withFileTypes: true });
    const files = [];
    for (const entry of entries) if (entry.isFile() && path.extname(entry.name).toLowerCase() === '.cht') {
      const stat = await fs.stat(path.join(cheatsDirectory(), entry.name));
      files.push({ name: entry.name, size: stat.size });
    }
    return files.sort((a, b) => a.name.localeCompare(b.name));
  });
  ipcMain.handle('export-cheat-file', async (_event, name) => {
    if (typeof name !== 'string' || path.basename(name) !== name || path.extname(name).toLowerCase() !== '.cht') throw new Error('Nome file cheat non valido.');
    const source = path.join(cheatsDirectory(), name);
    const content = await fs.readFile(source, 'utf8');
    if (!/^cheats\s*=\s*\d+/mi.test(content) || !/^cheat\d+_code\s*=/mi.test(content)) throw new Error('Il file cheat non è valido.');
    const choice = await dialog.showOpenDialog({
      title: 'Seleziona la cartella Cheats di RetroArch',
      buttonLabel: 'Esporta qui',
      properties: ['openDirectory', 'createDirectory']
    });
    if (choice.canceled || !choice.filePaths[0]) return { canceled: true };
    const destination = path.join(choice.filePaths[0], name);
    try { await fs.access(destination); throw new Error('Esiste già un file con questo nome: nessun file è stato sovrascritto.'); }
    catch (err) { if (err.code !== 'ENOENT') throw err; }
    await fs.copyFile(source, destination, fsConstants.COPYFILE_EXCL);
    return { canceled: false, destination };
  });

  ipcMain.handle('install-mod', async (_event, name, appId) => {
    if (typeof name !== 'string' || path.basename(name) !== name || path.extname(name).toLowerCase() !== '.zip') {
      throw new Error('Per l’installazione automatica è supportato solo ZIP.');
    }
    const archivePath = path.join(modsDirectory(), name);
    await fs.access(archivePath);
    let gameFolder = null;
    let folderSource = '';
    if (appId) {
      const detected = await findSteamGame(appId);
      if (detected.found) { gameFolder = detected.folder; folderSource = 'Steam'; }
      if (!gameFolder) {
        const savedFolders = await readGameFolders();
        const saved = savedFolders[String(appId)];
        if (saved) {
          try {
            const stat = await fs.stat(saved);
            if (stat.isDirectory()) { gameFolder = path.resolve(saved); folderSource = 'cartella salvata'; }
          } catch {}
        }
      }
    }
    if (!gameFolder) {
      const choice = await dialog.showOpenDialog({
        title: 'Seleziona la cartella del gioco (verrà ricordata)',
        buttonLabel: 'Usa questa cartella',
        properties: ['openDirectory', 'createDirectory']
      });
      if (choice.canceled || !choice.filePaths[0]) return { canceled: true };
      gameFolder = path.resolve(choice.filePaths[0]);
      await saveGameFolder(appId, gameFolder);
      folderSource = 'selezionata e salvata';
    }
    const confirm = await dialog.showMessageBox({
      type: 'warning', buttons: ['Annulla', 'Installa'], defaultId: 0, cancelId: 0,
      title: 'Conferma installazione mod',
      message: 'Installare questa mod nella cartella del gioco?',
      detail: 'Destinazione (' + folderSource + '): ' + gameFolder + '\\nI file esistenti non verranno sovrascritti. La cartella scelta viene ricordata per le prossime mod di questo gioco. Installa solo mod da fonti affidabili e verifica che siano compatibili.'
    });
    if (confirm.response !== 1) return { canceled: true };
    const zip = new AdmZip(archivePath);
    const entries = zip.getEntries();
    if (!entries.length || entries.length > MAX_ZIP_ENTRIES) throw new Error('Archivio vuoto o con troppi elementi.');
    // Rimuove un'unica cartella contenitore ZIP, ma conserva cartelle note come Data, BepInEx e Mods.
    const normalized = entries.map(entry => ({ entry, raw: String(entry.entryName || '').replace(/\\/g, '/') }));
    const filePaths = normalized.filter(x => !x.entry.isDirectory).map(x => x.raw.split('/').filter(Boolean));
    const first = filePaths.map(parts => parts[0]).filter(Boolean);
    const wrapper = first.length && first.every(x => x === first[0]) ? first[0] : '';
    const knownRoots = new Set(['BepInEx','MelonLoader','Mods','Mod','Data','Content','StreamingAssets','Plugins','plugins','scripts','Script','Scripts','config','Configs','Assets','Resources','Packages','Paks','GameData']);
    const stripWrapper = !!wrapper && !knownRoots.has(wrapper) && filePaths.every(parts => parts.length > 1);
    let expanded = 0;
    const planned = [];
    for (const item of normalized) {
      const entry = item.entry;
      const raw = stripWrapper && item.raw.startsWith(wrapper + '/') ? item.raw.slice(wrapper.length + 1) : item.raw;
      if (!raw || raw.startsWith('/') || /^[a-zA-Z]:/.test(raw)) throw new Error('Archivio non valido: percorso assoluto.');
      const parts = raw.split('/').filter(Boolean);
      if (parts.some(part => part === '..' || part === '.')) throw new Error('Archivio non valido: percorso non consentito.');
      if (!parts.length) continue;
      const destination = path.resolve(gameFolder, ...parts);
      if (destination !== gameFolder && !destination.startsWith(gameFolder + path.sep)) throw new Error('Archivio non valido: percorso fuori dalla cartella del gioco.');
      if (entry.isDirectory) { planned.push({ entry, destination, directory: true }); continue; }
      const size = Number(entry.header && entry.header.size || 0);
      expanded += size;
      if (size < 0 || expanded > MAX_UNPACKED_BYTES) throw new Error('La mod supera il limite di estrazione di 300 MB.');
      planned.push({ entry, destination, directory: false });
    }
    const files = planned.filter(x => !x.directory);
    async function rejectSymlinkParents(destination) {
      let current = gameFolder;
      const relative = path.relative(gameFolder, path.dirname(destination));
      for (const part of relative.split(path.sep).filter(Boolean)) {
        current = path.join(current, part);
        try {
          const stat = await fs.lstat(current);
          if (stat.isSymbolicLink() || !stat.isDirectory()) throw new Error('Installazione interrotta: la destinazione contiene un collegamento o un percorso non sicuro.');
        } catch (err) {
          if (err.code !== 'ENOENT') throw err;
          break;
        }
      }
    }
    for (const item of files) {
      await rejectSymlinkParents(item.destination);
      try { await fs.access(item.destination); throw new Error('Installazione interrotta: esiste già un file chiamato ' + path.basename(item.destination) + '. Nessun file è stato sovrascritto.'); }
      catch (err) { if (err.code !== 'ENOENT') throw err; }
    }
    const created = [];
    try {
      for (const item of planned) {
        if (item.directory) { await fs.mkdir(item.destination, { recursive: true }); continue; }
        await fs.mkdir(path.dirname(item.destination), { recursive: true });
        const data = item.entry.getData();
        await fs.writeFile(item.destination, data, { flag: 'wx' });
        created.push(item.destination);
      }
    } catch (err) {
      for (const file of created.reverse()) await fs.rm(file, { force: true }).catch(() => {});
      throw err;
    }
    const deployments = await readDeployments();
    const id = deploymentId(name, gameFolder);
    if (deployments.some(d => d.id === id)) { for (const file of created.reverse()) await fs.rm(file, { force: true }).catch(() => {}); throw new Error('Questa mod risulta già installata in questo gioco.'); }
    deployments.push({ id, archive: name, folder: gameFolder, enabled: true, files: created.map(file => path.relative(gameFolder, file)) });
    await writeDeployments(deployments);
    return { canceled: false, installed: created.length, folder: gameFolder, deploymentId: id, strippedWrapper: stripWrapper, note: 'File copiati sul disco; compatibilità e percorso richiesto dipendono dal gioco e dalla mod.' };
  });
  ipcMain.handle('set-mod-enabled', async (_event, id, enabled) => {
    if (typeof id !== 'string' || !/^[a-f0-9]{24}$/.test(id) || typeof enabled !== 'boolean') throw new Error('Richiesta non valida.');
    const deployments = await readDeployments(); const d = deployments.find(x => x.id === id); if (!d) throw new Error('Installazione mod non trovata.');
    if (d.enabled === enabled) return { enabled };
    const backup = disabledDirectory(id);
    for (const rel of d.files) {
      if (path.isAbsolute(rel) || rel.split(/[\\\\/]/).includes('..')) throw new Error('Manifest mod non valido.');
      const original = path.resolve(d.folder, rel); if (!original.startsWith(path.resolve(d.folder) + path.sep)) throw new Error('Percorso mod non valido.');
      const stored = path.resolve(backup, rel);
      if (enabled) {
        try { await fs.access(original); throw new Error('Impossibile riattivare: esiste già un file nella cartella del gioco.'); } catch (e) { if (e.code !== 'ENOENT') throw e; }
        await fs.mkdir(path.dirname(original), { recursive: true }); await fs.mkdir(path.dirname(stored), { recursive: true });
        await fs.rename(stored, original);
      } else {
        await fs.access(original); await fs.mkdir(path.dirname(stored), { recursive: true }); await fs.rename(original, stored);
      }
    }
    d.enabled = enabled; await writeDeployments(deployments); return { enabled };
  });
  ipcMain.handle('uninstall-mod-deployment', async (_event, id) => {
    if (typeof id !== 'string' || !/^[a-f0-9]{24}$/.test(id)) throw new Error('Richiesta non valida.');
    const deployments = await readDeployments(); const d = deployments.find(x => x.id === id); if (!d) throw new Error('Installazione mod non trovata.');
    for (const rel of d.files) {
      if (path.isAbsolute(rel) || rel.split(/[\\\\/]/).includes('..')) throw new Error('Manifest mod non valido.');
      const original = path.resolve(d.folder, rel); const stored = path.resolve(disabledDirectory(id), rel);
      if (!original.startsWith(path.resolve(d.folder) + path.sep)) throw new Error('Percorso mod non valido.');
      await fs.rm(d.enabled ? original : stored, { force: true });
    }
    await fs.rm(disabledDirectory(id), { recursive: true, force: true });
    await writeDeployments(deployments.filter(x => x.id !== id)); return true;
  });
  createWindow();
  app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
