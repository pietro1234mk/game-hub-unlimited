const { contextBridge, ipcRenderer, webUtils } = require('electron');
contextBridge.exposeInMainWorld('gameHub', {
  importMod: (file) => ipcRenderer.invoke('import-mod', webUtils.getPathForFile(file)),
  listMods: () => ipcRenderer.invoke('list-mods'),
  removeMod: (name) => ipcRenderer.invoke('remove-mod', name),
  installMod: (name, appId) => ipcRenderer.invoke('install-mod', name, appId),
  findSteamGame: (appId) => ipcRenderer.invoke('find-steam-game', appId)
});
