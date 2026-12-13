const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('gameHub', {
  openExternal: (url) => ipcRenderer.invoke('open-external', url)
});