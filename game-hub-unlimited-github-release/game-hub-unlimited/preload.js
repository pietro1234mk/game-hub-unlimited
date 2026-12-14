const { contextBridge, ipcRenderer, webUtils } = require('electron');
contextBridge.exposeInMainWorld('gameHub', {
  importMod: (file) => ipcRenderer.invoke('import-mod', webUtils.getPathForFile(file)),
  listMods: () => ipcRenderer.invoke('list-mods'),
  removeMod: (name) => ipcRenderer.invoke('remove-mod', name),
  installMod: (name) => ipcRenderer.invoke('install-mod', name)
});
