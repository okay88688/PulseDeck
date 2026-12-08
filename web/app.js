(() => {
  'use strict';

  /* ------------------------------------------------------------------ config */
  const PORT = 18765;
  const IS_HTTP = location.protocol === 'http:' || location.protocol === 'https:';
  const HTTP_BASE = IS_HTTP ? location.origin : `http://127.0.0.1:${PORT}`;
  const WS_URL = IS_HTTP
    ? `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`
    : `ws://127.0.0.1:${PORT}/ws`;
  const NATIVE = window.Native || null;
  const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const $ = (selector) => (selector.startsWith('#') || selector.includes(' ')) ? document.querySelector(selector) : document.getElementById(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  const E = {
    app: $('app'), topbar: $('topbar'), brandSub: $('brandSub'), connPill: $('connPill'), connText: $('connText'),
    greeting: $('greeting'), helloTitle: $('helloTitle'), clockTime: $('clockTime'), clockDate: $('clockDate'),
    playerCard: $('playerCard'), playerBackdrop: $('playerBackdrop'), playerSource: $('playerSource'),
    homeCover: $('homeCover'), coverFallback: $('coverFallback'), homeTitle: $('homeTitle'), homeArtist: $('homeArtist'),
    eq: $('eq'), homeLyric: $('homeLyric'), homeLyricNext: $('homeLyricNext'), lyricLink: $('lyricLink'),
    homeSeek: $('homeSeek'), homePosition: $('homePosition'), homeDuration: $('homeDuration'),
    homeSpectrum: $('homeSpectrum'), lyricsSpectrum: $('lyricsSpectrum'),
    homePrev: $('homePrev'), homeToggle: $('homeToggle'), homeNext: $('homeNext'), homeToggleIcon: $('homeToggleIcon'),
    homeCpu: $('homeCpu'), homeCpuFoot: $('homeCpuFoot'), homeRam: $('homeRam'), homeRamFoot: $('homeRamFoot'),
    homeNet: $('homeNet'), homeNetFoot: $('homeNetFoot'), homeFourthCard: $('homeFourthCard'),
    homeFourthLabel: $('homeFourthLabel'), homeFourthValue: $('homeFourthValue'), homeFourthFoot: $('homeFourthFoot'),
    homeFourthIconUse: $('#homeFourthIcon use'), homeUptime: $('homeUptime'), homeProc: $('homeProc'), homeVolume: $('homeVolume'),
    systemStrip: $('systemStrip'), homeBatteryItem: $('homeBatteryItem'), homeBattery: $('homeBattery'),
    statStamp: $('statStamp'), quickLock: $('quickLock'), quickMonitor: $('quickMonitor'), quickClip: $('quickClip'), quickFiles: $('quickFiles'), quickScreen: $('quickScreen'),
    lyricsAmbient: $('lyricsAmbient'), lyricsHome: $('lyricsHome'), lyricsCover: $('lyricsCover'), lyricsTitle: $('lyricsTitle'),
    lyricsArtist: $('lyricsArtist'), lyricsRefresh: $('lyricsRefresh'), lyricsSource: $('lyricsSource'), offsetPill: $('offsetPill'),
    lyricsViewport: $('lyricsViewport'), lyricsScroll: $('lyricsScroll'), lyricsLines: $('lyricsLines'), lyricsPlain: $('lyricsPlain'),
    lyricsEmpty: $('lyricsEmpty'), lyricsEmptyTitle: $('lyricsEmptyTitle'), lyricsEmptyText: $('lyricsEmptyText'), lyricsRetry: $('lyricsRetry'),
    lyricsSeek: $('lyricsSeek'), lyricsPosition: $('lyricsPosition'), lyricsDuration: $('lyricsDuration'),
    lyricsPrev: $('lyricsPrev'), lyricsToggle: $('lyricsToggle'), lyricsNext: $('lyricsNext'), lyricsToggleIcon: $('lyricsToggleIcon'),
    pageLyrics: $('page-lyrics'), lyricsMore: $('lyricsMore'),
    perfCpu: $('perfCpu'), perfRam: $('perfRam'), cpuRing: $('cpuRing'), ramRing: $('ramRing'),
    perfCpuDetail: $('perfCpuDetail'), perfRamDetail: $('perfRamDetail'), perfChart: $('perfChart'),
    perfFreq: $('perfFreq'), perfCores: $('perfCores'), coreBars: $('coreBars'),
    perfDown: $('perfDown'), perfUp: $('perfUp'), perfNetTotal: $('perfNetTotal'), netChart: $('netChart'),
    gpuPanel: $('gpuPanel'), gpuName: $('gpuName'), gpuUsage: $('gpuUsage'), gpuTemp: $('gpuTemp'), gpuVram: $('gpuVram'),
    gpuBar: $('gpuBar'), gpuPower: $('gpuPower'), gpuChart: $('gpuChart'), perfTwo: document.querySelector('.perf-two'),
    diskPercent: $('diskPercent'), diskLabel: $('diskLabel'), diskFree: $('diskFree'), diskIO: $('diskIO'), diskBar: $('diskBar'),
    volumeList: $('volumeList'), procList: $('procList'), procCount: $('procCount'),
    hostName: $('hostName'), hostOs: $('hostOs'), hostCpu: $('hostCpu'), hostIp: $('hostIp'), hostBoot: $('hostBoot'),
    volPercent: $('volPercent'), volumeMute: $('volumeMute'), volumeIcon: $('#volumeIcon use'), volumeSlider: $('volumeSlider'),
    volumeHint: $('volumeHint'), clipText: $('clipText'), clipPastePhone: $('clipPastePhone'), clipSend: $('clipSend'),
    clipReadPc: $('clipReadPc'), pcClipText: $('pcClipText'), clipCopyPhone: $('clipCopyPhone'),
    dropzone: $('dropzone'), fileInput: $('fileInput'), uploadList: $('uploadList'),
    shareList: $('shareList'), shareCount: $('shareCount'), shareRefresh: $('shareRefresh'),
    transferChat: $('transferChat'), transferInput: $('transferInput'), transferSend: $('transferSend'),
    transferAttach: $('transferAttach'), transferFileInput: $('transferFileInput'), transferState: $('transferState'),
    openTransferFromTools: $('openTransferFromTools'),
    quickUrl: $('quickUrl'), quickUrlModal: $('quickUrlModal'), quickUrlInput: $('quickUrlInput'),
    quickUrlOpen: $('quickUrlOpen'), quickUrlCancel: $('quickUrlCancel'), quickUrlClipboard: $('quickUrlClipboard'),
    taskbarCount: $('taskbarCount'), taskbarList: $('taskbarList'),
    launcherBack: $('launcherBack'), launcherManage: $('launcherManage'), launcherMain: $('launcherMain'),
    launcherGrid: $('launcherGrid'), launcherManagePanel: $('launcherManagePanel'), launcherSearch: $('launcherSearch'),
    launcherRefresh: $('launcherRefresh'), launcherList: $('launcherList'), launcherCount: $('launcherCount'),
    toolLock: $('toolLock'), toolMonitor: $('toolMonitor'), urlInput: $('urlInput'), urlOpen: $('urlOpen'),
    toolsLinkBadge: $('toolsLinkBadge'), deviceName: $('deviceName'), deviceSub: $('deviceSub'), deviceStatus: $('deviceStatus'),
    cleanupMemoryBtn: $('cleanupMemoryBtn'), procMemory: $('procMemory'), procMemoryFree: $('procMemoryFree'),
    procTotal: $('procTotal'), procSample: $('procSample'), procLastClean: $('procLastClean'),
    procLastCleanDetail: $('procLastCleanDetail'), processListFull: $('processListFull'),
    procSortButtons: $$('#procSort button'),
    deviceHost: $('deviceHost'), deviceConn: $('deviceConn'), deviceVersion: $('deviceVersion'), openDiag: $('openDiag'),
    connectOverlay: $('connectOverlay'), connectTitle: $('connectTitle'), connectSub: $('connectSub'), connectLog: $('connectLog'),
    retryConnect: $('retryConnect'), connectHelp: $('connectHelp'),
    sheetBackdrop: $('sheetBackdrop'), connSheet: $('connSheet'), diagWs: $('diagWs'), diagUsb: $('diagUsb'),
    diagPhone: $('diagPhone'), diagHost: $('diagHost'), diagVersion: $('diagVersion'), diagError: $('diagError'),
    copyDiag: $('copyDiag'), reconnectBtn: $('reconnectBtn'),
    confirmModal: $('confirmModal'), confirmTitle: $('confirmTitle'), confirmBody: $('confirmBody'),
    confirmIcon: $('confirmIcon'), confirmCancel: $('confirmCancel'), confirmOk: $('confirmOk'),
    toast: $('toast'), navGlow: $('navGlow'), navItems: $$('.nav-item'),
    settingsBtn: $('settingsBtn'), settingsSheet: $('settingsSheet'), themeGrid: $('themeGrid'),
    lyricSizeSeg: $('lyricSizeSeg'), setSeconds: $('setSeconds'), setMotion: $('setMotion'),
    setAwake: $('setAwake'), keepAwakeRow: $('keepAwakeRow'), keepAwakeHint: $('keepAwakeHint'),
    settingsVersion: $('settingsVersion'), edgeClock: $('edgeClock'),
    screenShot: $('screenShot'), screenStamp: $('screenStamp'), screenThumb: $('screenThumb'),
    screenThumbImg: $('screenThumbImg'), screenModal: $('screenModal'), screenImage: $('screenImage'),
    screenMeta: $('screenMeta'), screenClose: $('screenClose'), screenAgain: $('screenAgain'),
    screenSave: $('screenSave'), screenTitle: $('screenTitle'),
    ambient: $('ambient'), ambientBg: $('ambientBg'), ambientInner: $('ambientInner'),
    ambientTime: $('ambientTime'), ambientDate: $('ambientDate'), ambientUsb: $('ambientUsb'),
    ambientCover: $('ambientCover'), ambientArt: $('ambientArt'), ambientTitle: $('ambientTitle'),
    ambientArtist: $('ambientArtist'), ambientCpu: $('ambientCpu'), ambientRam: $('ambientRam'),
    ambientNet: $('ambientNet'), ambientBattery: $('ambientBattery'), openAmbient: $('openAmbient'),
    transferPeers: $('transferPeers'),
  };

  /* ------------------------------------------------------------------- state */
  const store = {
    get(key, fallback) {
      try { const value = localStorage.getItem(key); return value === null ? fallback : value; }
      catch (_) { return fallback; }
    },
    set(key, value) { try { localStorage.setItem(key, String(value)); } catch (_) {} }
  };

  /* ---------------------------------------------------------------- settings */
  const THEMES = ['mint', 'ice', 'violet', 'amber', 'rose'];
  const LYRIC_SIZES = ['s', 'm', 'l', 'xl'];
  const TABS = ['home', 'launcher', 'lyrics', 'perf', 'processes', 'transfer', 'tools'];
  const NAV_TABS = ['home', 'lyrics', 'perf', 'processes', 'transfer', 'tools'];
  const SETTINGS_KEY = 'pulse.settings';

  function defaultSettings() {
    return { theme: 'mint', lyric: 'm', motion: true, seconds: false, awake: true };
  }

  function loadSettings() {
    const base = defaultSettings();
    try {
      const raw = JSON.parse(store.get(SETTINGS_KEY, '{}') || '{}');
      if (!raw || typeof raw !== 'object') return base;
      if (THEMES.includes(raw.theme)) base.theme = raw.theme;
      if (LYRIC_SIZES.includes(raw.lyric)) base.lyric = raw.lyric;
      if (typeof raw.motion === 'boolean') base.motion = raw.motion;
      if (typeof raw.seconds === 'boolean') base.seconds = raw.seconds;
      if (typeof raw.awake === 'boolean') base.awake = raw.awake;
    } catch (_) {}
    return base;
  }

  function saveSettings() {
    store.set(SETTINGS_KEY, JSON.stringify(S.settings));
  }

  const S = {
    ws: null,
    connected: false,
    connecting: false,
    gotState: false,
    attempts: 0,
    reconnectTimer: null,
    connectTimeout: null,
    pingTimer: null,
    lastMessageAt: 0,
    lastError: '',
    lastState: null,
    connectedAt: 0,
    mediaKey: '',
    media: null,
    mediaBase: 0,
    mediaBaseAt: 0,
    duration: 0,
    playing: false,
    lyrics: null,
    lyricsKey: '',
    lyricsRequested: '',
    lyricsCache: new Map(),
    activeLyric: -1,
    lastPaintedSecond: -1,
    activeTab: 'home',
    seeking: false,
    offset: clamp(parseFloat(store.get('pulse.offset', '0')) || 0, -5, 5),
    userScrollUntil: 0,
    programmaticScroll: false,
    artUrl: '',
    volumeDragging: false,
    processSort: (() => { const v = store.get('pulse.procSort', 'cpu'); return v === 'mem' ? 'mem' : 'cpu'; })(),
    procPageSig: '',
    lastCleanup: (() => { try { const v = JSON.parse(store.get('pulse.lastCleanup', 'null')); return v && v.at ? v : null; } catch (_) { return null; } })(),
    cleanupBusy: false,
    volumeTimer: null,
    volumeSentAt: 0,
    muteLocal: false,
    uploads: [],
    shares: [],
    shareLoading: false,
    transferMessages: [],
    transferSig: null,
    transferBusy: false,
    deviceId: '',
    deviceName: '',
    transferLoading: false,
    quickUrlBusy: false,
    taskbarSig: '', taskbarBusy: false,
    launcherApps: [], launcherSelected: [], launcherLoaded: false, launcherLoading: false,
    launcherManageMode: false, launcherBusy: false,
    confirmAction: null,
    sheetOpen: false,
    overlayHidden: false,
    nativeInfo: null,
    nativeTextAttempted: false,
    requestSeq: 0,
    pending: new Map(),
    watchdog: null,
    toastTimer: null,
    clockTimer: null,
    lastRender: 0,
    lastLyricsRenderKey: '',
    spectrumBins: new Array(32).fill(0),
    spectrumAt: 0,
    spectrumHome: new Array(32).fill(0),
    spectrumLyrics: new Array(32).fill(0),
    lastCoreCount: 0,
    lastProcSignature: '',
    netChartDrawn: 0,
    settings: loadSettings(),
    sheetId: '',
    ambientOpen: false,
    screen: null,
    screenBusy: false,
    screenOpen: false,
  };

  /* --------------------------------------------------------------- utilities */
  function clamp(value, low, high) { return Math.max(low, Math.min(high, value)); }
  function num(value, fallback = 0) {
    const n = Number(value);
    return Number.isFinite(n) ? n : fallback;
  }
  function text(value) { return value === null || value === undefined ? '' : String(value); }
  function setText(node, value) { if (node && node.textContent !== String(value)) node.textContent = String(value); }
  function setHTML(node, html) { if (node) node.innerHTML = html; }
  function fmtDuration(seconds) {
    const s = Math.max(0, Math.floor(num(seconds)));
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const r = s % 60;
    if (h > 0) return `${h}:${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}`;
    return `${m}:${String(r).padStart(2, '0')}`;
  }
  function fmtBytes(bytes, digits = 1) {
    let n = num(bytes);
    if (n < 1024) return `${Math.round(n)} B`;
    const units = ['KB', 'MB', 'GB', 'TB'];
    let i = -1;
    do { n /= 1024; i += 1; } while (n >= 1024 && i < units.length - 1);
    return `${n >= 100 ? n.toFixed(0) : n.toFixed(digits)} ${units[i]}`;
  }
  function rateParts(bps) {
    let n = Math.max(0, num(bps));
    if (n < 1024) return [`${Math.round(n)}`, 'B/s'];
    if (n < 1024 * 1024) return [(n / 1024).toFixed(n / 1024 >= 100 ? 0 : 1), 'KB/s'];
    if (n < 1024 * 1024 * 1024) return [(n / 1024 / 1024).toFixed(n / 1024 / 1024 >= 100 ? 0 : 1), 'MB/s'];
    return [(n / 1024 / 1024 / 1024).toFixed(1), 'GB/s'];
  }
  function fmtRate(bps) { const parts = rateParts(bps); return `${parts[0]} ${parts[1]}`; }
  function fmtPercent(value) { return `${Math.round(num(value))}%`; }
  function fmtDate(ts) {
    if (!ts) return '--';
    const date = new Date(ts);
    const week = ['日', '一', '二', '三', '四', '五', '六'][date.getDay()];
    return `${date.getMonth() + 1}月${date.getDate()}日 周${week}`;
  }
  function fmtBoot(ts) {
    if (!ts) return '--';
    const date = new Date(ts);
    return `${date.getMonth() + 1}/${date.getDate()} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
  }
  function fmtUptimeCompact(value) {
    return String(value || '--')
      .replace(' 天 ', '天')
      .replace(' 小时 ', 'h')
      .replace(' 分', 'm')
      .replace(/\s+/g, '');
  }
  function fmtShortTime(ts) {
    if (!ts) return '--';
    const date = new Date(ts);
    return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
  }
  function haptic(ms = 8) { try { if (NATIVE && NATIVE.haptic) NATIVE.haptic(ms); } catch (_) {} }
  function toast(message, duration = 2400) {
    const msg = text(message);
    if (!msg) return;
    E.toast.textContent = msg;
    E.toast.classList.add('is-show');
    clearTimeout(S.toastTimer);
    S.toastTimer = setTimeout(() => E.toast.classList.remove('is-show'), duration);
  }
  function statusColor(value) { return clamp(num(value), 0, 100); }
  function setIcon(useNode, name) {
    if (useNode) useNode.setAttribute('href', `#${name}`);
  }

  /* ------------------------------------------------------------------- clock */
  function clockText(now) {
    const hh = String(now.getHours()).padStart(2, '0');
    const mm = String(now.getMinutes()).padStart(2, '0');
    if (!S.settings.seconds) return `${hh}:${mm}`;
    return `${hh}:${mm}:${String(now.getSeconds()).padStart(2, '0')}`;
  }

  function updateClock() {
    const now = new Date();
    const hour = now.getHours();
    const greeting = hour < 5 ? '夜深了' : hour < 11 ? '早上好' : hour < 14 ? '中午好' : hour < 18 ? '下午好' : '晚上好';
    setText(E.greeting, greeting);
    setText(E.clockTime, clockText(now));
    const week = ['日', '一', '二', '三', '四', '五', '六'][now.getDay()];
    setText(E.clockDate, `${now.getMonth() + 1}/${now.getDate()} 周${week}`);
    if (S.lastState) {
      const hostName = S.lastState.host && S.lastState.host.name ? S.lastState.host.name : '电脑伴侣';
      const usb = S.lastState.usb && S.lastState.usb.connected ? ' · USB' : '';
      setText(E.brandSub, `${hostName}${usb}`);
    }
    if (S.lastState && S.lastMessageAt) {
      const age = Math.round((Date.now() - S.lastMessageAt) / 1000);
      setText(E.statStamp, age <= 1 ? '刚刚更新' : `${age} 秒前更新`);
    }
    if (S.ambientOpen) renderAmbient(now);
  }

  /* --------------------------------------------------------------- websocket */
  function wsSend(payload) {
    if (!S.ws || S.ws.readyState !== WebSocket.OPEN) return false;
    try { S.ws.send(JSON.stringify(payload)); return true; } catch (_) { return false; }
  }

  function connect() {
    clearTimeout(S.reconnectTimer);
    S.reconnectTimer = null;
    clearTimeout(S.connectTimeout);
    if (S.ws) {
      const old = S.ws;
      S.ws = null;
      try { old.close(); } catch (_) {}
    }
    S.connecting = true;
    S.connected = false;
    S.lastError = '';
    updateConnectionUI();
    let socket;
    try {
      const identity = S.deviceId ? { id: S.deviceId, name: S.deviceName } : deviceIdentity();
      if (!S.deviceId) {
        S.deviceId = identity.id;
        S.deviceName = identity.name;
      }
      const url = `${WS_URL}?id=${encodeURIComponent(identity.id)}&name=${encodeURIComponent(identity.name)}`;
      socket = new WebSocket(url);
    } catch (exc) {
      S.lastError = '无法创建 WebSocket';
      S.connecting = false;
      scheduleReconnect();
      return;
    }
    S.ws = socket;
    S.connectTimeout = setTimeout(() => {
      if (S.ws === socket && socket.readyState === WebSocket.CONNECTING) {
        S.lastError = '连接超时';
        try { socket.close(); } catch (_) {}
      }
    }, 6500);

    socket.onopen = () => {
      if (S.ws !== socket) return;
      clearTimeout(S.connectTimeout);
      S.connected = true;
      S.connecting = false;
      S.gotState = false;
      S.attempts = 0;
      S.connectedAt = Date.now();
      S.lastMessageAt = Date.now();
      S.lastError = '';
      wsSend({ type: 'hello', requestId: 'hello' });
      wsSend({ type: 'request_state', requestId: 'initial' });
      startPing();
      updateConnectionUI();
    };
    socket.onmessage = (event) => {
      if (S.ws !== socket) return;
      S.lastMessageAt = Date.now();
      let payload;
      try { payload = JSON.parse(event.data); } catch (_) { return; }
      handleMessage(payload);
    };
    socket.onerror = () => {
      if (S.ws !== socket) return;
      S.lastError = '无法连接 127.0.0.1:18765';
      updateConnectionUI();
    };
    socket.onclose = (event) => {
      if (S.ws !== socket) return;
      clearTimeout(S.connectTimeout);
      S.connected = false;
      S.connecting = false;
      S.ws = null;
      stopPing();
      if (event && event.code && event.code !== 1000) {
        S.lastError = `连接断开（${event.code}）`;
      } else if (!S.lastError) {
        S.lastError = '电脑端服务未运行';
      }
      S.attempts += 1;
      updateConnectionUI();
      showOverlay();
      scheduleReconnect();
    };
  }

  function scheduleReconnect() {
    if (S.reconnectTimer) return;
    const delay = Math.min(6000, 700 * Math.pow(1.45, Math.min(S.attempts, 6))) + Math.random() * 250;
    S.reconnectTimer = setTimeout(() => {
      S.reconnectTimer = null;
      connect();
    }, delay);
  }

  function startPing() {
    stopPing();
    S.pingTimer = setInterval(() => {
      if (S.connected) wsSend({ type: 'ping' });
    }, 15000);
  }
  function stopPing() {
    if (S.pingTimer) { clearInterval(S.pingTimer); S.pingTimer = null; }
  }

  function forceReconnect(reason) {
    if (S.ws) {
      try { S.ws.close(4000, reason || 'reconnect'); } catch (_) {}
    } else {
      S.attempts += 1;
      scheduleReconnect();
    }
  }

  function sendCommand(type, payload = {}, timeout = 6000) {
    return new Promise((resolve) => {
      if (!S.connected || !S.ws || S.ws.readyState !== WebSocket.OPEN) {
        resolve({ ok: false, message: '电脑还没有连接' });
        return;
      }
      const requestId = `r${++S.requestSeq}`;
      const timer = setTimeout(() => {
        S.pending.delete(requestId);
        resolve({ ok: false, message: '操作超时，请重试' });
      }, timeout);
      S.pending.set(requestId, { resolve, timer });
      try {
        S.ws.send(JSON.stringify({ ...payload, type, requestId }));
      } catch (_) {
        clearTimeout(timer);
        S.pending.delete(requestId);
        resolve({ ok: false, message: '发送失败' });
      }
    });
  }

  function handleMessage(payload) {
    if (!payload || typeof payload !== 'object') return;
    if (payload.type === 'state' && payload.state) {
      S.gotState = true;
      S.lastState = payload.state;
      S.lastMessageAt = Date.now();
      applyState(payload.state);
      hideOverlay();
      updateConnectionUI();
      return;
    }
    if (payload.type === 'transfer' && payload.message) {
      upsertTransfer(payload.message);
      return;
    }
    if (payload.type === 'spectrum') {
      if (Array.isArray(payload.bins)) {
        S.spectrumBins = payload.bins.slice(0, 32).map((v) => clamp(num(v), 0, 1));
        while (S.spectrumBins.length < 32) S.spectrumBins.push(0);
        S.spectrumAt = performance.now();
      }
      return;
    }
    if (payload.type === 'lyrics') {
      if (!payload.key || payload.key !== S.mediaKey) return;
      S.lyrics = payload.data || null;
      S.lyricsKey = payload.key;
      if (S.lyrics) S.lyricsCache.set(payload.key, S.lyrics);
      S.activeLyric = -1;
      renderLyrics(true);
      renderHome();
      renderHomeLyric(true);
      return;
    }
    if (payload.type === 'ack') {
      const pending = S.pending.get(payload.requestId);
      if (pending) {
        clearTimeout(pending.timer);
        S.pending.delete(payload.requestId);
        pending.resolve(payload);
      }
      if (!payload.ok && payload.message && payload.action !== 'clipboard_get') {
        toast(payload.message);
      }
      return;
    }
    if (payload.type === 'pong') {
      S.lastMessageAt = Date.now();
    }
  }

  function applyState(next) {
    const previousKey = S.mediaKey;
    S.lastState = next;
    const media = next.media || {};
    S.media = media;
    S.mediaKey = media.key || '';
    S.duration = num(media.duration);
    S.playing = !!media.playing;
    S.mediaBase = num(media.position);
    S.mediaBaseAt = performance.now();

    if (S.mediaKey !== previousKey) {
      S.lyrics = null;
      S.lyricsKey = '';
      S.activeLyric = -1;
      S.lyricsRequested = '';
      const cached = S.mediaKey ? S.lyricsCache.get(S.mediaKey) : null;
      if (cached) {
        S.lyrics = cached;
        S.lyricsKey = S.mediaKey;
      }
      S.lastLyricsRenderKey = '';
      renderLyrics(true);
      ensureLyricsFallback();
    }

    applyArtwork(media);
    renderHome();
    renderLyrics(false);
    renderPerf();
    renderTools();
    if (S.activeTab === 'processes') renderProcessPage();
    renderTaskbar(next.windows);
    renderConnectionDetails();
    renderTransferPeers(next.devices);
    updatePlayIcons();
    if (S.activeTab === 'lyrics') renderLyricsActive();
    updateConnectionUI();
    if (S.ambientOpen) renderAmbient();
  }

  /* ----------------------------------------------------------------- artwork */
  function applyArtwork(media) {
    const art = media && media.art ? String(media.art) : '';
    const url = art ? `${HTTP_BASE}/api/art/${encodeURIComponent(art)}?v=${encodeURIComponent(media.key || art)}` : '';
    if (url === S.artUrl) return;
    S.artUrl = url;
    E.playerCard.classList.remove('has-art');
    E.pageLyrics.classList.remove('has-art');
    E.homeCover.parentElement.classList.remove('has-art');
    E.lyricsCover.parentElement.classList.remove('has-art');
    E.playerBackdrop.style.backgroundImage = '';
    E.lyricsAmbient.style.backgroundImage = '';
    if (!url) {
      E.homeCover.removeAttribute('src');
      E.lyricsCover.removeAttribute('src');
      E.homeCover.onload = null;
      E.lyricsCover.onload = null;
      E.playerCard.classList.remove('has-art');
      E.pageLyrics.classList.remove('has-art');
      return;
    }
    const onLoad = () => {
      E.playerCard.classList.add('has-art');
      E.pageLyrics.classList.add('has-art');
      E.homeCover.parentElement.classList.add('has-art');
      E.lyricsCover.parentElement.classList.add('has-art');
      E.playerBackdrop.style.backgroundImage = `url("${url}")`;
      E.lyricsAmbient.style.backgroundImage = `url("${url}")`;
    };
    E.homeCover.onload = onLoad;
    E.lyricsCover.onload = onLoad;
    E.homeCover.src = url;
    E.lyricsCover.src = url;
  }

  function ensureLyricsFallback() {
    if (!S.mediaKey || S.lyrics || S.lyricsRequested === S.mediaKey) return;
    const meta = S.media && S.media.lyrics;
    if (!meta || meta.status !== 'ready') return;
    const requestedKey = S.mediaKey;
    S.lyricsRequested = requestedKey;
    fetch(`${HTTP_BASE}/api/lyrics/${encodeURIComponent(requestedKey)}`, { cache: 'no-store' })
      .then((res) => res.ok ? res.json() : null)
      .then((data) => {
        if (!data || data.status === 'pending' || S.mediaKey !== requestedKey || S.lyrics) return;
        S.lyrics = data;
        S.lyricsKey = S.mediaKey;
        S.lyricsCache.set(S.mediaKey, data);
        S.activeLyric = -1;
        renderLyrics(true);
        renderHome();
        renderHomeLyric(true);
      })
      .catch(() => {});
  }

  /* ------------------------------------------------------------------- media */
  function currentPosition() {
    if (!S.media || !S.media.active) return 0;
    let position = S.mediaBase;
    if (S.playing) position += Math.max(0, performance.now() - S.mediaBaseAt) / 1000;
    if (S.duration > 0) position = Math.min(position, S.duration);
    return Math.max(0, position);
  }

  function effectiveOffset() { return S.offset; }

  function currentLyricIndex(position = currentPosition()) {
    if (!S.lyrics || !S.lyrics.synced || !Array.isArray(S.lyrics.lines) || !S.lyrics.lines.length) return -1;
    const t = position - effectiveOffset();
    const lines = S.lyrics.lines;
    let low = 0, high = lines.length - 1, answer = -1;
    while (low <= high) {
      const mid = (low + high) >> 1;
      if (num(lines[mid].t) <= t) { answer = mid; low = mid + 1; }
      else high = mid - 1;
    }
    return answer;
  }

  function updatePlayIcons() {
    const icon = S.playing ? 'i-pause' : 'i-play';
    setIcon(E.homeToggleIcon.querySelector('use'), icon);
    setIcon(E.lyricsToggleIcon.querySelector('use'), icon);
    E.eq.classList.toggle('is-paused', !S.playing);
    const disabled = !S.media || !S.media.active;
    E.homeToggle.disabled = disabled;
    E.lyricsToggle.disabled = disabled;
    E.homePrev.disabled = disabled;
    E.lyricsPrev.disabled = disabled;
    E.homeNext.disabled = disabled;
    E.lyricsNext.disabled = disabled;
    E.homeToggle.setAttribute('aria-label', S.playing ? '暂停' : '播放');
    E.lyricsToggle.setAttribute('aria-label', S.playing ? '暂停' : '播放');
  }

  async function mediaCommand(command, extra = {}) {
    haptic(7);
    if (!S.media || !S.media.active) { toast('电脑现在没有在播放音乐'); return; }
    if (command === 'play' || command === 'pause' || command === 'toggle') {
      S.playing = command === 'play' ? true : command === 'pause' ? false : !S.playing;
      S.mediaBase = currentPosition();
      S.mediaBaseAt = performance.now();
      updatePlayIcons();
    }
    const response = await sendCommand('media', { command, ...extra });
    if (response && response.message && !response.ok) toast(response.message);
    if (command === 'seek') {
      S.mediaBase = clamp(num(extra.position), 0, S.duration || 0);
      S.mediaBaseAt = performance.now();
      S.seeking = false;
      renderProgress(true);
      renderLyricsActive(true);
    }
  }

  function seekTo(seconds) {
    if (!S.media || !S.media.active || !S.duration) return;
    const target = clamp(num(seconds), 0, S.duration);
    S.mediaBase = target;
    S.mediaBaseAt = performance.now();
    renderProgress(true);
    renderLyricsActive(true);
    sendCommand('media', { command: 'seek', position: target }).then((res) => {
      if (!res.ok) toast(res.message || '进度调整失败');
    });
  }

  /* ---------------------------------------------------------------- rendering */
  function renderHome() {
    const state = S.lastState;
    if (!state) return;
    const media = state.media || {};
    const active = !!media.active;
    const hasLyrics = S.lyrics && S.lyrics.status === 'ready';
    setText(E.homeTitle, active ? (media.title || '未知曲目') : '电脑现在很安静');
    setText(E.homeArtist, active ? (media.artist || media.album || media.source_label || '未知艺术家') : '打开播放器，歌词会同步到这里');
    setText(E.playerSource, active ? (media.source_label || '播放器') : '—');
    E.playerCard.classList.toggle('is-empty', !active);
    if (!active) {
      E.homeLyric.textContent = '播放一首歌，让这里亮起来';
      E.homeLyricNext.textContent = '';
    } else if (!hasLyrics) {
      const meta = media.lyrics || {};
      if (S.lyrics && S.lyrics.status === 'ready' && S.lyrics.plain) {
        const first = S.lyrics.plain.split('\n').map((x) => x.trim()).find(Boolean);
        E.homeLyric.textContent = first || '歌词已就绪';
        E.homeLyricNext.textContent = '这首歌没有逐行时间轴';
      } else {
        E.homeLyric.textContent = meta.status === 'loading' ? '正在获取歌词…' : meta.status === 'offline' ? '网络不可用，歌词暂时缺席' : '这首歌暂时没有歌词';
        E.homeLyricNext.textContent = '';
      }
    }
    updatePlayIcons();

    const cpu = num(state.cpu && state.cpu.percent);
    const ram = num(state.memory && state.memory.percent);
    const netDown = num(state.net && state.net.down_bps);
    const netUp = num(state.net && state.net.up_bps);
    setValue(E.homeCpu, Math.round(cpu), '%');
    setText(E.homeCpuFoot, `${num(state.cpu && state.cpu.freq) ? `${(num(state.cpu.freq) / 1000).toFixed(1)} GHz · ` : ''}${num(state.cpu && state.cpu.logical)} 线程`);
    setValue(E.homeRam, Math.round(ram), '%');
    setText(E.homeRamFoot, `${fmtBytes(state.memory && state.memory.used)} / ${fmtBytes(state.memory && state.memory.total)}`);
    setValue(E.homeNet, ...rateParts(netDown));
    setText(E.homeNetFoot, `↑ ${fmtRate(netUp)}`);
    E.homeNetFoot.title = `下载 ${fmtRate(netDown)} · 上传 ${fmtRate(netUp)}`;

    if (state.gpu) {
      setText(E.homeFourthLabel, '显卡');
      setIcon(E.homeFourthIconUse, 'i-disk');
      const gpu = state.gpu;
      setValue(E.homeFourthValue, Math.round(num(gpu.usage)), '%');
      const gpuRam = gpu.mem_total ? `${fmtBytes(num(gpu.mem_used), 1)} / ${fmtBytes(gpu.mem_total, 0)}` : '';
      setText(E.homeFourthFoot, [gpu.temp != null ? `${gpu.temp}°C` : '', gpuRam].filter(Boolean).join(' · '));
    } else {
      setText(E.homeFourthLabel, '磁盘');
      setIcon(E.homeFourthIconUse, 'i-disk');
      const disk = state.disk || {};
      setValue(E.homeFourthValue, Math.round(num(disk.percent)), '%');
      setText(E.homeFourthFoot, `${fmtBytes(disk.free)} 可用`);
    }

    setText(E.homeUptime, fmtUptimeCompact(state.host && state.host.uptime));
    if (E.homeUptime && state.host && state.host.uptime) E.homeUptime.title = state.host.uptime;
    setText(E.homeProc, `${num(state.processes && state.processes.count)}`);
    const battery = state.battery;
    const hasBattery = !!(battery && battery.percent != null);
    E.homeBatteryItem.hidden = !hasBattery;
    E.systemStrip.classList.toggle('four', hasBattery);
    if (hasBattery) setText(E.homeBattery, `${Math.round(num(battery.percent))}%`);
    const volume = state.volume || {};
    setText(E.homeVolume, volume.available ? (volume.muted ? '静音' : `${num(volume.level)}%`) : '--');
    const host = state.host || {};
    if (host.name) {
      const usb = state.usb && state.usb.connected ? ' · USB' : '';
      setText(E.brandSub, `${host.name}${usb}`);
    }
    E.homePrev.disabled = !active || !media.can_prev;
    E.homeNext.disabled = !active || !media.can_next;
    drawHomeSparks(state);
  }

  function setValue(node, value, unit) {
    if (!node) return;
    const digits = typeof value === 'string' ? value : String(value);
    if (node.dataset.value === digits && node.dataset.unit === (unit || '')) return;
    node.dataset.value = digits;
    node.dataset.unit = unit || '';
    node.innerHTML = `${digits}${unit ? `<small>${unit}</small>` : ''}`;
  }

  function renderHomeLyric(force = false) {
    if (!S.media || !S.media.active || !S.lyrics || !S.lyrics.synced) return;
    const index = currentLyricIndex();
    if (!force && index === S.lastPaintedLyric) return;
    S.lastPaintedLyric = index;
    const lines = S.lyrics.lines || [];
    const current = lines[index] || lines[0];
    const next = lines[index + 1];
    if (current) setText(E.homeLyric, current.text);
    setText(E.homeLyricNext, next ? next.text : '');
  }

  function renderLyrics(rebuild) {
    const page = E.pageLyrics;
    const media = S.media;
    const hasMedia = !!media && !!media.active;
    const hasSynced = !!(S.lyrics && S.lyrics.status === 'ready' && S.lyrics.synced && Array.isArray(S.lyrics.lines) && S.lyrics.lines.length);
    const isPlain = !!(S.lyrics && S.lyrics.status === 'ready' && !S.lyrics.synced && S.lyrics.plain);
    const isLoading = hasMedia && (!S.lyrics || (S.lyrics.status === 'loading'));
    page.classList.toggle('no-media', !hasMedia);
    page.classList.toggle('has-synced', hasSynced);
    page.classList.toggle('is-plain', isPlain);
    page.classList.toggle('is-empty', !hasSynced && !isPlain && !isLoading);
    page.classList.toggle('is-loading', isLoading);
    setText(E.lyricsTitle, hasMedia ? (media.title || '未知曲目') : '等待播放');
    setText(E.lyricsArtist, hasMedia ? (media.artist || media.album || '未知艺术家') : '歌词会在这里逐行亮起');
    const sourceText = !hasMedia ? 'LRCLIB' : (S.lastState && S.lastState.demo ? '演示歌词' : S.lyrics && S.lyrics.instrumental ? '纯音乐' : S.lyrics && S.lyrics.status === 'ready' ? (S.lyrics.cached ? 'LRCLIB · 缓存' : 'LRCLIB · 同步歌词') : S.lyrics && S.lyrics.status === 'offline' ? '歌词服务离线' : isLoading ? '正在匹配歌词' : 'LRCLIB');
    E.lyricsSource.innerHTML = `<span class="mini-dot"></span>${escapeHTML(sourceText)}`;
    setText(E.offsetPill, `延迟 ${S.offset >= 0 ? '+' : ''}${S.offset.toFixed(1)}s`);

    if (rebuild) {
      S.lastPaintedLyric = null;
      S.activeLyric = -1;
      E.lyricsLines.textContent = '';
      E.lyricsPlain.textContent = '';
      if (hasSynced) {
        const fragment = document.createDocumentFragment();
        S.lyrics.lines.forEach((line, index) => {
          const button = document.createElement('button');
          button.type = 'button';
          button.className = 'lyric-line';
          button.dataset.index = String(index);
          button.dataset.t = String(num(line.t));
          button.textContent = line.text || '·';
          fragment.appendChild(button);
        });
        E.lyricsLines.appendChild(fragment);
      }
      if (isPlain) E.lyricsPlain.textContent = S.lyrics.plain;
      if (hasMedia && isLoading) {
        setText(E.lyricsEmptyTitle, '正在寻找歌词');
        setText(E.lyricsEmptyText, 'LRCLIB 正在匹配这首歌，通常只需要一两秒。');
        E.lyricsRetry.hidden = true;
      } else if (hasMedia && !hasSynced && !isPlain) {
        const status = S.lyrics && S.lyrics.status;
        const message = S.lyrics && S.lyrics.message;
        setText(E.lyricsEmptyTitle, status === 'offline' ? '歌词服务开小差了' : status === 'error' ? '歌词加载失败' : '还没有这首歌的歌词');
        setText(E.lyricsEmptyText, message || '换一首歌试试，或者稍后重新匹配。');
        E.lyricsRetry.hidden = false;
      } else if (!hasMedia) {
        setText(E.lyricsEmptyTitle, '电脑没有在播放音乐');
        setText(E.lyricsEmptyText, '在电脑上打开任意播放器，歌词会自动同步到这里。');
        E.lyricsRetry.hidden = true;
      } else {
        E.lyricsRetry.hidden = true;
      }
    }
    if (hasSynced) {
      renderLyricsActive(true);
    }
  }

  function renderLyricsActive(force = false) {
    if (!S.lyrics || !S.lyrics.synced) return;
    const index = currentLyricIndex();
    if (!force && index === S.activeLyric) return;
    S.activeLyric = index;
    const nodes = $$('.lyric-line', E.lyricsLines);
    nodes.forEach((node, i) => {
      node.classList.toggle('is-active', i === index);
      node.classList.toggle('is-near', i === index + 1 || i === index - 1);
    });
    if (index >= 0) {
      const active = nodes[index];
      if (active) {
        const manual = Date.now() < S.userScrollUntil;
        if (!manual || force) {
          const viewport = E.lyricsViewport;
          const scroll = E.lyricsScroll;
          const viewportRect = viewport.getBoundingClientRect();
          const activeRect = active.getBoundingClientRect();
          const top = Math.max(0, scroll.scrollTop + activeRect.top - viewportRect.top - viewport.clientHeight * 0.42 + activeRect.height / 2);
          if (force) {
            scroll.scrollTop = top;
          } else if (!REDUCED) {
            scroll.scrollTo({ top, behavior: 'smooth' });
          } else {
            scroll.scrollTop = top;
          }
        }
      }
    }
    renderHomeLyric(true);
  }

  function renderProgress(force = false) {
    if (!S.media) return;
    const position = currentPosition();
    const duration = S.duration || num(S.media.duration);
    const pct = duration > 0 ? clamp(position / duration, 0, 1) : 0;
    if (!S.seeking) {
      const value = Math.round(pct * 1000);
      if (E.homeSeek.value !== String(value)) E.homeSeek.value = String(value);
      if (E.lyricsSeek.value !== String(value)) E.lyricsSeek.value = String(value);
      setRangeFill(E.homeSeek, pct);
      setRangeFill(E.lyricsSeek, pct);
    }
    const second = Math.floor(position);
    if (force || second !== S.lastPaintedSecond) {
      S.lastPaintedSecond = second;
      setText(E.homePosition, fmtDuration(position));
      setText(E.lyricsPosition, fmtDuration(position));
      setText(E.homeDuration, fmtDuration(duration));
      setText(E.lyricsDuration, fmtDuration(duration));
    }
  }

  function setRangeFill(node, ratio) {
    if (!node) return;
    node.style.setProperty('--p', `${clamp(ratio, 0, 1) * 100}%`);
  }

  function renderPerf() {
    const state = S.lastState;
    if (!state) return;
    const cpu = num(state.cpu && state.cpu.percent);
    const ram = num(state.memory && state.memory.percent);
    setText(E.perfCpu, Math.round(cpu));
    setText(E.perfRam, Math.round(ram));
    E.cpuRing.style.setProperty('--v', String(clamp(cpu, 0, 100)));
    E.ramRing.style.setProperty('--v', String(clamp(ram, 0, 100)));
    const freq = num(state.cpu && state.cpu.freq);
    setText(E.perfCpuDetail, `${state.cpu && state.cpu.logical ? `${num(state.cpu.logical)} 线程` : '--'}${freq ? ` · ${(freq / 1000).toFixed(2)} GHz` : ''}`);
    setText(E.perfRamDetail, `${fmtBytes(state.memory && state.memory.used)} / ${fmtBytes(state.memory && state.memory.total)}`);
    setText(E.perfCores, `${num(state.cpu && state.cpu.logical)} 线程`);
    setText(E.perfFreq, freq ? `${(freq / 1000).toFixed(2)} GHz` : '--');
    setText(E.perfDown, fmtRate(state.net && state.net.down_bps));
    setText(E.perfUp, fmtRate(state.net && state.net.up_bps));
    setText(E.perfNetTotal, state.net && state.net.latency_ms != null ? `${num(state.net.latency_ms)} ms` : '实时');
    E.perfDown.title = fmtRate(state.net && state.net.down_bps);
    E.perfUp.title = fmtRate(state.net && state.net.up_bps);

    const perCore = (state.cpu && Array.isArray(state.cpu.per_core)) ? state.cpu.per_core : [];
    if (perCore.length !== S.lastCoreCount) {
      S.lastCoreCount = perCore.length;
      E.coreBars.textContent = '';
      perCore.forEach(() => {
        const col = document.createElement('div');
        col.className = 'core';
        const fill = document.createElement('i');
        col.appendChild(fill);
        E.coreBars.appendChild(col);
      });
    }
    $$('.core', E.coreBars).forEach((col, i) => {
      const fill = col.firstElementChild;
      if (fill) fill.style.height = `${clamp(num(perCore[i]), 2, 100)}%`;
    });

    if (state.gpu) {
      E.gpuPanel.hidden = false;
      E.perfTwo.classList.remove('no-gpu');
      setText(E.gpuName, state.gpu.name || 'GPU');
      setText(E.gpuUsage, Math.round(num(state.gpu.usage)));
      setText(E.gpuTemp, state.gpu.temp != null ? `${state.gpu.temp}°C` : '--°C');
      setText(E.gpuVram, state.gpu.mem_total ? `${(num(state.gpu.mem_used) / 1024 ** 3).toFixed(1)} / ${(num(state.gpu.mem_total) / 1024 ** 3).toFixed(0)} GB` : '-- GB');
      E.gpuBar.style.width = `${clamp(num(state.gpu.mem_percent), 0, 100)}%`;
      setText(E.gpuPower, state.gpu.power != null ? `${state.gpu.power} W${state.gpu.power_limit ? ` / ${state.gpu.power_limit} W` : ''}` : '--');
    } else {
      E.gpuPanel.hidden = true;
      E.perfTwo.classList.add('no-gpu');
    }

    const disk = state.disk || {};
    setText(E.diskPercent, Math.round(num(disk.percent)));
    setText(E.diskLabel, disk.drive || 'C:');
    setText(E.diskFree, `${fmtBytes(disk.free)} 可用`);
    setText(E.diskIO, `读 ${fmtRate(disk.read_bps)} · 写 ${fmtRate(disk.write_bps)}`);
    E.diskBar.style.width = `${clamp(num(disk.percent), 0, 100)}%`;
    if (Array.isArray(disk.volumes)) {
      E.volumeList.innerHTML = disk.volumes.map((volume) => `<span><b>${escapeHTML(volume.mount || '')}</b> ${Math.round(num(volume.percent))}%</span>`).join('');
    }
    setText(E.procCount, `${num(state.processes && state.processes.count)} 个进程`);
    renderProcesses(state.processes && state.processes.top);

    const host = state.host || {};
    setText(E.hostName, host.name || '--');
    setText(E.hostOs, `${host.os || '--'}${host.os_version ? ` · ${host.os_version}` : ''}`);
    setText(E.hostCpu, host.cpu || '--');
    setText(E.hostIp, host.ip || '--');
    setText(E.hostBoot, fmtBoot(host.boot_ts));

    drawPerfCharts(state);
    drawHomeSparks(state);
  }

  function renderProcesses(processes) {
    const list = Array.isArray(processes) ? processes.slice(0, 6) : [];
    const signature = list.map((p) => `${p.pid}:${p.name}:${Math.round(num(p.cpu))}:${p.mem}`).join('|');
    if (signature === S.lastProcSignature) return;
    S.lastProcSignature = signature;
    E.procList.textContent = '';
    if (!list.length) {
      const empty = document.createElement('div');
      empty.className = 'panel-hint';
      empty.textContent = '暂时没有数据';
      E.procList.appendChild(empty);
      return;
    }
    list.forEach((proc, index) => {
      const row = document.createElement('div');
      row.className = 'proc-row';
      const rank = document.createElement('span');
      rank.className = 'proc-rank';
      rank.textContent = String(index + 1).padStart(2, '0');
      const name = document.createElement('span');
      name.className = 'proc-name';
      name.textContent = proc.name || '?';
      name.title = `${proc.name || '?'} · PID ${proc.pid}`;
      const bar = document.createElement('span');
      bar.className = 'proc-bar';
      const fill = document.createElement('i');
      fill.style.width = `${clamp(num(proc.cpu) * 2.5, 2, 100)}%`;
      bar.appendChild(fill);
      const cpu = document.createElement('span');
      cpu.className = 'proc-cpu';
      cpu.textContent = `${num(proc.cpu).toFixed(1)}%`;
      const mem = document.createElement('span');
      mem.className = 'proc-mem';
      mem.textContent = fmtBytes(proc.mem);
      row.append(rank, name, bar, cpu, mem);
      E.procList.appendChild(row);
    });
  }

  function drawSpectrum(canvas, smooth, now) {
    if (!canvas) return;
    const prepared = prepareCanvas(canvas);
    if (!prepared) return;
    const { ctx, width, height } = prepared;
    const fresh = S.spectrumAt > 0 && now - S.spectrumAt < 1600;
    const playing = !!(S.media && S.media.active && S.playing);
    const source = fresh ? S.spectrumBins : null;
    const count = 32;
    const gap = Math.max(2, width * 0.0045);
    const barWidth = Math.max(1.5, (width - gap * (count - 1)) / count);
    const gradient = ctx.createLinearGradient(0, height, 0, 0);
    gradient.addColorStop(0, 'rgba(67, 214, 166, .30)');
    gradient.addColorStop(0.55, 'rgba(107, 245, 200, .82)');
    gradient.addColorStop(1, 'rgba(127, 179, 255, .95)');
    ctx.fillStyle = gradient;
    ctx.shadowColor = 'rgba(107, 245, 200, .22)';
    ctx.shadowBlur = 7;
    for (let i = 0; i < count; i += 1) {
      const target = source ? num(source[i]) : 0;
      const prev = num(smooth[i]);
      const eased = target > prev ? prev * 0.32 + target * 0.68 : prev * 0.82 + target * 0.18;
      smooth[i] = playing || target > 0 ? eased : eased * 0.9;
      const value = clamp(smooth[i], 0, 1);
      const barHeight = Math.max(1.2, value * (height - 3));
      const x = i * (barWidth + gap);
      const y = height - barHeight;
      ctx.beginPath();
      if (typeof ctx.roundRect === 'function') {
        ctx.roundRect(x, y, barWidth, barHeight, Math.min(2.5, barWidth / 2));
      } else {
        ctx.rect(x, y, barWidth, barHeight);
      }
      ctx.fill();
    }
    ctx.shadowBlur = 0;
    ctx.fillStyle = 'rgba(255, 255, 255, .075)';
    ctx.fillRect(0, height - 1, width, 1);
  }

  function drawSpectrumFrame(now) {
    if (S.activeTab === 'home') drawSpectrum(E.homeSpectrum, S.spectrumHome, now);
    else if (S.activeTab === 'lyrics') drawSpectrum(E.lyricsSpectrum, S.spectrumLyrics, now);
  }

  function renderProcessPage(force = false) {
    const state = S.lastState;
    if (!state) return;
    const memory = state.memory || {};
    const processes = state.processes || {};
    setText(E.procMemory, `${Math.round(num(memory.percent))}%`);
    setText(E.procMemoryFree, `${fmtBytes(memory.available)} 可用`);
    setText(E.procTotal, `${num(processes.count)}`);
    const sampledAt = num(processes.sampled_at);
    if (sampledAt) {
      const age = Math.max(0, Math.round((Date.now() - sampledAt) / 1000));
      setText(E.procSample, age <= 1 ? '刚刚' : `${age} 秒前`);
    } else {
      setText(E.procSample, '--');
    }
    if (S.lastCleanup) {
      setText(E.procLastClean, fmtShortTime(S.lastCleanup.at));
      const trimmed = num(S.lastCleanup.trimmed);
      const freed = num(S.lastCleanup.freed);
      setText(E.procLastCleanDetail, freed > 0 ? `释放 ${fmtBytes(freed)}` : trimmed ? `整理 ${trimmed} 个` : '已完成');
    } else {
      setText(E.procLastClean, '--');
      setText(E.procLastCleanDetail, '尚未清理');
    }
    E.procSortButtons.forEach((button) => button.classList.toggle('is-active', button.dataset.sort === S.processSort));
    const rows = (Array.isArray(processes.top) ? processes.top.slice() : []).sort((a, b) => {
      if (S.processSort === 'mem') return num(b.mem) - num(a.mem);
      return num(b.cpu) - num(a.cpu) || num(b.mem) - num(a.mem);
    }).slice(0, 40);
    const signature = `${S.processSort}|${rows.map((p) => `${p.pid}:${p.name}:${Math.round(num(p.cpu))}:${p.mem}`).join('|')}`;
    if (!force && signature === S.procPageSig) return;
    S.procPageSig = signature;
    const list = E.processListFull;
    list.textContent = '';
    if (!rows.length) {
      const empty = document.createElement('div');
      empty.className = 'process-list-empty';
      empty.textContent = '等待进程数据…';
      list.appendChild(empty);
      return;
    }
    rows.forEach((proc, index) => {
      const row = document.createElement('div');
      row.className = 'proc-full-row';
      const rank = document.createElement('span');
      rank.className = 'proc-rank';
      rank.textContent = String(index + 1).padStart(2, '0');
      const info = document.createElement('div');
      info.className = 'proc-info';
      const name = document.createElement('div');
      name.className = 'proc-full-name';
      name.textContent = proc.name || '?';
      name.title = `${proc.name || '?'} · PID ${proc.pid}`;
      const sub = document.createElement('div');
      sub.className = 'proc-full-sub';
      sub.textContent = `PID ${proc.pid}`;
      info.append(name, sub);
      const cpu = document.createElement('span');
      cpu.className = 'proc-full-cpu';
      cpu.textContent = `${num(proc.cpu).toFixed(1)}%`;
      const mem = document.createElement('span');
      mem.className = 'proc-full-mem';
      mem.textContent = fmtBytes(proc.mem);
      row.append(rank, info, cpu, mem);
      list.appendChild(row);
    });
  }

  function cleanupMemory() {
    if (!S.connected) { toast('电脑还没有连接'); return; }
    if (S.cleanupBusy) return;
    openConfirm({
      title: '释放电脑内存？',
      body: '会整理后台程序的工作集，不会结束任何程序。部分大型程序可能需要重新加载，建议先保存正在编辑的内容。',
      okText: '开始清理',
      icon: 'i-ram',
      onConfirm: runMemoryCleanup
    });
  }

  async function runMemoryCleanup() {
    if (S.cleanupBusy) return;
    S.cleanupBusy = true;
    const button = E.cleanupMemoryBtn;
    const original = button.innerHTML;
    button.disabled = true;
    button.textContent = '整理中…';
    toast('正在整理电脑内存，请稍候…', 5000);
    const response = await sendCommand('cleanup_memory', {}, 30000);
    button.disabled = false;
    button.innerHTML = original;
    S.cleanupBusy = false;
    if (response && response.ok && response.data) {
      const data = response.data;
      S.lastCleanup = {
        at: Date.now(),
        freed: num(data.freed_bytes),
        trimmed: num(data.trimmed)
      };
      store.set('pulse.lastCleanup', JSON.stringify(S.lastCleanup));
      const freed = num(data.freed_bytes);
      const trimmed = num(data.trimmed);
      toast(freed > 0
        ? `已整理 ${trimmed} 个进程 · 可用内存 +${fmtBytes(freed)}`
        : `已整理 ${trimmed} 个进程 · 当前内存已比较充裕`);
      S.procPageSig = '';
      renderProcessPage(true);
    } else {
      toast((response && response.message) || '内存清理失败');
    }
  }

  function renderTools() {
    const state = S.lastState;
    if (!state) return;
    const volume = state.volume || {};
    const level = clamp(num(volume.level), 0, 100);
    if (!S.volumeDragging) {
      E.volumeSlider.value = String(level);
      setRangeFill(E.volumeSlider, level / 100);
      setText(E.volPercent, `${level}%`);
    }
    const available = volume.available !== false;
    E.volumeSlider.disabled = !available || !!state.demo;
    E.volumeMute.disabled = !available || !!state.demo;
    setText(E.volumeHint, state.demo ? '演示模式不修改系统音量' : available ? '拖动滑块实时调节电脑音量' : '当前无法控制系统音量');
    const muted = !!volume.muted || S.muteLocal;
    setIcon(E.volumeIcon, muted ? 'i-mute' : 'i-volume');
    E.volumeMute.classList.toggle('is-muted', muted);

    const usb = state.usb || {};
    const host = state.host || {};
    const native = S.nativeInfo;
    const model = (native && native.model) || usb.model || 'PulseDeck';
    setText(E.deviceName, model);
    setText(E.deviceSub, usb.connected ? `USB 直连 · ${usb.serial || ''}` : usb.authorized ? '已授权，正在建立通道' : '等待 USB 数据线');
    setHTML(E.toolsLinkBadge, `<svg class="icon"><use href="#i-usb"></use></svg>${usb.connected ? 'USB 直连' : S.connected ? '本地通道' : '未连接'}`);
    setText(E.deviceStatus, S.connected ? (usb.connected ? 'USB ONLINE' : 'ONLINE') : 'OFFLINE');
    E.deviceStatus.classList.toggle('offline', !S.connected);
    setText(E.deviceHost, host.name || '--');
    setText(E.deviceConn, S.connected ? (usb.connected ? 'USB 数据线' : 'WebSocket') : '未连接');
    setText(E.deviceVersion, state.server ? `v${state.server.version}` : 'v1.1.0');
    setText(E.settingsVersion, `PulseDeck ${state.server ? `v${state.server.version}` : 'v1.1.0'} · 设置只保存在这台手机`);
  }

  function renderConnectionDetails() {
    const state = S.lastState;
    const usb = state ? state.usb || {} : {};
    const host = state ? state.host || {} : {};
    const native = S.nativeInfo;
    setText(E.diagWs, S.connected ? '已连接' : S.connecting ? '正在连接' : '已断开');
    setText(E.diagUsb, usb.connected ? `已建立${usb.serial ? ` · ${usb.serial}` : ''}` : usb.status === 'unauthorized' ? '等待手机授权' : usb.status === 'no_device' ? '未检测到设备' : usb.status === 'demo' ? '演示模式' : '未建立');
    setText(E.diagPhone, (native && native.model) || usb.model || '--');
    setText(E.diagHost, host.name ? `${host.name} · ${host.ip || ''}` : '--');
    setText(E.diagVersion, state && state.server ? `v${state.server.version} · ${state.server.demo ? '演示' : '实时'}` : '--');
    setText(E.diagError, state && state.server && state.server.demo ? '无（演示模式）' : (usb.last_error || S.lastError || '无'));
  }

  /* ------------------------------------------------------------------ settings */
  function setSwitch(node, on) {
    if (!node) return;
    node.classList.toggle('is-on', !!on);
    node.setAttribute('aria-checked', on ? 'true' : 'false');
  }

  function applyAwake() {
    if (!NATIVE || !NATIVE.keepAwake) {
      E.keepAwakeRow.classList.add('is-disabled');
      setText(E.keepAwakeHint, '仅 App 内可用，浏览器预览不支持');
      return;
    }
    E.keepAwakeRow.classList.remove('is-disabled');
    setText(E.keepAwakeHint, 'App 在前台时不自动熄屏');
    try { NATIVE.keepAwake(!!S.settings.awake); } catch (_) {}
  }

  function applySettings(redraw = false) {
    const s = S.settings;
    const root = document.documentElement;
    root.dataset.theme = THEMES.includes(s.theme) ? s.theme : 'mint';
    root.dataset.lyric = LYRIC_SIZES.includes(s.lyric) ? s.lyric : 'm';
    root.dataset.motion = s.motion ? 'on' : 'off';
    $$('.theme-chip', E.themeGrid).forEach((chip) => {
      const active = chip.dataset.theme === s.theme;
      chip.classList.toggle('is-active', active);
      chip.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    $$('button', E.lyricSizeSeg).forEach((button) => {
      const active = button.dataset.size === s.lyric;
      button.classList.toggle('is-active', active);
      button.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    setSwitch(E.setSeconds, s.seconds);
    setSwitch(E.setMotion, s.motion);
    setSwitch(E.setAwake, s.awake);
    applyAwake();
    updateClock();
    if (redraw && S.lastState) {
      drawHomeSparks(S.lastState);
      drawPerfCharts(S.lastState);
    }
    if (S.ambientOpen) renderAmbient();
  }

  /* ------------------------------------------------------------- ambient clock */
  function renderAmbient(now = new Date()) {
    const state = S.lastState || {};
    const media = state.media || {};
    const active = !!media.active;
    const week = ['日', '一', '二', '三', '四', '五', '六'][now.getDay()];
    const uptime = state.host && state.host.uptime ? ` · 已运行 ${state.host.uptime}` : '';
    setText(E.ambientTime, clockText(now));
    setText(E.ambientDate, `${now.getMonth() + 1}月${now.getDate()}日 周${week}${uptime}`);
    setText(E.ambientTitle, active ? (media.title || '未知曲目') : '电脑很安静');
    setText(E.ambientArtist, active
      ? ([media.artist, media.album].filter(Boolean).join(' · ') || media.source_label || '正在播放')
      : '在电脑上播放音乐后会显示在这里');
    const art = active && S.artUrl ? S.artUrl : '';
    if (art !== S.ambientArtUrl) {
      S.ambientArtUrl = art;
      E.ambientCover.classList.toggle('has-art', !!art);
      E.ambient.classList.toggle('has-art', !!art);
      if (art) E.ambientArt.src = art;
      else E.ambientArt.removeAttribute('src');
      E.ambientBg.style.backgroundImage = art ? `url("${art}")` : '';
    }
    setText(E.ambientCpu, fmtPercent(state.cpu && state.cpu.percent));
    setText(E.ambientRam, fmtPercent(state.memory && state.memory.percent));
    setText(E.ambientNet, `↓ ${fmtRate(state.net && state.net.down_bps)}`);
    setText(E.ambientBattery, state.battery && state.battery.percent != null
      ? `${Math.round(num(state.battery.percent))}%` : '--');
    const usb = state.usb || {};
    setText(E.ambientUsb, usb.connected ? 'USB 已连接' : S.connected ? '本机直连' : '未连接');
    /* nudge the whole face a few pixels every minute: keeps OLED panels even */
    const x = ((now.getMinutes() % 3) - 1) * 4;
    const y = ((Math.floor(now.getMinutes() / 3) % 3) - 1) * 3;
    E.ambientInner.style.transform = `translate(${x}px, ${y}px)`;
  }

  function openAmbient() {
    if (S.ambientOpen) return;
    S.ambientOpen = true;
    S.ambientArtUrl = '';
    E.ambient.classList.add('is-on');
    E.ambient.setAttribute('aria-hidden', 'false');
    renderAmbient();
    haptic(8);
  }

  function closeAmbient() {
    if (!S.ambientOpen) return;
    S.ambientOpen = false;
    E.ambient.classList.remove('is-on');
    E.ambient.setAttribute('aria-hidden', 'true');
    haptic(5);
  }

  function toggleAmbient() { if (S.ambientOpen) closeAmbient(); else openAmbient(); }

  /* --------------------------------------------------------------- PC screen */
  function screenStampName(now = new Date()) {
    const pad = (n) => String(n).padStart(2, '0');
    return `PulseDeck-${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}-${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}.png`;
  }

  async function captureScreen(openViewer = true) {
    if (S.screenBusy) return;
    S.screenBusy = true;
    haptic(7);
    E.screenShot.classList.add('is-busy');
    setText(E.screenStamp, '正在拍摄…');
    const started = performance.now();
    const url = `${HTTP_BASE}/api/screenshot?t=${Date.now()}`;
    try {
      const response = await fetch(url, { cache: 'no-store' });
      if (!response.ok) {
        let message = `截屏失败（${response.status}）`;
        try {
          const data = await response.json();
          if (data && data.error) message = data.error;
        } catch (_) {}
        throw new Error(message);
      }
      const blob = await response.blob();
      const objectUrl = URL.createObjectURL(blob);
      const name = response.headers.get('X-PulseDeck-Name') || screenStampName();
      const width = response.headers.get('X-PulseDeck-Width') || '';
      const height = response.headers.get('X-PulseDeck-Height') || '';
      if (S.screen && S.screen.objectUrl) URL.revokeObjectURL(S.screen.objectUrl);
      S.screen = {
        name,
        objectUrl,
        at: Date.now(),
        width,
        height,
        downloadUrl: `${HTTP_BASE}/api/screenshot/file/${encodeURIComponent(name)}`,
      };
      E.screenThumbImg.src = objectUrl;
      E.screenThumb.hidden = false;
      setText(E.screenStamp, `刚刚 · ${fmtShortTime(S.screen.at)}`);
      if (openViewer) openScreenViewer();
      toast(`截屏完成 · ${Math.round(performance.now() - started)} ms`);
    } catch (error) {
      setText(E.screenStamp, '截屏失败，再试一次');
      toast(error && error.message ? error.message : '截屏失败');
    } finally {
      S.screenBusy = false;
      E.screenShot.classList.remove('is-busy');
    }
  }

  function openScreenViewer() {
    if (!S.screen) return;
    E.screenImage.src = S.screen.objectUrl || S.screen.downloadUrl;
    const size = S.screen.width && S.screen.height ? `${S.screen.width} × ${S.screen.height}` : '';
    setText(E.screenMeta, [size, `拍摄于 ${fmtShortTime(S.screen.at)}`].filter(Boolean).join(' · '));
    setText(E.screenTitle, '电脑屏幕');
    E.screenModal.classList.add('is-open');
    E.screenModal.setAttribute('aria-hidden', 'false');
    S.screenOpen = true;
  }

  function closeScreenViewer() {
    E.screenModal.classList.remove('is-open');
    E.screenModal.setAttribute('aria-hidden', 'true');
    S.screenOpen = false;
  }

  function saveScreenToPhone() {
    if (!S.screen) return;
    const name = S.screen.name || screenStampName();
    if (NATIVE && NATIVE.downloadFile) {
      let ok = false;
      try { ok = !!NATIVE.downloadFile(S.screen.downloadUrl, name, 'image/png'); } catch (_) {}
      toast(ok ? '已保存到手机 Download/PulseDeck/' : '保存失败');
      return;
    }
    const anchor = document.createElement('a');
    anchor.href = S.screen.objectUrl || S.screen.downloadUrl;
    anchor.download = name;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    toast('已开始下载');
  }

  /* ------------------------------------------------------------------ charts */
  function prepareCanvas(canvas) {
    if (!canvas) return null;
    const width = Math.floor(canvas.clientWidth);
    const height = Math.floor(canvas.clientHeight || canvas.height);
    if (width < 10 || height < 10) return null;
    const dpr = Math.min(2.5, window.devicePixelRatio || 1);
    if (canvas.width !== Math.floor(width * dpr) || canvas.height !== Math.floor(height * dpr)) {
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
    }
    const ctx = canvas.getContext('2d');
    if (!ctx) return null;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, width, height);
    return { ctx, width, height };
  }

  function cssVar(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || '#6bf5c8';
  }

  function drawSpark(canvas, values, color, fixedMax) {
    const prepared = prepareCanvas(canvas);
    if (!prepared) return;
    const { ctx, width, height } = prepared;
    const data = Array.isArray(values) ? values.map((v) => Math.max(0, num(v))) : [];
    if (!data.length) return;
    const max = Math.max(fixedMax || 0, ...data, 1);
    const pad = 2;
    const stepX = width / Math.max(1, data.length - 1);
    const points = data.map((value, i) => ({
      x: i * stepX,
      y: height - pad - (Math.min(value, max) / max) * (height - pad * 2)
    }));
    const gradient = ctx.createLinearGradient(0, 0, 0, height);
    gradient.addColorStop(0, hexToRgba(color, .34));
    gradient.addColorStop(1, hexToRgba(color, 0));
    ctx.beginPath();
    ctx.moveTo(points[0].x, height);
    points.forEach((point) => ctx.lineTo(point.x, point.y));
    ctx.lineTo(points[points.length - 1].x, height);
    ctx.closePath();
    ctx.fillStyle = gradient;
    ctx.fill();
    ctx.beginPath();
    points.forEach((point, i) => { if (i === 0) ctx.moveTo(point.x, point.y); else ctx.lineTo(point.x, point.y); });
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.35;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.stroke();
    const last = points[points.length - 1];
    ctx.beginPath();
    ctx.arc(last.x, last.y, 2.1, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
  }

  function hexToRgba(hex, alpha) {
    const value = hex.replace('#', '');
    if (value.length === 3) {
      return `rgba(${parseInt(value[0] + value[0], 16)},${parseInt(value[1] + value[1], 16)},${parseInt(value[2] + value[2], 16)},${alpha})`;
    }
    if (value.length >= 6) {
      return `rgba(${parseInt(value.slice(0, 2), 16)},${parseInt(value.slice(2, 4), 16)},${parseInt(value.slice(4, 6), 16)},${alpha})`;
    }
    return `rgba(107,245,200,${alpha})`;
  }

  function drawHomeSparks(state) {
    if (S.activeTab !== 'home' || !state) return;
    const history = state.history || {};
    drawSpark(document.querySelector('[data-spark="cpu"]'), history.cpu, cssVar('--mint'), 100);
    drawSpark(document.querySelector('[data-spark="ram"]'), history.ram, cssVar('--blue'), 100);
    drawSpark(document.querySelector('[data-spark="down"]'), history.down, cssVar('--amber'));
    if (state.gpu) drawSpark(document.querySelector('[data-spark="gpu"]'), history.gpu, cssVar('--violet'), 100);
    else drawSpark(document.querySelector('[data-spark="gpu"]'), history.disk || [], cssVar('--violet'), 100);
  }

  function drawPerfCharts(state) {
    if (!state) return;
    if (S.activeTab !== 'perf') return;
    const history = state.history || {};
    const chart = prepareCanvas(E.perfChart);
    if (chart) {
      const { ctx, width, height } = chart;
      const pad = { top: 8, right: 3, bottom: 6, left: 3 };
      const w = width - pad.left - pad.right;
      const h = height - pad.top - pad.bottom;
      ctx.strokeStyle = 'rgba(255,255,255,.055)';
      ctx.lineWidth = 1;
      [0, .5, 1].forEach((ratio) => {
        ctx.beginPath();
        ctx.moveTo(pad.left, pad.top + h * ratio);
        ctx.lineTo(width - pad.right, pad.top + h * ratio);
        ctx.stroke();
      });
      const series = [
        { values: history.cpu || [], color: cssVar('--mint'), fill: true },
        { values: history.ram || [], color: cssVar('--blue'), fill: false }
      ];
      series.forEach((entry) => {
        const data = entry.values.map((v) => clamp(num(v), 0, 100));
        if (data.length < 2) return;
        const stepX = w / Math.max(1, data.length - 1);
        const points = data.map((value, i) => ({ x: pad.left + i * stepX, y: pad.top + h - value / 100 * h }));
        if (entry.fill) {
          const gradient = ctx.createLinearGradient(0, pad.top, 0, height);
          gradient.addColorStop(0, hexToRgba(entry.color, .28));
          gradient.addColorStop(1, hexToRgba(entry.color, .01));
          ctx.beginPath();
          ctx.moveTo(points[0].x, height - pad.bottom);
          points.forEach((p) => ctx.lineTo(p.x, p.y));
          ctx.lineTo(points[points.length - 1].x, height - pad.bottom);
          ctx.closePath();
          ctx.fillStyle = gradient;
          ctx.fill();
        }
        ctx.beginPath();
        points.forEach((p, i) => {
          if (i === 0) { ctx.moveTo(p.x, p.y); return; }
          const prev = points[i - 1];
          const midX = (prev.x + p.x) / 2;
          ctx.bezierCurveTo(midX, prev.y, midX, p.y, p.x, p.y);
        });
        ctx.strokeStyle = entry.color;
        ctx.lineWidth = 1.7;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
        ctx.stroke();
        const last = points[points.length - 1];
        ctx.beginPath();
        ctx.arc(last.x, last.y, 2.4, 0, Math.PI * 2);
        ctx.fillStyle = entry.color;
        ctx.fill();
      });
    }
    const gpuChart = prepareCanvas(E.gpuChart);
    if (gpuChart && state.gpu) {
      const { ctx, width, height } = gpuChart;
      const data = (history.gpu || []).map((v) => clamp(num(v), 0, 100));
      if (data.length >= 2) {
        const stepX = width / Math.max(1, data.length - 1);
        const points = data.map((value, i) => ({ x: i * stepX, y: height - 3 - (value / 100) * (height - 6) }));
        const gradient = ctx.createLinearGradient(0, 0, 0, height);
        gradient.addColorStop(0, hexToRgba(cssVar('--violet'), .3));
        gradient.addColorStop(1, hexToRgba(cssVar('--violet'), 0));
        ctx.beginPath();
        ctx.moveTo(points[0].x, height);
        points.forEach((p) => ctx.lineTo(p.x, p.y));
        ctx.lineTo(points[points.length - 1].x, height);
        ctx.closePath();
        ctx.fillStyle = gradient;
        ctx.fill();
        ctx.beginPath();
        points.forEach((p, i) => { if (i === 0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y); });
        ctx.strokeStyle = cssVar('--violet');
        ctx.lineWidth = 1.25;
        ctx.stroke();
      }
    }
    const netChart = prepareCanvas(E.netChart);
    if (netChart) {
      const { ctx, width, height } = netChart;
      const down = (history.down || []).map((v) => Math.max(0, num(v)));
      const up = (history.up || []).map((v) => Math.max(0, num(v)));
      const max = Math.max(1, ...down, ...up);
      const draw = (data, color) => {
        if (data.length < 2) return;
        const stepX = width / Math.max(1, data.length - 1);
        ctx.beginPath();
        data.forEach((value, i) => {
          const x = i * stepX;
          const y = height - 3 - Math.sqrt(value / max) * (height - 6);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = color;
        ctx.lineWidth = 1.25;
        ctx.lineCap = 'round';
        ctx.stroke();
      };
      draw(down, cssVar('--mint'));
      draw(up, cssVar('--blue'));
    }
  }

  /* -------------------------------------------------------------- connection */
  function updateConnectionUI() {
    const usb = S.lastState && S.lastState.usb ? S.lastState.usb : {};
    E.connPill.classList.toggle('is-online', S.connected && S.gotState);
    E.connPill.classList.toggle('is-offline', !S.connected);
    if (S.connected && S.gotState) {
      setText(E.connText, usb.connected ? 'USB · 已连接' : S.lastState.demo ? '演示 · 在线' : '已连接');
    } else if (S.connected) {
      setText(E.connText, '等待数据');
    } else if (S.connecting) {
      setText(E.connText, S.attempts > 1 ? '重新连接…' : '连接中');
    } else {
      setText(E.connText, '未连接');
    }
    const status = S.connected && S.gotState ? (usb.connected ? 'USB ONLINE' : 'ONLINE') : 'OFFLINE';
    setText(E.deviceStatus, status);
    E.deviceStatus.classList.toggle('offline', !(S.connected && S.gotState));
    if (S.connected && S.gotState) setText(E.deviceConn, usb.connected ? 'USB 数据线' : 'WebSocket');
    if (!S.overlayHidden) updateOverlayText();
    if (S.sheetOpen) renderConnectionDetails();
  }

  function showOverlay() {
    S.overlayHidden = false;
    E.connectOverlay.classList.remove('is-hidden');
    updateOverlayText();
  }
  function hideOverlay() {
    if (S.overlayHidden) return;
    S.overlayHidden = true;
    E.connectOverlay.classList.add('is-hidden');
  }

  function updateOverlayText() {
    if (S.overlayHidden) return;
    if (S.connected && !S.gotState) {
      setText(E.connectTitle, '已经连上电脑');
      setText(E.connectSub, '正在等待第一帧数据…');
    } else if (S.connected && S.gotState) {
      setText(E.connectTitle, '连接成功');
    } else if (S.attempts >= 3) {
      setText(E.connectTitle, '还没有找到电脑');
      setText(E.connectSub, '保持数据线连接，并确认电脑端 start.bat 正在运行');
    } else if (S.connecting) {
      setText(E.connectTitle, '正在寻找电脑');
      setText(E.connectSub, '保持数据线连接，电脑端运行 start.bat');
    } else {
      setText(E.connectTitle, '连接断开了');
      setText(E.connectSub, '正在自动重连，也可以点下面的按钮');
    }
    const attempt = S.attempts > 0 ? `第 ${S.attempts} 次重试` : '首次连接';
    const stamp = new Date().toLocaleTimeString('zh-CN', { hour12: false });
    E.connectLog.textContent = `${stamp} · ${attempt} · ${WS_URL}\n${S.lastError || (S.connected ? 'WebSocket 已建立，等待 state 数据' : '等待电脑端服务响应…')}`;
  }

  /* ------------------------------------------------------------------- tools */
  function setSheet(open, id = 'connSheet') {
    const target = id === 'settingsSheet' ? E.settingsSheet : E.connSheet;
    const other = target === E.connSheet ? E.settingsSheet : E.connSheet;
    S.sheetOpen = !!open;
    other.classList.remove('is-open');
    target.classList.toggle('is-open', S.sheetOpen);
    E.sheetBackdrop.classList.toggle('is-open', S.sheetOpen);
    S.sheetId = S.sheetOpen ? target.id : '';
    if (S.sheetOpen && target === E.connSheet) renderConnectionDetails();
    if (S.sheetOpen && target === E.settingsSheet) applySettings();
  }

  function openConfirm(options) {
    S.confirmAction = options && options.onConfirm ? options.onConfirm : null;
    setText(E.confirmTitle, (options && options.title) || '确定操作？');
    setText(E.confirmBody, (options && options.body) || '这个操作会立即生效。');
    setText(E.confirmOk, (options && options.okText) || '确定');
    const iconUse = E.confirmIcon.querySelector('use');
    setIcon(iconUse, (options && options.icon) || 'i-lock');
    E.confirmOk.classList.toggle('danger', !(options && options.safe));
    E.confirmModal.classList.add('is-open');
    if (options && options.onOpen) options.onOpen();
  }
  function closeConfirm() {
    E.confirmModal.classList.remove('is-open');
    S.confirmAction = null;
  }

  async function performSystemAction(action, message) {
    const response = await sendCommand(action);
    if (response && response.ok) toast(response.message || message || '已完成');
    else if (response && response.message) toast(response.message);
  }

  function confirmLock() {
    openConfirm({
      title: '锁定电脑？',
      body: '电脑会立即进入锁屏界面，需要输入密码才能继续使用。',
      okText: '锁定',
      icon: 'i-lock',
      onConfirm: () => performSystemAction('lock', '已发送锁定指令')
    });
  }
  function confirmMonitor() {
    openConfirm({
      title: '关闭显示器？',
      body: '显示器会进入省电状态，移动鼠标或按键盘即可唤醒。',
      okText: '关闭屏幕',
      icon: 'i-monitor',
      onConfirm: () => performSystemAction('monitor_off', '已发送熄屏指令')
    });
  }

  async function togglePlayback() {
    if (!S.media || !S.media.active) { toast('电脑现在没有在播放音乐'); return; }
    await mediaCommand('toggle');
  }

  function readPhoneClipboard() {
    haptic(6);
    if (NATIVE && NATIVE.readClipboard) {
      try {
        const value = NATIVE.readClipboard();
        if (value) { E.clipText.value = value; toast('已读取手机剪贴板'); }
        else toast('手机剪贴板是空的');
        return;
      } catch (_) {}
    }
    if (navigator.clipboard && navigator.clipboard.readText) {
      navigator.clipboard.readText().then((value) => {
        if (value) { E.clipText.value = value; toast('已读取手机剪贴板'); }
        else toast('手机剪贴板是空的');
      }).catch(() => toast('无法读取剪贴板，请手动粘贴'));
    } else {
      toast('当前环境不支持读取剪贴板，请手动粘贴');
    }
  }

  async function sendClipboardToPc() {
    const value = (E.clipText.value || '').trim();
    if (!value) { toast('先输入或读取一些文字'); return; }
    haptic(8);
    const response = await sendCommand('clipboard_set', { text: value }, 8000);
    if (response && response.ok) toast('已写入电脑剪贴板');
    else if (response && response.message) toast(response.message);
  }

  async function readPcClipboard() {
    haptic(6);
    setText(E.pcClipText, '读取中…');
    const response = await sendCommand('clipboard_get', {}, 8000);
    if (response && response.ok) {
      const value = response.data && typeof response.data.text === 'string' ? response.data.text : '';
      setText(E.pcClipText, value || '电脑剪贴板里没有文本');
      toast(value ? '已读取电脑剪贴板' : '电脑剪贴板是空的');
    } else {
      setText(E.pcClipText, '读取失败');
      toast((response && response.message) || '读取失败');
    }
  }

  function copyPcClipboardToPhone() {
    const value = E.pcClipText.textContent || '';
    if (!value || value === '还没有读取' || value === '读取中…') { toast('先读取电脑剪贴板'); return; }
    haptic(6);
    if (NATIVE && NATIVE.copyText) { NATIVE.copyText(value); return; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(value).then(() => toast('已复制到手机剪贴板')).catch(() => fallbackCopy(value));
    } else {
      fallbackCopy(value);
    }
  }
  function fallbackCopy(value) {
    try {
      const area = document.createElement('textarea');
      area.value = value;
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      document.execCommand('copy');
      area.remove();
      toast('已复制到手机剪贴板');
    } catch (_) { toast('复制失败'); }
  }

  function taskbarAppName(process, title) {
    const key = String(process || '').toLowerCase();
    const known = [
      ['chrome', 'Chrome'], ['msedge', 'Edge'], ['firefox', 'Firefox'],
      ['code.exe', 'VS Code'], ['explorer.exe', '文件资源管理器'], ['wechat.exe', '微信'],
      ['qqmusic.exe', 'QQ音乐'], ['spotify.exe', 'Spotify'], ['deepseek harness', 'DeepSeek'],
      ['notepad.exe', '记事本'], ['winword.exe', 'Word'], ['excel.exe', 'Excel'],
      ['powerpnt.exe', 'PowerPoint'], ['steam.exe', 'Steam'], ['discord.exe', 'Discord'],
    ];
    for (const [needle, name] of known) {
      if (key.includes(needle)) return name;
    }
    if (title) return String(title).split(/\s[-–—|]\s/)[0].slice(0, 24) || '应用';
    return process ? process.replace(/\.exe$/i, '') : '应用';
  }

  function iconSource(path) {
    if (!path) return '';
    return /^https?:/i.test(path) ? path : HTTP_BASE + path;
  }

  function applyAppIcon(node, iconPath, glyph) {
    if (!node) return;
    node.textContent = '';
    node.classList.remove('has-image');
    if (!iconPath) {
      node.textContent = glyph;
      return;
    }
    const image = document.createElement('img');
    image.alt = '';
    image.loading = 'lazy';
    image.decoding = 'async';
    image.src = iconSource(iconPath);
    image.addEventListener('error', () => {
      node.classList.remove('has-image');
      node.textContent = glyph;
    }, { once: true });
    node.classList.add('has-image');
    node.appendChild(image);
  }

  function taskbarGlyph(process, name) {
    const key = String(process || '').toLowerCase();
    if (key.includes('chrome')) return 'C';
    if (key.includes('msedge')) return 'E';
    if (key.includes('code.exe')) return 'VS';
    if (key.includes('explorer.exe')) return '▣';
    if (key.includes('wechat')) return '微';
    if (key.includes('qqmusic')) return 'Q';
    if (key.includes('spotify')) return '♫';
    if (key.includes('deepseek')) return 'D';
    return (name || '?').trim().slice(0, 1).toUpperCase() || '?';
  }

  function taskbarHue(process) {
    let hash = 0;
    const text = String(process || '');
    for (let i = 0; i < text.length; i += 1) hash = (hash * 31 + text.charCodeAt(i)) >>> 0;
    return hash % 360;
  }

  function renderTaskbar(windows) {
    if (!E.taskbarList) return;
    const items = Array.isArray(windows) ? windows : [];
    setText(E.taskbarCount, `${items.length} 个窗口`);
    const signature = items.map((w) => `${w.hwnd}:${w.active ? 1 : 0}:${w.minimized ? 1 : 0}:${w.icon || ''}:${w.title}`).join('|');
    if (signature === S.taskbarSig) return;
    S.taskbarSig = signature;
    E.taskbarList.textContent = '';
    if (!items.length) {
      const empty = document.createElement('div');
      empty.className = 'taskbar-empty';
      empty.textContent = '桌面没有检测到可见窗口';
      E.taskbarList.appendChild(empty);
      return;
    }
    items.forEach((win) => {
      const name = taskbarAppName(win.process, win.title);
      const button = document.createElement('button');
      button.type = 'button';
      button.className = `taskbar-app${win.active ? ' is-active' : ''}`;
      button.title = `${name} · ${win.title || ''}`;
      button.setAttribute('aria-label', `切换到 ${name}`);
      button.addEventListener('click', () => activateWindow(win, button));
      const icon = document.createElement('span');
      icon.className = 'taskbar-icon';
      icon.style.setProperty('--tone', taskbarHue(win.process));
      applyAppIcon(icon, win.icon, taskbarGlyph(win.process, name));
      const meta = document.createElement('span');
      meta.className = 'taskbar-meta';
      const appName = document.createElement('span');
      appName.className = 'taskbar-name';
      appName.textContent = name;
      const title = document.createElement('span');
      title.className = 'taskbar-title';
      title.textContent = win.title || (win.minimized ? '已最小化' : '');
      meta.append(appName, title);
      button.append(icon, meta);
      E.taskbarList.appendChild(button);
    });
  }

  async function activateWindow(win, button) {
    if (!win || !win.hwnd || S.taskbarBusy) return;
    if (!S.connected) { toast('电脑还没有连接'); return; }
    S.taskbarBusy = true;
    if (button) button.disabled = true;
    haptic(6);
    const response = await sendCommand('activate_window', { hwnd: win.hwnd }, 6000);
    S.taskbarBusy = false;
    if (button) button.disabled = false;
    toast((response && response.message) || (response && response.ok ? '已切换窗口' : '切换失败'));
  }

  function launcherTone(name) {
    let hash = 0;
    const text = String(name || '');
    for (let i = 0; i < text.length; i += 1) hash = (hash * 33 + text.charCodeAt(i)) >>> 0;
    return hash % 360;
  }

  function launcherGlyph(name) {
    const key = String(name || '').toLowerCase();
    if (key.includes('chrome')) return 'C';
    if (key.includes('edge')) return 'E';
    if (key.includes('code')) return 'VS';
    if (key.includes('微信') || key.includes('wechat')) return '微';
    if (key.includes('qq音乐')) return 'Q';
    if (key.includes('qq')) return 'Q';
    if (key.includes('spotify')) return '♫';
    if (key.includes('资源管理器') || key.includes('explorer')) return '▣';
    if (key.includes('steam')) return 'S';
    if (key.includes('notion')) return 'N';
    if (key.includes('记事本')) return 'N';
    return (String(name || '?').trim().slice(0, 1) || '?').toUpperCase();
  }

  function launcherSelectedApps() {
    const byId = new Map(S.launcherApps.map((app) => [app.id, app]));
    return S.launcherSelected.map((id) => byId.get(id)).filter(Boolean);
  }

  function launcherAppTile(app) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'launcher-app';
    button.title = app.name;
    button.addEventListener('click', () => launchLauncherApp(app, button));
    const icon = document.createElement('span');
    icon.className = 'launcher-app-ico';
    icon.style.setProperty('--tone', launcherTone(app.name));
    applyAppIcon(icon, app.icon, launcherGlyph(app.name));
    const name = document.createElement('strong');
    name.textContent = app.name;
    const source = document.createElement('small');
    source.textContent = app.source || '应用';
    button.append(icon, name, source);
    return button;
  }

  function renderLauncher() {
    if (!E.launcherGrid) return;
    setText(E.launcherCount, `${S.launcherSelected.length} 个应用`);
    E.launcherManage.textContent = S.launcherManageMode ? '完成' : '管理';
    E.launcherMain.hidden = S.launcherManageMode;
    E.launcherManagePanel.hidden = !S.launcherManageMode;
    E.launcherGrid.textContent = '';
    const selected = launcherSelectedApps();
    if (!selected.length) {
      const empty = document.createElement('div');
      empty.className = 'launcher-empty';
      const title = document.createElement('strong');
      title.textContent = '还没有快捷应用';
      const hint = document.createElement('p');
      hint.textContent = '从电脑开始菜单里选几款常用软件，之后一按即启动。';
      const add = document.createElement('button');
      add.type = 'button';
      add.className = 'btn primary small';
      add.textContent = '添加电脑软件';
      add.addEventListener('click', () => setLauncherManage(true));
      empty.append(title, hint, add);
      E.launcherGrid.appendChild(empty);
    } else {
      selected.forEach((app) => E.launcherGrid.appendChild(launcherAppTile(app)));
      const manage = document.createElement('button');
      manage.type = 'button';
      manage.className = 'launcher-app launcher-manage-tile';
      manage.innerHTML = '<svg class="icon"><use href="#i-plus"></use></svg><strong>管理应用</strong><small>添加或移除</small>';
      manage.addEventListener('click', () => setLauncherManage(true));
      E.launcherGrid.appendChild(manage);
    }
    renderLauncherList();
  }

  function renderLauncherList() {
    if (!E.launcherList) return;
    E.launcherList.textContent = '';
    const query = String(E.launcherSearch ? E.launcherSearch.value : '').trim().toLowerCase();
    const selected = new Set(S.launcherSelected);
    const apps = S.launcherApps.filter((app) => !query || app.name.toLowerCase().includes(query));
    if (!apps.length) {
      const empty = document.createElement('div');
      empty.className = 'launcher-empty';
      empty.style.minHeight = '100px';
      empty.innerHTML = '<strong>没有找到软件</strong><p>换一个关键词试试</p>';
      E.launcherList.appendChild(empty);
      return;
    }
    apps.forEach((app) => {
      const row = document.createElement('div');
      row.className = 'launcher-row';
      const icon = document.createElement('span');
      icon.className = 'launcher-row-ico';
      icon.style.setProperty('--tone', launcherTone(app.name));
      applyAppIcon(icon, app.icon, launcherGlyph(app.name));
      const copy = document.createElement('div');
      copy.className = 'launcher-row-copy';
      const name = document.createElement('strong');
      name.textContent = app.name;
      const source = document.createElement('small');
      source.textContent = app.source || '应用';
      copy.append(name, source);
      const toggle = document.createElement('button');
      toggle.type = 'button';
      toggle.className = `launcher-toggle${selected.has(app.id) ? ' is-added' : ''}`;
      toggle.textContent = selected.has(app.id) ? '移除' : '添加';
      toggle.addEventListener('click', () => toggleLauncherApp(app, toggle));
      row.append(icon, copy, toggle);
      E.launcherList.appendChild(row);
    });
  }

  function setLauncherManage(on) {
    S.launcherManageMode = !!on;
    renderLauncher();
    if (S.launcherManageMode) {
      setTimeout(() => { if (E.launcherSearch) E.launcherSearch.focus(); }, 60);
    }
  }

  function loadLauncher() {
    if (S.launcherLoading) return;
    S.launcherLoading = true;
    fetch(`${HTTP_BASE}/api/launcher`, { cache: 'no-store' })
      .then((res) => res.ok ? res.json() : null)
      .then((data) => {
        if (!data || !data.ok) return;
        S.launcherApps = Array.isArray(data.apps) ? data.apps : [];
        S.launcherSelected = Array.isArray(data.selected) ? data.selected : [];
        S.launcherLoaded = true;
        if (S.activeTab === 'launcher') renderLauncher();
      })
      .catch(() => {})
      .finally(() => { S.launcherLoading = false; });
  }

  async function launchLauncherApp(app, button) {
    if (!app || S.launcherBusy) return;
    if (!S.connected) { toast('电脑还没有连接'); return; }
    S.launcherBusy = true;
    if (button) button.disabled = true;
    haptic(6);
    try {
      const response = await fetch(`${HTTP_BASE}/api/launcher/launch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: app.id })
      });
      const data = await response.json().catch(() => null);
      toast((data && data.message) || '正在启动');
    } catch (_) {
      toast('启动请求失败');
    } finally {
      S.launcherBusy = false;
      if (button) button.disabled = false;
    }
  }

  async function toggleLauncherApp(app, button) {
    if (!app || S.launcherBusy) return;
    S.launcherBusy = true;
    if (button) button.disabled = true;
    try {
      const response = await fetch(`${HTTP_BASE}/api/launcher/toggle`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: app.id })
      });
      const data = await response.json().catch(() => null);
      if (data && data.ok) {
        if (Array.isArray(data.apps)) S.launcherApps = data.apps;
        if (Array.isArray(data.selected)) S.launcherSelected = data.selected;
        renderLauncher();
        toast(data.message || '已更新');
      } else {
        toast((data && (data.error || data.message)) || '更新失败');
      }
    } catch (_) {
      toast('更新失败');
    } finally {
      S.launcherBusy = false;
      if (button) button.disabled = false;
    }
  }

  async function refreshLauncherApps() {
    if (S.launcherBusy) return;
    S.launcherBusy = true;
    E.launcherRefresh.disabled = true;
    try {
      const response = await fetch(`${HTTP_BASE}/api/launcher/refresh`, { method: 'POST' });
      const data = await response.json().catch(() => null);
      if (data && data.ok) {
        S.launcherApps = Array.isArray(data.apps) ? data.apps : [];
        S.launcherSelected = Array.isArray(data.selected) ? data.selected : [];
        renderLauncher();
        toast(`已扫描 ${S.launcherApps.length} 个软件`);
      } else {
        toast((data && data.error) || '扫描失败');
      }
    } catch (_) {
      toast('扫描失败');
    } finally {
      S.launcherBusy = false;
      E.launcherRefresh.disabled = false;
    }
  }

  function extractHttpUrl(text) {
    const match = String(text || '').match(/https?:\/\/[^\s<>"']+/i);
    if (!match) return '';
    return match[0].replace(/[),.;!?，。；！？）】」』]+$/g, '');
  }

  function readPhoneClipboardText() {
    if (window.Native && typeof window.Native.readClipboard === 'function') {
      try { return window.Native.readClipboard() || ''; } catch (_) {}
    }
    return '';
  }

  function normalizeQuickUrl(raw) {
    let value = String(raw || '').trim();
    if (!value) return null;
    if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(value)) {
      if (/^[a-z][a-z0-9+.-]*:/i.test(value)) return null;
      value = 'https://' + value;
    }
    try {
      const parsed = new URL(value);
      if (!['http:', 'https:'].includes(parsed.protocol)) return null;
      if (!parsed.hostname) return null;
      return parsed;
    } catch (_) {
      return null;
    }
  }

  function openQuickUrl() {
    if (!E.quickUrlModal) return;
    haptic(6);
    E.quickUrlModal.classList.add('is-open');
    E.quickUrlModal.setAttribute('aria-hidden', 'false');
    E.quickUrlInput.value = '';
    const fromClipboard = extractHttpUrl(readPhoneClipboardText());
    if (fromClipboard) E.quickUrlInput.value = fromClipboard;
    setTimeout(() => { E.quickUrlInput.focus(); E.quickUrlInput.select(); }, 80);
  }

  function closeQuickUrl() {
    if (!E.quickUrlModal) return;
    E.quickUrlModal.classList.remove('is-open');
    E.quickUrlModal.setAttribute('aria-hidden', 'true');
  }

  function pasteQuickUrlClipboard() {
    const url = extractHttpUrl(readPhoneClipboardText());
    if (!url) { toast('手机剪贴板里没有识别到网址'); return; }
    E.quickUrlInput.value = url;
    E.quickUrlInput.focus();
    E.quickUrlInput.select();
  }

  async function submitQuickUrl() {
    const parsed = normalizeQuickUrl(E.quickUrlInput.value);
    if (!parsed) { toast('请输入有效的 http / https 网址'); return; }
    if (S.quickUrlBusy) return;
    S.quickUrlBusy = true;
    E.quickUrlOpen.disabled = true;
    const response = await sendCommand('open_url', { url: parsed.href }, 8000);
    S.quickUrlBusy = false;
    E.quickUrlOpen.disabled = false;
    if (response && response.ok) {
      closeQuickUrl();
      toast(response.message || '已在电脑浏览器打开');
    } else {
      toast((response && response.message) || '打开失败');
    }
  }

  function openUrlOnPc() {
    const raw = (E.urlInput.value || '').trim();
    if (!raw) { toast('先输入一个链接'); return; }
    let url;
    try { url = new URL(raw); } catch (_) { toast('链接格式不正确'); return; }
    if (!['http:', 'https:'].includes(url.protocol)) { toast('只支持 http / https 链接'); return; }
    haptic(8);
    sendCommand('open_url', { url: url.href }).then((response) => {
      toast((response && response.message) || (response.ok ? '已在电脑浏览器打开' : '打开失败'));
    });
  }

  /* ------------------------------------------------------------------ uploads */
  function addUpload(file) {
    const item = { id: `u${Date.now()}_${Math.random().toString(36).slice(2, 6)}`, name: file.name, size: file.size, progress: 0, status: 'uploading', path: '' };
    S.uploads.unshift(item);
    if (S.uploads.length > 8) S.uploads.length = 8;
    renderUploads();
    const xhr = new XMLHttpRequest();
    xhr.open('POST', `${HTTP_BASE}/api/upload`);
    xhr.upload.onprogress = (event) => {
      if (!event.lengthComputable) return;
      item.progress = Math.min(99, Math.round(event.loaded / event.total * 100));
      renderUploads();
    };
    xhr.onload = () => {
      let data = null;
      try { data = JSON.parse(xhr.responseText); } catch (_) {}
      if (xhr.status >= 200 && xhr.status < 300 && data && data.ok) {
        item.progress = 100;
        item.status = 'done';
        item.path = data.path || data.name || '';
        toast(`已收到 ${file.name}`);
      } else {
        item.status = 'error';
        item.error = (data && data.error) || `上传失败（${xhr.status}）`;
        toast(item.error);
      }
      renderUploads();
    };
    xhr.onerror = () => {
      item.status = 'error';
      item.error = '网络中断，检查 USB 连接';
      renderUploads();
      toast(item.error);
    };
    xhr.ontimeout = xhr.onerror;
    const form = new FormData();
    form.append('file', file, file.name);
    xhr.send(form);
  }

  function renderUploads() {
    E.uploadList.textContent = '';
    S.uploads.forEach((item) => {
      const wrap = document.createElement('div');
      wrap.className = 'upload-item';
      const top = document.createElement('div');
      top.className = 'upload-top';
      const name = document.createElement('span');
      name.className = 'upload-name';
      name.textContent = item.name;
      const status = document.createElement('span');
      status.className = `upload-state ${item.status === 'done' ? 'ok' : item.status === 'error' ? 'err' : ''}`;
      status.textContent = item.status === 'done' ? '已保存' : item.status === 'error' ? '失败' : `${item.progress}%`;
      top.append(name, status);
      const bar = document.createElement('div');
      bar.className = 'upload-bar';
      const fill = document.createElement('i');
      fill.style.width = `${item.progress}%`;
      if (item.status === 'error') fill.style.background = 'var(--danger)';
      bar.appendChild(fill);
      wrap.append(top, bar);
      if (item.status === 'done' && item.path) {
        const path = document.createElement('div');
        path.className = 'upload-path';
        path.textContent = item.path;
        wrap.appendChild(path);
      }
      if (item.status === 'error' && item.error) {
        const err = document.createElement('div');
        err.className = 'upload-path';
        err.textContent = item.error;
        wrap.appendChild(err);
      }
      E.uploadList.appendChild(wrap);
    });
  }

  /* ------------------------------------------------------------- device identity */
  function deviceIdentity() {
    let id = store.get('pulse.deviceId', '');
    if (!id) {
      id = `p${Math.random().toString(36).slice(2, 10)}${Date.now().toString(36).slice(-4)}`;
      store.set('pulse.deviceId', id);
    }
    const model = (S.nativeInfo && S.nativeInfo.model) || '浏览器预览';
    return { id, name: `${model} · ${id.slice(-4).toUpperCase()}` };
  }

  function renderTransferPeers(devices = null) {
    if (!E.transferPeers) return;
    const list = Array.isArray(devices) ? devices : ((S.lastState && S.lastState.devices) || []);
    E.transferPeers.textContent = '';
    if (!list.length) {
      const empty = document.createElement('span');
      empty.className = 'transfer-peer';
      empty.textContent = '等待设备连接…';
      E.transferPeers.appendChild(empty);
      return;
    }
    list.forEach((device) => {
      const own = !!S.deviceId && device.id === S.deviceId;
      const chip = document.createElement('span');
      chip.className = `transfer-peer${own ? ' is-own' : ''}`;
      const dot = document.createElement('i');
      const label = document.createElement('span');
      label.textContent = `${device.label || 'PulseDeck'}${own ? ' · 本机' : ''}`;
      chip.append(dot, label);
      E.transferPeers.appendChild(chip);
    });
  }

  /* ------------------------------------------------------- transfer assistant */
  function transferTime(ts) {
    const date = new Date(ts || Date.now());
    return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
  }

  function transferDay(ts) {
    const date = new Date(ts || Date.now());
    const now = new Date();
    if (date.toDateString() === now.toDateString()) return '今天';
    return `${date.getMonth() + 1}月${date.getDate()}日`;
  }

  function transferNode(message) {
    const own = message.sender === 'phone' && (message.sender_id ? message.sender_id === S.deviceId : true);
    const mine = own;
    const row = document.createElement('div');
    row.className = `transfer-msg${mine ? ' mine' : ''}`;
    const avatar = document.createElement('div');
    avatar.className = 'transfer-avatar';
    avatar.textContent = mine ? '本机' : (message.sender === 'pc' ? 'PC' : '设备');
    const body = document.createElement('div');
    body.className = 'transfer-body';
    const meta = document.createElement('div');
    meta.className = 'transfer-meta';
    const who = document.createElement('b');
    who.textContent = message.sender_name || (mine ? '手机' : message.sender === 'pc' ? '电脑' : '手机');
    const when = document.createElement('span');
    when.textContent = transferTime(message.ts);
    meta.append(who, when);
    body.appendChild(meta);
    if (message.kind === 'text') {
      const bubble = document.createElement('div');
      bubble.className = 'transfer-bubble';
      bubble.textContent = message.text || '';
      body.appendChild(bubble);
    } else {
      const file = message.file || {};
      const url = `${HTTP_BASE}/api/transfer/file/${encodeURIComponent(message.id)}`;
      if (file.mime && file.mime.indexOf('image/') === 0) {
        const image = document.createElement('img');
        image.className = 'transfer-preview';
        image.loading = 'lazy';
        image.alt = file.name || '图片';
        image.src = url;
        image.addEventListener('error', () => image.remove());
        image.addEventListener('load', () => {
          /* images change the row height: keep the chat pinned if it was at the bottom */
          const chat = E.transferChat;
          if (!chat || chat.dataset.pinned !== '1') return;
          chat.scrollTop = chat.scrollHeight;
        });
        body.appendChild(image);
      }
      const card = document.createElement('div');
      card.className = 'transfer-file';
      const ico = document.createElement('span');
      ico.className = 'transfer-file-ico';
      ico.innerHTML = '<svg class="icon"><use href="#i-file"></use></svg>';
      const main = document.createElement('div');
      main.className = 'transfer-file-main';
      const name = document.createElement('span');
      name.className = 'transfer-file-name';
      name.textContent = file.name || '文件';
      name.title = file.name || '文件';
      const size = document.createElement('span');
      size.className = 'transfer-file-size';
      size.textContent = fmtBytes(file.size);
      main.append(name, size);
      const download = document.createElement('button');
      download.type = 'button';
      download.className = 'transfer-dl';
      download.title = '下载到手机';
      download.setAttribute('aria-label', `下载 ${file.name || '文件'}`);
      download.innerHTML = '<svg class="icon"><use href="#i-arrow-down"></use></svg>';
      download.addEventListener('click', () => downloadTransfer(message, download));
      card.append(ico, main, download);
      body.appendChild(card);
    }
    row.append(avatar, body);
    return row;
  }

  function transferSignature(messages) {
    return (messages || []).map((message) => {
      const file = message.file || {};
      return [
        message.id,
        message.ts,
        message.kind,
        message.text ? String(message.text).length : 0,
        file.name || '',
        file.size || ''
      ].join('~');
    }).join('|');
  }

  function renderTransfer(forceScroll = false) {
    const chat = E.transferChat;
    if (!chat) return;
    const previousTop = chat.scrollTop;
    const nearBottom = chat.scrollHeight - chat.scrollTop - chat.clientHeight < 70;
    chat.textContent = '';
    if (!S.transferMessages.length) {
      const empty = document.createElement('div');
      empty.className = 'transfer-empty';
      const title = document.createElement('strong');
      title.textContent = '这里是你和电脑的文件传输助手';
      const hint = document.createElement('p');
      hint.textContent = '发一条消息或文件，电脑端网页会同步收到。';
      empty.append(title, hint);
      chat.appendChild(empty);
      chat.dataset.pinned = '1';
      return;
    }
    let lastDay = '';
    S.transferMessages.forEach((message) => {
      const day = transferDay(message.ts);
      if (day !== lastDay) {
        const divider = document.createElement('div');
        divider.className = 'transfer-day';
        const label = document.createElement('span');
        label.textContent = day;
        divider.appendChild(label);
        chat.appendChild(divider);
        lastDay = day;
      }
      chat.appendChild(transferNode(message));
    });
    if (forceScroll || nearBottom) {
      chat.scrollTop = chat.scrollHeight;
      chat.dataset.pinned = '1';
    } else {
      /* the user is reading older messages: keep their position */
      chat.scrollTop = Math.max(0, Math.min(previousTop, chat.scrollHeight - chat.clientHeight));
      chat.dataset.pinned = '0';
    }
  }

  function upsertTransfer(message, forceScroll = false) {
    if (!message || !message.id) return;
    const index = S.transferMessages.findIndex((m) => m.id === message.id);
    if (index >= 0) S.transferMessages[index] = message;
    else S.transferMessages.push(message);
    S.transferMessages.sort((a, b) => num(a.ts) - num(b.ts));
    S.transferSig = transferSignature(S.transferMessages);
    if (S.activeTab === 'transfer') {
      const chat = E.transferChat;
      const nearBottom = chat
        ? chat.scrollHeight - chat.scrollTop - chat.clientHeight < 80
        : true;
      renderTransfer(forceScroll || nearBottom);
    }
  }

  function loadTransfer() {
    if (S.transferLoading) return;
    S.transferLoading = true;
    fetch(`${HTTP_BASE}/api/transfer`, { cache: 'no-store' })
      .then((res) => res.ok ? res.json() : null)
      .then((data) => {
        if (!data || !data.ok) return;
        const messages = Array.isArray(data.messages) ? data.messages : [];
        const sig = transferSignature(messages);
        if (sig === S.transferSig) return;
        S.transferSig = sig;
        S.transferMessages = messages;
        if (S.activeTab === 'transfer') renderTransfer(false);
      })
      .catch(() => {})
      .finally(() => { S.transferLoading = false; });
  }

  async function sendTransferText() {
    const input = E.transferInput;
    const value = input ? input.value.trim() : '';
    if (!value || S.transferBusy) return;
    if (!S.connected) { toast('电脑还没有连接'); return; }
    S.transferBusy = true;
    E.transferSend.disabled = true;
    try {
      const response = await fetch(`${HTTP_BASE}/api/transfer/text`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text: value,
          sender: 'phone',
          sender_name: S.deviceName,
          sender_id: S.deviceId
        })
      });
      const data = await response.json().catch(() => null);
      if (!response.ok || !data || !data.ok) throw new Error((data && data.error) || '发送失败');
      input.value = '';
      resizeTransferInput();
      upsertTransfer(data.message, true);
    } catch (error) {
      toast(error.message || '发送失败');
    } finally {
      S.transferBusy = false;
      E.transferSend.disabled = false;
    }
  }

  function uploadTransferFile(file) {
    return new Promise((resolve) => {
      const form = new FormData();
      form.append('file', file, file.name);
      form.append('sender', 'phone');
      form.append('sender_name', S.deviceName);
      form.append('sender_id', S.deviceId);
      const xhr = new XMLHttpRequest();
      xhr.open('POST', `${HTTP_BASE}/api/transfer/file`);
      xhr.upload.onprogress = (event) => {
        if (!event.lengthComputable) return;
        const percent = Math.round(event.loaded / event.total * 100);
        toast(`正在发送 ${file.name} · ${percent}%`, 1200);
      };
      xhr.onload = () => {
        let data = null;
        try { data = JSON.parse(xhr.responseText); } catch (_) {}
        if (xhr.status >= 200 && xhr.status < 300 && data && data.ok) {
          upsertTransfer(data.message, true);
          toast(`已发送 ${file.name}`);
        } else {
          toast((data && data.error) || '文件发送失败');
        }
        resolve();
      };
      xhr.onerror = () => { toast('网络中断，文件发送失败'); resolve(); };
      xhr.send(form);
    });
  }

  async function sendTransferFiles(files) {
    const list = Array.from(files || []).filter(Boolean);
    if (!list.length) return;
    if (!S.connected) { toast('电脑还没有连接'); return; }
    if (S.transferBusy) { toast('正在发送，请稍候'); return; }
    S.transferBusy = true;
    E.transferSend.disabled = true;
    try {
      for (const file of list) await uploadTransferFile(file);
    } finally {
      S.transferBusy = false;
      E.transferSend.disabled = false;
      E.transferFileInput.value = '';
    }
  }

  function downloadTransfer(message, button) {
    if (!message || message.kind !== 'file') return;
    const url = `${HTTP_BASE}/api/transfer/file/${encodeURIComponent(message.id)}`;
    const name = (message.file && message.file.name) || 'file';
    if (window.Native && typeof window.Native.downloadFile === 'function') {
      const started = window.Native.downloadFile(url, name, (message.file && message.file.mime) || 'application/octet-stream');
      if (started) {
        if (button) button.disabled = true;
        toast('已开始下载到手机 Download/PulseDeck');
      } else {
        toast('下载启动失败');
      }
      return;
    }
    const link = document.createElement('a');
    link.href = url;
    link.download = name;
    document.body.appendChild(link);
    link.click();
    link.remove();
    toast('已开始下载');
  }

  function resizeTransferInput() {
    if (!E.transferInput) return;
    E.transferInput.style.height = '32px';
    E.transferInput.style.height = `${Math.min(82, E.transferInput.scrollHeight)}px`;
  }

  /* ---------------------------------------------------------- PC -> phone files */
  function formatShareTime(ts) {
    if (!ts) return '';
    const date = new Date(ts);
    const now = new Date();
    const hm = `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
    if (date.toDateString() === now.toDateString()) return `今天 ${hm}`;
    return `${date.getMonth() + 1}/${date.getDate()} ${hm}`;
  }

  function renderShares() {
    const list = E.shareList;
    if (!list) return;
    list.textContent = '';
    setText(E.shareCount, `${S.shares.length} 个文件`);
    if (!S.shares.length) {
      const empty = document.createElement('div');
      empty.className = 'share-empty';
      const title = document.createElement('strong');
      title.textContent = '还没有电脑文件';
      const hint = document.createElement('div');
      hint.textContent = '把文件拖到 send_to_phone.bat，或放进电脑的 data\\share 文件夹。';
      empty.append(title, hint);
      list.appendChild(empty);
      return;
    }
    S.shares.forEach((file) => {
      const row = document.createElement('div');
      row.className = 'share-item';
      const ico = document.createElement('span');
      ico.className = 'share-item-ico';
      ico.innerHTML = '<svg class="icon"><use href="#i-file"></use></svg>';
      const info = document.createElement('div');
      info.className = 'share-item-info';
      const name = document.createElement('span');
      name.className = 'share-item-name';
      name.textContent = file.name;
      name.title = file.name;
      const meta = document.createElement('span');
      meta.className = 'share-item-meta';
      meta.textContent = `${fmtBytes(file.size)} · ${formatShareTime(file.mtime)}`;
      info.append(name, meta);
      const download = document.createElement('button');
      download.type = 'button';
      download.className = 'share-dl';
      download.title = '下载到手机';
      download.setAttribute('aria-label', `下载 ${file.name}`);
      download.innerHTML = '<svg class="icon"><use href="#i-arrow-down"></use></svg>';
      download.addEventListener('click', () => downloadShare(file, download));
      row.append(ico, info, download);
      list.appendChild(row);
    });
  }

  function loadShares() {
    if (S.shareLoading) return;
    S.shareLoading = true;
    E.shareRefresh.classList.add('is-loading');
    fetch(`${HTTP_BASE}/api/share`, { cache: 'no-store' })
      .then((res) => res.ok ? res.json() : null)
      .then((data) => {
        if (!data || !data.ok) throw new Error('bad share list');
        S.shares = Array.isArray(data.files) ? data.files : [];
        renderShares();
      })
      .catch(() => {
        if (!S.shares.length) {
          E.shareList.textContent = '';
          const empty = document.createElement('div');
          empty.className = 'share-empty';
          empty.textContent = '读取失败，点右上角刷新重试';
          E.shareList.appendChild(empty);
        }
      })
      .finally(() => {
        S.shareLoading = false;
        E.shareRefresh.classList.remove('is-loading');
      });
  }

  function downloadShare(file, button) {
    if (!file || !file.name) return;
    const url = `${HTTP_BASE}/api/share/${encodeURIComponent(file.name)}`;
    if (window.Native && typeof window.Native.downloadFile === 'function') {
      const started = window.Native.downloadFile(url, file.name, file.mime || 'application/octet-stream');
      if (started) {
        if (button) button.disabled = true;
        toast(`已开始下载到手机 Download/PulseDeck`);
      } else {
        toast('下载启动失败，请检查 USB 连接');
      }
      return;
    }
    const link = document.createElement('a');
    link.href = url;
    link.download = file.name;
    link.rel = 'noopener';
    document.body.appendChild(link);
    link.click();
    link.remove();
    toast('已开始下载');
  }

  function chooseFiles() {
    haptic(6);
    E.fileInput.value = '';
    E.fileInput.click();
  }
  function handleFiles(files) {
    if (!files || !files.length) return;
    Array.from(files).forEach((file) => addUpload(file));
  }

  /* --------------------------------------------------------------------- tabs */
  function setTab(name) {
    if (!TABS.includes(name)) name = 'home';
    S.activeTab = name;
    E.app.dataset.tab = name;
    try { history.replaceState(null, '', `#${name}`); } catch (_) {}
    const navName = name === 'launcher' ? 'home' : name;
    $$('.page').forEach((page) => page.classList.toggle('is-active', page.id === `page-${name}`));
    E.navItems.forEach((item) => item.classList.toggle('is-active', item.dataset.tab === navName));
    window.scrollTo({ top: 0, behavior: 'auto' });
    updateNavGlow();
    if (name === 'perf') {
      requestAnimationFrame(() => { renderPerf(); });
    }
    if (name === 'lyrics') {
      requestAnimationFrame(() => { renderLyrics(true); renderLyricsActive(true); });
    }
    if (name === 'home') {
      requestAnimationFrame(() => { renderHome(); renderProgress(true); });
    }
    if (name === 'launcher') {
      S.launcherManageMode = false;
      renderLauncher();
      loadLauncher();
    }
    if (name === 'processes') {
      requestAnimationFrame(() => renderProcessPage(true));
    }
    if (name === 'transfer') {
      renderTransfer(true);
      loadTransfer();
    }
    if (name === 'tools') {
      renderTools();
    }
  }

  function updateNavGlow() {
    const item = E.navItems.find((node) => node.dataset.tab === S.activeTab);
    if (!item) return;
    const bar = document.querySelector('.tabbar');
    const barRect = bar.getBoundingClientRect();
    const rect = item.getBoundingClientRect();
    const x = rect.left - barRect.left + rect.width / 2 - 17;
    E.navGlow.style.transform = `translateX(${Math.max(0, x)}px)`;
  }

  /* ------------------------------------------------------------------ rendering loop */
  function tick(now) {
    drawSpectrumFrame(now);
    if (now - S.lastRender > 110) {
      S.lastRender = now;
      renderProgress();
      if (S.activeTab === 'home' || S.activeTab === 'lyrics') {
        renderHomeLyric();
        if (S.media && S.media.lyrics && S.media.lyrics.status === 'ready') ensureLyricsFallback();
      }
      if (S.activeTab === 'lyrics') renderLyricsActive();
    }
    requestAnimationFrame(tick);
  }

  /* ------------------------------------------------------------------- events */
  function bindEvents() {
    E.navItems.forEach((item) => item.addEventListener('click', () => { haptic(5); setTab(item.dataset.tab); }));
    E.lyricLink.addEventListener('click', () => { haptic(6); setTab('lyrics'); });
    E.lyricsHome.addEventListener('click', () => setTab('home'));
    E.connPill.addEventListener('click', () => { haptic(6); setSheet(true); });
    E.openDiag.addEventListener('click', () => setSheet(true));
    $('#connectHelp').addEventListener('click', () => setSheet(true));
    E.connSheet.querySelectorAll('[data-close-sheet]').forEach((node) => node.addEventListener('click', () => setSheet(false)));
    E.settingsSheet.querySelectorAll('[data-close-sheet]').forEach((node) => node.addEventListener('click', () => setSheet(false)));
    E.sheetBackdrop.addEventListener('click', () => setSheet(false));
    E.settingsBtn.addEventListener('click', () => { haptic(6); setSheet(true, 'settingsSheet'); });
    E.themeGrid.addEventListener('click', (event) => {
      const chip = event.target.closest('.theme-chip');
      if (!chip || !THEMES.includes(chip.dataset.theme)) return;
      S.settings.theme = chip.dataset.theme;
      saveSettings();
      applySettings(true);
      haptic(5);
    });
    E.lyricSizeSeg.addEventListener('click', (event) => {
      const button = event.target.closest('button');
      if (!button || !LYRIC_SIZES.includes(button.dataset.size)) return;
      S.settings.lyric = button.dataset.size;
      saveSettings();
      applySettings();
      S.activeLyric = -1;
      if (S.activeTab === 'lyrics') renderLyricsActive(true);
      haptic(5);
    });
    E.setSeconds.addEventListener('click', () => {
      S.settings.seconds = !S.settings.seconds;
      saveSettings();
      applySettings();
      haptic(5);
    });
    E.setMotion.addEventListener('click', () => {
      S.settings.motion = !S.settings.motion;
      saveSettings();
      applySettings();
      haptic(5);
      toast(S.settings.motion ? '界面动效已开启' : '界面动效已关闭');
    });
    E.setAwake.addEventListener('click', () => {
      S.settings.awake = !S.settings.awake;
      saveSettings();
      applySettings();
      haptic(5);
      toast(S.settings.awake ? '会保持屏幕常亮' : '跟随系统熄屏');
    });
    E.edgeClock.addEventListener('click', openAmbient);
    E.edgeClock.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); openAmbient(); }
    });
    E.openAmbient.addEventListener('click', openAmbient);
    E.ambient.addEventListener('click', closeAmbient);
    E.screenShot.addEventListener('click', () => captureScreen(true));
    E.screenThumb.addEventListener('click', openScreenViewer);
    E.screenClose.addEventListener('click', closeScreenViewer);
    E.screenAgain.addEventListener('click', () => captureScreen(true));
    E.screenSave.addEventListener('click', saveScreenToPhone);
    E.screenModal.addEventListener('click', (event) => { if (event.target === E.screenModal) closeScreenViewer(); });
    E.reconnectBtn.addEventListener('click', () => { setSheet(false); S.attempts = 0; toast('正在重新连接…'); connect(); });
    E.retryConnect.addEventListener('click', () => { S.attempts = 0; toast('正在重新连接…'); connect(); });
    E.copyDiag.addEventListener('click', () => {
      const lines = [
        'PulseDeck 连接诊断',
        `WebSocket: ${E.diagWs.textContent}`,
        `USB: ${E.diagUsb.textContent}`,
        `手机: ${E.diagPhone.textContent}`,
        `电脑: ${E.diagHost.textContent}`,
        `版本: ${E.diagVersion.textContent}`,
        `错误: ${E.diagError.textContent}`,
        `地址: ${WS_URL}`
      ].join('\n');
      if (NATIVE && NATIVE.copyText) NATIVE.copyText(lines);
      else if (navigator.clipboard) navigator.clipboard.writeText(lines).catch(() => {});
      toast('诊断信息已复制');
    });

    E.homePrev.addEventListener('click', () => mediaCommand('previous'));
    E.homeNext.addEventListener('click', () => mediaCommand('next'));
    E.homeToggle.addEventListener('click', togglePlayback);
    E.lyricsPrev.addEventListener('click', () => mediaCommand('previous'));
    E.lyricsNext.addEventListener('click', () => mediaCommand('next'));
    E.lyricsToggle.addEventListener('click', togglePlayback);

    bindSeek(E.homeSeek);
    bindSeek(E.lyricsSeek);

    E.lyricsLines.addEventListener('click', (event) => {
      const line = event.target.closest('.lyric-line');
      if (!line) return;
      haptic(6);
      seekTo(num(line.dataset.t));
    });
    [E.lyricsViewport, E.lyricsScroll].forEach((node) => {
      node.addEventListener('touchstart', () => { S.userScrollUntil = Date.now() + 4500; }, { passive: true });
      node.addEventListener('wheel', () => { S.userScrollUntil = Date.now() + 4500; }, { passive: true });
      node.addEventListener('pointerdown', () => { S.userScrollUntil = Date.now() + 4500; });
    });

    E.lyricsRefresh.addEventListener('click', retryLyrics);
    E.lyricsRetry.addEventListener('click', retryLyrics);
    E.lyricsMore.addEventListener('click', () => toast('点歌词可跳转 · 用下方按钮校准延迟'));
    E.offsetPill.addEventListener('click', () => toast('歌词延迟可在播放控制区微调'));

    $$('[data-offset]').forEach((button) => button.addEventListener('click', () => {
      const delta = num(button.dataset.offset) / 1000;
      S.offset = clamp(Number((S.offset + delta).toFixed(1)), -5, 5);
      store.set('pulse.offset', S.offset);
      setText(E.offsetPill, `延迟 ${S.offset >= 0 ? '+' : ''}${S.offset.toFixed(1)}s`);
      S.activeLyric = -1;
      renderLyricsActive(true);
      renderHomeLyric(true);
      haptic(5);
      toast(`歌词延迟 ${S.offset >= 0 ? '+' : ''}${S.offset.toFixed(1)}s`);
    }));

    E.cleanupMemoryBtn.addEventListener('click', cleanupMemory);
    E.procSortButtons.forEach((button) => button.addEventListener('click', () => {
      const sort = button.dataset.sort === 'mem' ? 'mem' : 'cpu';
      if (sort === S.processSort) return;
      S.processSort = sort;
      store.set('pulse.procSort', sort);
      S.procPageSig = '';
      haptic(5);
      renderProcessPage(true);
    }));
    E.quickLock.addEventListener('click', confirmLock);
    E.toolLock.addEventListener('click', confirmLock);
    E.quickMonitor.addEventListener('click', confirmMonitor);
    E.toolMonitor.addEventListener('click', confirmMonitor);
    E.quickClip.addEventListener('click', () => { setTab('tools'); setTimeout(() => E.clipText.focus(), 350); });
    E.quickFiles.addEventListener('click', () => setTab('transfer'));
    E.quickScreen.addEventListener('click', () => { haptic(6); captureScreen(true); });

    E.confirmCancel.addEventListener('click', closeConfirm);
    E.confirmModal.addEventListener('click', (event) => { if (event.target === E.confirmModal) closeConfirm(); });
    E.confirmOk.addEventListener('click', async () => {
      const action = S.confirmAction;
      closeConfirm();
      if (typeof action === 'function') await action();
    });

    E.volumeSlider.addEventListener('pointerdown', () => { S.volumeDragging = true; });
    E.volumeSlider.addEventListener('input', () => {
      S.volumeDragging = true;
      const value = num(E.volumeSlider.value);
      setText(E.volPercent, `${value}%`);
      setRangeFill(E.volumeSlider, value / 100);
      clearTimeout(S.volumeTimer);
      S.volumeTimer = setTimeout(() => {
        sendVolume(value);
        setTimeout(() => { S.volumeDragging = false; }, 650);
      }, 80);
    });
    E.volumeSlider.addEventListener('change', () => {
      const value = num(E.volumeSlider.value);
      sendVolume(value);
      setTimeout(() => { S.volumeDragging = false; }, 700);
    });
    E.volumeMute.addEventListener('click', () => {
      const current = !!(S.lastState && S.lastState.volume && S.lastState.volume.muted) || S.muteLocal;
      sendCommand('mute', { value: !current }).then((res) => {
        if (res.ok) { S.muteLocal = !current; toast(!current ? '已静音' : '已取消静音'); }
        else toast(res.message || '操作失败');
      });
    });

    E.clipPastePhone.addEventListener('click', readPhoneClipboard);
    E.clipSend.addEventListener('click', sendClipboardToPc);
    E.clipReadPc.addEventListener('click', readPcClipboard);
    E.clipCopyPhone.addEventListener('click', copyPcClipboardToPhone);
    E.clipText.addEventListener('input', () => {
      const length = E.clipText.value.length;
      if (length > 450000) toast('文本接近 50 万字符上限');
    });

    E.transferAttach.addEventListener('click', () => { E.transferFileInput.value = ''; E.transferFileInput.click(); });
    E.transferFileInput.addEventListener('change', () => sendTransferFiles(E.transferFileInput.files));
    E.transferChat.addEventListener('scroll', () => {
      const chat = E.transferChat;
      const pinned = chat.scrollHeight - chat.scrollTop - chat.clientHeight < 80;
      chat.dataset.pinned = pinned ? '1' : '0';
    }, { passive: true });
    E.transferSend.addEventListener('click', sendTransferText);
    E.transferInput.addEventListener('input', resizeTransferInput);
    E.transferInput.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
        event.preventDefault();
        sendTransferText();
      }
    });
    E.openTransferFromTools.addEventListener('click', () => setTab('transfer'));
    E.launcherBack.addEventListener('click', () => setTab('home'));
    E.launcherManage.addEventListener('click', () => setLauncherManage(!S.launcherManageMode));
    E.launcherRefresh.addEventListener('click', refreshLauncherApps);
    E.launcherSearch.addEventListener('input', renderLauncherList);
    E.quickUrl.addEventListener('click', openQuickUrl);
    E.quickUrlCancel.addEventListener('click', closeQuickUrl);
    E.quickUrlOpen.addEventListener('click', submitQuickUrl);
    E.quickUrlClipboard.addEventListener('click', pasteQuickUrlClipboard);
    E.quickUrlInput.addEventListener('keydown', (event) => {
      if (event.key === 'Enter') { event.preventDefault(); submitQuickUrl(); }
    });
    E.quickUrlModal.addEventListener('click', (event) => {
      if (event.target === E.quickUrlModal) closeQuickUrl();
    });

    E.urlOpen.addEventListener('click', openUrlOnPc);
    E.urlInput.addEventListener('keydown', (event) => { if (event.key === 'Enter') openUrlOnPc(); });

    let homeSwipe = null;
    document.addEventListener('touchstart', (event) => {
      homeSwipe = null;
      if (['home', 'launcher'].indexOf(S.activeTab) < 0) return;
      if (!event.touches || event.touches.length !== 1) return;
      const target = event.target;
      if (target && target.closest && target.closest('input, textarea, button, a, .seek, .volume-seek, .launcher-manage, .pc-taskbar, .modal, .tabbar')) return;
      homeSwipe = {
        x: event.touches[0].clientX,
        y: event.touches[0].clientY,
        tab: S.activeTab
      };
    }, { passive: true });
    document.addEventListener('touchend', (event) => {
      if (!homeSwipe || !event.changedTouches || !event.changedTouches.length) { homeSwipe = null; return; }
      const touch = event.changedTouches[0];
      const dx = touch.clientX - homeSwipe.x;
      const dy = touch.clientY - homeSwipe.y;
      const from = homeSwipe.tab;
      homeSwipe = null;
      if (Math.abs(dx) < 64 || Math.abs(dx) < Math.abs(dy) * 1.4) return;
      if (from === 'home' && dx > 0) setTab('launcher');
      else if (from === 'launcher' && dx < 0) setTab('home');
    }, { passive: true });

    window.addEventListener('resize', () => {
      updateNavGlow();
      if (S.lastState) { drawPerfCharts(S.lastState); drawHomeSparks(S.lastState); }
    });
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) {
        if (!S.ws || S.ws.readyState !== WebSocket.OPEN) {
          S.attempts = Math.max(0, S.attempts);
          connect();
        } else if (Date.now() - S.lastMessageAt > 7000) {
          forceReconnect('stale');
        }
      }
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') {
        if (S.ambientOpen) { closeAmbient(); return; }
        if (S.screenOpen) { closeScreenViewer(); return; }
        if (E.quickUrlModal.classList.contains('is-open')) { closeQuickUrl(); return; }
        if (E.confirmModal.classList.contains('is-open')) closeConfirm();
        else if (S.sheetOpen) setSheet(false);
        return;
      }
      const tag = (event.target && event.target.tagName ? event.target.tagName : '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select' || (event.target && event.target.isContentEditable)) return;
      if (event.key >= '1' && event.key <= '6') {
        event.preventDefault();
        haptic(4);
        setTab(NAV_TABS[Number(event.key) - 1]);
      } else if (event.key === 'c' || event.key === 'C') {
        toggleAmbient();
      }
    });
    window.addEventListener('hashchange', () => {
      const name = (location.hash || '').replace(/^#/, '');
      if (TABS.includes(name) && name !== S.activeTab) setTab(name);
    });
  }

  function bindSeek(node) {
    node.addEventListener('input', () => {
      S.seeking = true;
      const ratio = num(node.value) / 1000;
      setRangeFill(node, ratio);
      const position = ratio * S.duration;
      const other = node === E.homeSeek ? E.lyricsSeek : E.homeSeek;
      other.value = node.value;
      setRangeFill(other, ratio);
      setText(E.homePosition, fmtDuration(position));
      setText(E.lyricsPosition, fmtDuration(position));
    });
    node.addEventListener('change', () => {
      const ratio = num(node.value) / 1000;
      S.seeking = false;
      if (S.duration) seekTo(ratio * S.duration);
    });
  }

  function sendVolume(value) {
    if (value === undefined) return;
    S.volumeSentAt = Date.now();
    sendCommand('volume', { value: clamp(num(value), 0, 100) }).then((res) => {
      if (!res.ok && res.message) toast(res.message);
    });
  }

  function retryLyrics() {
    if (!S.mediaKey) { toast('电脑现在没有在播放音乐'); return; }
    haptic(6);
    S.lyricsRequested = '';
    sendCommand('lyrics_retry').then((res) => {
      if (res.ok) {
        S.lyrics = null;
        S.lyricsKey = '';
        S.lastLyricsRenderKey = '';
        renderLyrics(true);
        toast('正在重新匹配歌词');
      } else {
        toast(res.message || '无法重新匹配');
      }
    });
  }

  /* ----------------------------------------------------------------- helpers for UI */
  function escapeHTML(value) {
    return String(value === null || value === undefined ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function setNativeInfo() {
    if (!NATIVE || S.nativeTextAttempted) return;
    S.nativeTextAttempted = true;
    try {
      const raw = NATIVE.info ? NATIVE.info() : '';
      S.nativeInfo = raw ? JSON.parse(raw) : null;
    } catch (_) { S.nativeInfo = null; }
    renderTools();
    renderConnectionDetails();
  }

  function watchdog() {
    if (S.connected && Date.now() - S.lastMessageAt > 12000) {
      S.lastError = '数据超时，正在恢复连接';
      forceReconnect('timeout');
    }
  }

  /* ------------------------------------------------------------------- boot */
  function init() {
    bindEvents();
    applySettings();
    updateClock();
    S.clockTimer = setInterval(updateClock, 1000);
    setInterval(() => { if (S.activeTab === 'transfer') loadTransfer(); }, 6000);
    S.watchdog = setInterval(watchdog, 4000);
    setText(E.offsetPill, `延迟 ${S.offset >= 0 ? '+' : ''}${S.offset.toFixed(1)}s`);
    setRangeFill(E.volumeSlider, 0);
    E.homeDuration.textContent = '0:00';
    setNativeInfo();
    const identity = deviceIdentity();
    S.deviceId = identity.id;
    S.deviceName = identity.name;
    const initial = (location.hash || '').replace(/^#/, '');
    setTab(TABS.includes(initial) ? initial : 'home');
    updateConnectionUI();
    if (S.offset) {
      S.offset = clamp(S.offset, -5, 5);
    }
    connect();
    requestAnimationFrame(tick);
    window.__pulseBack = () => {
      if (S.ambientOpen) { closeAmbient(); return true; }
      if (S.screenOpen) { closeScreenViewer(); return true; }
      if (E.quickUrlModal.classList.contains('is-open')) { closeQuickUrl(); return true; }
      if (E.confirmModal.classList.contains('is-open')) { closeConfirm(); return true; }
      if (S.activeTab === 'launcher') { setTab('home'); return true; }
      if (S.sheetOpen) { setSheet(false); return true; }
      if (S.activeTab !== 'home') { setTab('home'); return true; }
      return false;
    };
    window.__pulseResume = () => {
      if (!S.ws || S.ws.readyState !== WebSocket.OPEN) connect();
      else if (Date.now() - S.lastMessageAt > 7000) forceReconnect('resume');
      updateClock();
    };
    window.__pulsePause = () => {};
    window.__pulseShowLauncher = () => setTab('launcher');
    updateNavGlow();
    setTimeout(updateNavGlow, 120);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
