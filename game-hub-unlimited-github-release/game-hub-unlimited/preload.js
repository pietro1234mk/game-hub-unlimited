const { contextBridge, ipcRenderer, webUtils } = require('electron');
contextBridge.exposeInMainWorld('gameHub', {
  importMod: (file) => ipcRenderer.invoke('import-mod', webUtils.getPathForFile(file)),
  chooseModFiles: () => ipcRenderer.invoke('choose-mod-files'),
  listMods: () => ipcRenderer.invoke('list-mods'),
  removeMod: (name) => ipcRenderer.invoke('remove-mod', name),
  installMod: (name, appId) => ipcRenderer.invoke('install-mod', name, appId),
  findSteamGame: (appId) => ipcRenderer.invoke('find-steam-game', appId),
  searchSteamGames: (query) => ipcRenderer.invoke('search-steam-games', query),
  importCheatFile: () => ipcRenderer.invoke('import-cheat-file'),
  listCheatFiles: () => ipcRenderer.invoke('list-cheat-files'),
  exportCheatFile: (name) => ipcRenderer.invoke('export-cheat-file', name),
  setModEnabled: (id, enabled) => ipcRenderer.invoke('set-mod-enabled', id, enabled),
  uninstallModDeployment: (id) => ipcRenderer.invoke('uninstall-mod-deployment', id)
});
