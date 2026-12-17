(() => {
  const $ = id => document.getElementById(id);
  const tab = document.createElement('button');
  tab.dataset.tab = 'steamtools'; tab.textContent = '🛠️ Steam Tools';
  document.querySelector('.tabs').insertBefore(tab, document.querySelector('[data-tab="favs"]'));
  const panel = document.createElement('section');
  panel.id = 'steamtools'; panel.className = 'panel'; panel.hidden = true;
  panel.innerHTML = '<h2>🛠️ Steam Tools</h2><p class="small">Strumenti per trovare la cartella dei giochi Steam, aprire le funzioni ufficiali e controllare i file di gioco.</p>' +
    '<div class="row"><input id="steamAppId" class="search" placeholder="ID Steam del gioco (es. 620)" inputmode="numeric"><button id="steamDetect" class="primary">RILEVA GIOCO</button></div>' +
    '<div id="steamDetectStatus" class="notice">Inserisci l’AppID Steam. Il rilevamento legge le librerie Steam locali; non modifica i file.</div>' +
    '<div class="grid">' +
    '<article class="card"><span class="tag">Steam ufficiale</span><h3>Download e aggiornamenti</h3><p>Apri la pagina ufficiale del client Steam.</p><a class="source-link" href="https://store.steampowered.com/about/" target="_blank" rel="noopener noreferrer">Apri Steam</a></article>' +
    '<article class="card"><span class="tag">Steam ufficiale</span><h3>Workshop</h3><p>Cerca mod e contenuti creati dalla community Steam.</p><a id="steamWorkshop" class="source-link" href="https://steamcommunity.com/workshop/" target="_blank" rel="noopener noreferrer">Apri Workshop</a></article>' +
    '<article class="card"><span class="tag">Gestione libreria</span><h3>Cartelle Steam</h3><p>Gestisci le cartelle di archiviazione dalle impostazioni del client.</p><a class="source-link" href="https://help.steampowered.com/" target="_blank" rel="noopener noreferrer">Assistenza Steam</a></article></div>' +
    '<h2>🧰 Altri strumenti</h2><div class="grid">' +
    '<article class="card"><span class="tag">Mod manager</span><h3>Vortex Tools</h3><p>Gestore di mod di Nexus Mods. Scarica Vortex solo dal sito ufficiale e controlla i requisiti del gioco.</p><a class="source-link" href="https://www.nexusmods.com/about/vortex/" target="_blank" rel="noopener noreferrer">Sito ufficiale Vortex</a></article>' +
    '<article class="card"><span class="tag">Scripting</span><h3>Lua Tools</h3><p>Documentazione ufficiale Lua. Questa sezione non esegue script scaricati da fonti sconosciute.</p><a class="source-link" href="https://www.lua.org/manual/5.4/" target="_blank" rel="noopener noreferrer">Manuale Lua</a></article>' +
    '<article class="card"><span class="tag">Riparazione</span><h3>Fix Game</h3><p>Steam → Libreria → clic destro sul gioco → Proprietà → File installati → Verifica integrità dei file.</p><a class="source-link" href="https://help.steampowered.com/" target="_blank" rel="noopener noreferrer">Guida Steam</a></article>' +
    '<article class="card"><span class="tag">Compatibilità</span><h3>OnlineFix</h3><p>Non integriamo patch che aggirano DRM, licenze o protezioni multiplayer. Usa versioni ufficiali e servizi autorizzati.</p><span class="small">Non disponibile nell’app.</span></article></div>';
  document.querySelector('main').append(panel);
  // Hub dei provider: collegamenti ufficiali, senza installazioni silenziose o attivazioni simulate.
  const engineHub = document.createElement('section');
  engineHub.className = 'cheat-intro';
  engineHub.id = 'engineHub';
  engineHub.innerHTML = '<h2>🧩 UNIVERSAL CHEAT LAB · APP E MOTORI</h2><p class="small">Unisce in un solo pannello trainer, gestori di mod, database di codici e strumenti per emulatori. Ogni motore mantiene le proprie funzioni e compatibilità: il laboratorio sceglie la soluzione adatta al gioco, senza fingere che un singolo cheat funzioni ovunque. L’installazione resta manuale e richiede il tuo consenso.</p>' +
    '<div class="row"><input id="engineSearch" class="search" placeholder="Cerca un motore o provider…"><button id="engineSearchBtn" class="primary">CERCA</button></div>' +
    '<div id="engineCards" class="grid"></div><p class="small">Il laboratorio combina cataloghi e profili, ma non esiste un cheat universale valido per ogni gioco. GAME HUB non esegue trainer di terze parti in automatico e non aggira anti-cheat o protezioni multiplayer.</p>';
  panel.insertBefore(engineHub, panel.children[1] || null);
  const engineProviders = [
    {name:'WeMod',type:'Trainer per giochi supportati',url:'https://www.wemod.com/',description:'Trainer per titoli PC supportati, soprattutto single-player. La compatibilità dipende dal gioco e dalla sua versione.'},
    {name:'PLITCH',type:'Trainer per giochi supportati',url:'https://www.plitch.com/',description:'Catalogo di trainer e modifiche per giochi supportati; alcune funzioni richiedono account o abbonamento.'},
    {name:'Cheat Happens / Aurora',type:'Trainer e app desktop',url:'https://www.cheathappens.com/',description:'Servizio di trainer e applicazione Aurora per titoli supportati. Verifica requisiti, costi e compatibilità sul sito ufficiale.'},
    {name:'Cheat Engine',type:'Strumento avanzato per giochi offline',url:'https://www.cheatengine.org/',description:'Strumento avanzato di analisi e modifica per uso legittimo in giochi offline/single-player. Non usarlo con multiplayer o anti-cheat; scarica solo dal sito ufficiale.'},
    {name:'FLiNG Trainer',type:'Trainer per giochi supportati',url:'https://flingtrainer.com/',description:'Catalogo di trainer indipendenti per alcuni giochi PC. Controlla sempre versione, provenienza e compatibilità; GAME HUB non avvia né installa trainer esterni.'},
    {name:'Nexus Mods / Vortex',type:'Gestore e catalogo mod',url:'https://www.nexusmods.com/about/vortex/',description:'Gestore di mod e catalogo Nexus Mods per giochi compatibili.'},
    {name:'Mod Organizer 2',type:'Gestore di mod',url:'https://www.modorganizer.org/',description:'Gestore di mod, usato soprattutto con alcuni giochi Bethesda. Controlla la compatibilità del titolo.'},
    {name:'Thunderstore / r2modman',type:'Mod manager',url:'https://thunderstore.io/',description:'Catalogo e gestore di mod per giochi supportati, tramite Thunderstore e r2modman.'},
    {name:'CurseForge',type:'Mod manager e catalogo',url:'https://www.curseforge.com/',description:'Mod e modpack per giochi supportati, tra cui Minecraft.'},
    {name:'Steam Workshop',type:'Mod della community Steam',url:'https://steamcommunity.com/workshop/',description:'Contenuti della community per i giochi che integrano Steam Workshop.'},
    {name:'RetroArch / Libretro',type:'Cheat per emulatori retrò',url:'https://github.com/libretro/libretro-database',description:'Database pubblico di codici per sistemi retrò supportati; serve l’emulatore e il core corretti.'},
    {name:'GameBanana',type:'Mod e contenuti community',url:'https://gamebanana.com/',description:'Portale community con mod e contenuti per diversi giochi. Controlla autore, commenti e requisiti.'},
    {name:'Mod DB',type:'Database di mod',url:'https://www.moddb.com/',description:'Archivio di mod, total conversion e contenuti community per giochi PC.'}
  ];
  function renderEngineProviders(query='') {
    const root = document.getElementById('engineCards');
    if (!root) return;
    root.replaceChildren();
    const q = query.trim().toLocaleLowerCase();
    const matches = engineProviders.filter(p => (p.name+' '+p.type+' '+p.description).toLocaleLowerCase().includes(q));
    if (!matches.length) { root.textContent = 'Nessun provider trovato.'; return; }
    matches.forEach(provider => {
      const card = document.createElement('article'); card.className = 'card';
      const tag = document.createElement('span'); tag.className = 'tag'; tag.textContent = provider.type;
      const title = document.createElement('h3'); title.textContent = provider.name;
      const desc = document.createElement('p'); desc.textContent = provider.description;
      const link = document.createElement('a'); link.className = 'source-link'; link.href = provider.url;
      link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = 'APRI SITO UFFICIALE';
      card.append(tag, title, desc, link); root.append(card);
    });
  }
  renderEngineProviders();
  document.getElementById('engineSearchBtn').addEventListener('click', () => renderEngineProviders(document.getElementById('engineSearch').value));
  document.getElementById('engineSearch').addEventListener('keydown', e => { if (e.key === 'Enter') renderEngineProviders(e.currentTarget.value); });
  tab.addEventListener('click', () => switchTab('steamtools'));
  $('steamDetect').addEventListener('click', async () => {
    const id = $('steamAppId').value.trim(), status = $('steamDetectStatus');
    if (!/^\d+$/.test(id)) { status.textContent = 'Inserisci un AppID Steam numerico valido.'; return; }
    if (!window.gameHub?.findSteamGame) { status.textContent = 'Rilevamento locale disponibile nella versione desktop.'; return; }
    status.textContent = 'Controllo le librerie Steam…';
    try { const result = await window.gameHub.findSteamGame(id); status.textContent = result.found ? 'Gioco trovato! Cartella: ' + result.folder : 'Gioco non trovato nelle librerie Steam rilevate. Controlla AppID e libreria.'; }
    catch (e) { status.textContent = 'Rilevamento non riuscito: ' + (e.message || 'errore'); }
  });
  $('steamAppId').addEventListener('keydown', e => { if (e.key === 'Enter') $('steamDetect').click(); });
  $('steamWorkshop').addEventListener('click', e => { const id = $('steamAppId').value.trim(); if (/^\d+$/.test(id)) e.currentTarget.href = 'https://steamcommunity.com/app/' + encodeURIComponent(id) + '/workshop/'; });

  const cheatsPanel = $('cheats');
  const searchArea = document.createElement('div'); searchArea.className = 'cheat-intro';
  searchArea.innerHTML = '<strong>🎯 CHEAT FINDER</strong><p class="small">Cerca un gioco: GAME HUB usa integrazioni specifiche quando esistono (codici e comandi nativi) e segnala chiaramente quando una categoria richiede una soluzione esterna. Non esiste un trucco universale valido per ogni gioco.</p>' +
    '<div class="row"><input id="cheatPicker" class="search" placeholder="Cerca un gioco (es. Minecraft, Batman Arkham Asylum)…" autocomplete="off"><button id="cheatPickerSearch" class="primary">CERCA GIOCO</button></div>' +
    '<div id="cheatPickerResults" class="grid"></div><div id="cheatCatalogue" hidden><div class="detail-head"><h2 id="cheatPickedTitle">Cheat</h2><button id="cheatShowButton" class="install-button">CHEAT</button></div><div id="cheatCards" class="grid"></div></div>';
  cheatsPanel.prepend(searchArea);
  // CHEAT ENGINE HUB: gestore locale di profili e compatibilità dichiarata.
  // I toggle modificano solo il profilo salvato: non intervengono sulla memoria del gioco.
  const profileHub = document.createElement('section');
  profileHub.className = 'cheat-intro';
  profileHub.id = 'cheatEngineHub';
  profileHub.innerHTML = '<h2>⚙️ UNIVERSAL CHEAT LAB · PROFILI</h2><p class="small">Crea un profilo per ogni gioco e tieni insieme le opzioni che vuoi usare. Le caselle salvano solo preferenze del profilo: non sono interruttori di trucchi attivi nel gioco. L’attivazione avviene solo tramite codici, menu o integrazioni native realmente supportate.</p>' +
    '<div class="row"><input id="profileGameName" class="search" placeholder="Nome gioco per il profilo"><button id="profileCreate" class="primary">CREA PROFILO</button></div>' +
    '<div id="profileStatus" class="notice">Nessun profilo selezionato.</div><div id="profileOptions" class="grid"></div>';
  searchArea.append(profileHub);

  // Libreria reale di file cheat RetroArch (.cht): importa, conserva ed esporta
  // nella cartella Cheats scelta dall'utente. L'attivazione si completa in RetroArch.
  const retroArchHub = document.createElement('section');
  retroArchHub.className = 'cheat-intro';
  retroArchHub.id = 'retroArchCheatLibrary';
  retroArchHub.innerHTML = '<h2>🎮 RETROARCH · LIBRERIA CHEAT</h2><p class="small">Importa file .cht compatibili con RetroArch, conservali nella libreria di GAME HUB ed esportali nella cartella Cheats dell’emulatore. GAME HUB controlla il formato, ma non può verificare ogni codice né attivarlo dentro l’emulatore.</p><div class="row"><button id="importRetroCheat" class="primary">IMPORTA FILE .CHT</button><button id="refreshRetroCheats" class="install-button">AGGIORNA ELENCO</button></div><div id="retroCheatStatus" class="notice">Nessun file caricato in questa sessione.</div><div id="retroCheatFiles" class="grid"></div>';
  searchArea.append(retroArchHub);
  async function renderRetroCheatFiles() {
    const root = document.getElementById('retroCheatFiles');
    const status = document.getElementById('retroCheatStatus');
    root.replaceChildren();
    if (!window.gameHub?.listCheatFiles) {
      status.textContent = 'Questa funzione richiede la versione desktop aggiornata.';
      return;
    }
    try {
      const files = await window.gameHub.listCheatFiles();
      if (!files.length) { status.textContent = 'Libreria vuota. Importa un file .cht ottenuto da una fonte affidabile.'; return; }
      status.textContent = files.length + ' file .cht nella libreria locale.';
      files.forEach(file => {
        const card = document.createElement('article'); card.className = 'card';
        const tag = document.createElement('span'); tag.className = 'tag'; tag.textContent = 'RETROARCH · .CHT';
        const h = document.createElement('h3'); h.textContent = file.name;
        const p = document.createElement('p'); p.textContent = (file.size / 1024).toFixed(1) + ' KB · file conservato sul PC';
        const b = document.createElement('button'); b.className = 'install-button'; b.textContent = 'ESPORTA IN RETROARCH';
        b.addEventListener('click', async () => {
          b.disabled = true; b.textContent = 'ESPORTAZIONE…';
          try {
            const result = await window.gameHub.exportCheatFile(file.name);
            if (result.canceled) { b.textContent = 'ANNULLATO'; }
            else { b.textContent = 'ESPORTATO'; status.textContent = 'File esportato. In RetroArch apri Quick Menu → Cheats → Load Cheat File (Replace).'; }
          } catch (error) { b.textContent = 'RIPROVA'; status.textContent = error.message || 'Esportazione non riuscita.'; }
          finally { b.disabled = false; }
        });
        card.append(tag, h, p, b); root.append(card);
      });
    } catch (error) { status.textContent = error.message || 'Impossibile leggere la libreria cheat.'; }
  }
  document.getElementById('importRetroCheat').addEventListener('click', async () => {
    const status = document.getElementById('retroCheatStatus');
    try {
      const result = await window.gameHub.importCheatFile();
      if (result.canceled) { status.textContent = 'Importazione annullata.'; return; }
      status.textContent = 'Importato ' + result.name + ' · ' + result.entries + ' voci cheat rilevate. Controlla sistema, regione e versione del gioco.';
      await renderRetroCheatFiles();
    } catch (error) { status.textContent = error.message || 'Importazione non riuscita.'; }
  });
  document.getElementById('refreshRetroCheats').addEventListener('click', renderRetroCheatFiles);
  renderRetroCheatFiles();

  const profileOptions = [
    'God Mode','Noclip','Vita infinita','One-Shot Kill','Soldi infiniti',
    'Gemme infinite','Tempo infinito','Risorse illimitate','Sblocca armi','Sblocca tutto'
  ];
  const profileStoreKey = 'ghu-cheat-profiles-v1';
  let activeProfileGame = '';
  function readProfiles() {
    try { return JSON.parse(localStorage.getItem(profileStoreKey) || '{}'); }
    catch { return {}; }
  }
  function writeProfiles(profiles) {
    try { localStorage.setItem(profileStoreKey, JSON.stringify(profiles)); return true; }
    catch { return false; }
  }
  function renderProfile() {
    const root = document.getElementById('profileOptions');
    const status = document.getElementById('profileStatus');
    root.replaceChildren();
    if (!activeProfileGame) { status.textContent = 'Scrivi il nome del gioco e premi CREA PROFILO.'; return; }
    const profiles = readProfiles();
    const profile = profiles[activeProfileGame] || { options: {}, updatedAt: null };
    status.textContent = 'Profilo salvato: ' + activeProfileGame + ' · ' + (profile.updatedAt ? 'modificato ' + new Date(profile.updatedAt).toLocaleString() : 'nuovo profilo');
    profileOptions.forEach(option => {
      const card = document.createElement('article'); card.className = 'card';
      const label = document.createElement('label'); label.style.display = 'flex'; label.style.gap = '10px'; label.style.alignItems = 'center';
      const input = document.createElement('input'); input.type = 'checkbox'; input.checked = !!profile.options[option];
      const text = document.createElement('span'); text.textContent = option + ' · ' + (input.checked ? 'NEL PROFILO: ON' : 'NEL PROFILO: OFF');
      input.addEventListener('change', () => {
        const latest = readProfiles();
        const current = latest[activeProfileGame] || { options: {} };
        current.options = current.options || {};
        current.options[option] = input.checked;
        current.updatedAt = new Date().toISOString();
        latest[activeProfileGame] = current;
        const saved = writeProfiles(latest);
        text.textContent = option + ' · ' + (input.checked ? 'NEL PROFILO: ON' : 'NEL PROFILO: OFF');
        status.textContent = saved ? 'Profilo salvato. Queste opzioni sono preferenze del profilo, non trucchi attivi nel gioco.' : 'Impossibile salvare il profilo in questo ambiente.';
      });
      label.append(input, text); card.append(label); root.append(card);
    });
  }
  document.getElementById('profileCreate').addEventListener('click', () => {
    const name = document.getElementById('profileGameName').value.trim();
    if (!name) { document.getElementById('profileStatus').textContent = 'Inserisci il nome del gioco.'; return; }
    activeProfileGame = name;
    const profiles = readProfiles();
    if (!profiles[name]) profiles[name] = { options: {}, updatedAt: new Date().toISOString() };
    writeProfiles(profiles);
    renderProfile();
  });
  document.getElementById('profileGameName').addEventListener('keydown', e => {
    if (e.key === 'Enter') document.getElementById('profileCreate').click();
  });
  const standardCheats = [
    ['God Mode','Invincibilità totale. Nessun danno ricevuto da nemici, trappole o cadute.'],
    ['Noclip / Attraversa Muri','Passa attraverso muri, pavimenti e oggetti solidi.'],
    ['Vita Infinita','HP sempre al massimo, dove il gioco supporta il comando.'],
    ['One-Shot Kill','Sconfiggi i nemici con un solo colpo, se previsto dal gioco.'],
    ['Soldi Infiniti','Modifica la valuta di gioco nelle modalità supportate.'],
    ['Gemme Infinite','Aumenta le gemme o le risorse premium solo nei giochi offline supportati.'],
    ['Tempo Infinito','Ferma o modifica il timer nelle modalità compatibili.'],
    ['Risorse Illimitate','Munizioni, mana, energia o stamina illimitate, se supportate.'],
    ['Auto-Detect Valuta','Ricerca guide e metodi documentati; nessuna scansione della memoria del processo.'],
    ['Sblocca Armi','Sblocca armi tramite codici o opzioni ufficiali del gioco, se disponibili.'],
    ['Sblocca Tutto','Sblocca contenuti tramite opzioni ufficiali o mod compatibili.'],
    ['Mod Gratis','Mostra mod gratuite con fonte verificabile; non rimuove contenuti a pagamento.']
  ];
  let pickedGame = '';
  async function searchPicker() {
    const q = $('cheatPicker').value.trim(), root = $('cheatPickerResults');
    root.replaceChildren(); $('cheatCatalogue').hidden = true;
    if (!q) { root.textContent = 'Scrivi il nome del gioco.'; return; }
    const card = document.createElement('article'); card.className = 'card';
    const title = document.createElement('h3'); title.textContent = q;
    const desc = document.createElement('p'); desc.textContent = 'Seleziona questo gioco per aprire il catalogo dei cheat.';
    const choose = document.createElement('button'); choose.className = 'primary'; choose.textContent = 'SELEZIONA GIOCO';
    choose.onclick = () => showGame(q);
    card.append(title, desc, choose); root.append(card);
    try {
      if (!window.gameHub?.searchSteamGames) throw new Error('Ricerca Steam desktop non disponibile: aggiorna GAME HUB.');
      const items = await window.gameHub.searchSteamGames(q);
      items.slice(0,5).forEach(item => {
        const c = document.createElement('article'); c.className = 'card';
        const h = document.createElement('h3'); h.textContent = item.name;
        const p = document.createElement('p'); p.textContent = 'Risultato del catalogo Steam · AppID ' + item.id;
        const b = document.createElement('button'); b.className = 'primary'; b.textContent = 'SELEZIONA'; b.onclick = () => showGame(item.name);
        c.append(h,p,b); root.append(c);
      });
      if (!items.length) { const empty = document.createElement('p'); empty.textContent = 'Nessun gioco trovato su Steam.'; root.append(empty); }
    } catch (error) {
      const message = document.createElement('p'); message.textContent = error.message || 'Ricerca Steam non riuscita.'; root.append(message);
    }
  }
  function showGame(name) { pickedGame = name; $('cheatPickedTitle').textContent = 'Cheat · ' + name; $('cheatCatalogue').hidden = false; $('cheatShowButton').click(); }
  $('cheatPickerSearch').addEventListener('click', searchPicker);
  $('cheatPicker').addEventListener('keydown', e => { if (e.key === 'Enter') searchPicker(); });
  const legoHarryCodes = {
    'Years 1–4': [
      ['Bacchette carota','AUC8EH'],['Stud personaggi','H27KGC'],['Rilevatore gettoni personaggio','HA79V8'],['Natale','T7PVVN'],['Travestimento','4DMK2R'],['Cuori extra','J9U6Z9'],['Salvataggio cadute','ZEX7MV'],['Scavo rapido','Z9BFAD'],['Magia rapida','FA3GQA'],['Rilevatore mattoncini dorati','84QNQN'],['Rilevatore stemmi Hogwarts','TTMC6D'],['Pista di ghiaccio','F88VUW'],['Invincibilità','QQWC6B'],['Rilevatore mattoncini rossi','7AD7HE'],['Rigenera cuori','89ML2W'],['Punteggio x2','74YKR7'],['Punteggio x4','J3WHNK'],['Punteggio x6','XK9ANE'],['Punteggio x8','HUFV2H'],['Punteggio x10','H8X69Y'],['Sagome','HZBVX7'],['Mandragola canterina','BMEU6X'],['Magnete stud','67FKWZ'],['Salta filmati','N0CUT5']
    ],
    'Years 5–7': [
      ['Bacchette carota','AUC8EH'],['Stud personaggi','H27KGC'],['Rilevatore gettoni personaggio','HA79V8'],['Natale','T7PVVN'],['Raccogli stud fantasma','2FLY6B'],['Cuori extra','J9U6Z9'],['Salvataggio cadute','ZEX7MV'],['Scavo rapido','N6E8JF'],['Rilevatore mattoncini dorati','84QNQN'],['Rilevatore stemmi Hogwarts','TTMC6D'],['Rilevatore mattoncini rossi','7AD7HE'],['Invincibilità','QQWC6B'],['Super forza','BMEU6X'],['Punteggio x2','74YKR7'],['Punteggio x4','UWCQHB'],['Punteggio x6','XK9ANE'],['Punteggio x8','HUFV2H'],['Punteggio x10','H8X69Y'],['Magnete stud','2L2U6K'],['Salta filmati','N0CUT5']
    ]
  };
  $('cheatShowButton').addEventListener('click', () => {
    const root = $('cheatCards'); root.replaceChildren();
    const gameKey = pickedGame.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').replace(/[^a-z]/g, '');
    if (gameKey.includes('lego') && gameKey.includes('harry') && gameKey.includes('pot') && gameKey.includes('col')) {
      Object.entries(legoHarryCodes).forEach(([edition, codes]) => {
        const section = document.createElement('article'); section.className = 'card';
        const heading = document.createElement('h3'); heading.textContent = edition;
        const how = document.createElement('p'); how.className = 'small';
        how.textContent = edition === 'Years 1–4'
          ? 'Come inserirli: vai a Diagon Alley → Wiseacre’s Wizarding Supplies → piano superiore → interagisci con il tabellone/codici.'
          : 'Come inserirli: metti in pausa → Extras → Enter Code. Dopo averli sbloccati, attiva gli extra dal menu Extras.';
        section.append(heading, how);
        codes.forEach(([label, code]) => {
          const line = document.createElement('div'); line.className = 'row';
          line.style.justifyContent = 'space-between'; line.style.alignItems = 'center';
          const name = document.createElement('span'); name.textContent = label;
          const value = document.createElement('code'); value.textContent = code;
          const controls = document.createElement('div'); controls.className = 'row';
          controls.style.gap = '6px'; controls.style.flexWrap = 'wrap';
          const copy = document.createElement('button'); copy.className = 'install-button'; copy.textContent = 'COPIA CODICE';
          copy.addEventListener('click', async () => {
            try { await navigator.clipboard.writeText(code); copy.textContent = 'COPIATO'; }
            catch { copy.textContent = code; }
          });
          const state = document.createElement('span'); state.className = 'small'; state.textContent = 'DA INSERIRE NEL GIOCO';
          copy.addEventListener('click', () => { state.textContent = 'CODICE COPIATO · INSERISCILO NEL GIOCO'; });
          controls.append(copy, state);
          line.append(name, value, controls); section.append(line);
        });
        root.append(section);
      });
      const note = document.createElement('p'); note.className = 'small';
      note.textContent = 'GAME HUB non mostra più interruttori finti per questi codici: COPIA CODICE copia il codice, che va inserito nel gioco. Dopo averlo sbloccato, attiva o disattiva l’Extra dal menu Extras. Alcuni codici possono variare in base alla versione.';
      root.append(note);
      return;
    }
    // Integrazione nativa verificabile: comandi Minecraft in mondi single-player
    // dove i trucchi sono abilitati. Non modifica memoria/processi e non opera sui server.
    if (gameKey.includes('minecraft')) {
      const minecraftCommands = [
        ['God Mode / Vita','/effect give @s resistance infinite 255 true','Effetto di resistenza nel mondo locale.'],
        ['Vita e fame','/effect give @s regeneration infinite 2 true','Rigenerazione nel mondo locale.'],
        ['Modalità creativa','/gamemode creative','Modalità creativa nel mondo locale.'],
        ['Risorse illimitate','/give @s diamond 64','Esempio: assegna 64 diamanti. Cambia l’oggetto a piacere.'],
        ['Tempo infinito / giorno','/time set day','Imposta il giorno; non blocca il timer di ogni modalità.'],
        ['Meteo','/weather clear','Rimuove la pioggia nel mondo locale.'],
        ['Volo','/effect give @s slow_falling infinite 1 true','Aiuta a evitare danni da caduta; non abilita il volo in sopravvivenza.']
      ];
      minecraftCommands.forEach(([label, command, description]) => {
        const card = document.createElement('article'); card.className = 'card';
        const tag = document.createElement('span'); tag.className = 'tag'; tag.textContent = 'COMANDO NATIVO · MINECRAFT';
        const h = document.createElement('h3'); h.textContent = label;
        const p = document.createElement('p'); p.textContent = description;
        const code = document.createElement('code'); code.textContent = command;
        code.style.display = 'block'; code.style.overflowWrap = 'anywhere'; code.style.margin = '10px 0';
        const b = document.createElement('button'); b.className = 'install-button'; b.textContent = 'COPIA COMANDO';
        b.addEventListener('click', async () => {
          try { await navigator.clipboard.writeText(command); b.textContent = 'COPIATO'; }
          catch { b.textContent = 'SELEZIONA IL COMANDO'; }
        });
        card.append(tag, h, p, code, b); root.append(card);
      });
      const note = document.createElement('p'); note.className = 'small';
      note.textContent = 'Questi comandi funzionano solo in un mondo in cui i trucchi sono abilitati e dove hai i permessi. Sono comandi del gioco: GAME HUB li copia, non li esegue al posto tuo.';
      root.append(note);
      return;
    }
    standardCheats.forEach(([name, description]) => {
      const card = document.createElement('article'); card.className = 'card';
      const tag = document.createElement('span'); tag.className = 'tag'; tag.textContent = 'NON INTEGRATO · RICERCA';
      const h = document.createElement('h3'); h.textContent = name;
      const p = document.createElement('p'); p.textContent = description;
      const note = document.createElement('p'); note.className = 'small'; note.textContent = 'Gioco: ' + pickedGame + '. Cerca codici, comandi o mod per questa funzione. Il risultato dipende dalla versione e dalla modalità offline/single-player.';
      const b = document.createElement('button'); b.className = 'install-button'; b.textContent = 'CERCA SOLUZIONE';
      b.addEventListener('click', () => {
        const query = pickedGame + ' ' + name + ' cheat code command single player offline';
        window.open('https://www.google.com/search?q=' + encodeURIComponent(query), '_blank', 'noopener');
      });
      card.append(tag,h,p,note,b); root.append(card);
    });
    const extra = document.createElement('article'); extra.className = 'card';
    const h = document.createElement('h3'); h.textContent = '＋ Aggiungi / cerca altri cheat';
    const p = document.createElement('p'); p.textContent = 'Cerca altre soluzioni specifiche per questo gioco. Verifica sempre fonte, versione e compatibilità prima di usare una mod.';
    const a = document.createElement('a'); a.className = 'source-link'; a.href = 'https://www.google.com/search?q=' + encodeURIComponent(pickedGame + ' single player cheat codes'); a.target = '_blank'; a.rel = 'noopener noreferrer'; a.textContent = 'CERCA ALTRI CHEAT';
    extra.append(h,p,a); root.append(extra);
  });
})();