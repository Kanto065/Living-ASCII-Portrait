// Song + typed ASCII-art lyrics, synced to the YouTube player's own clock.
(() => {
  const VIDEO_ID = 'Ddm7VUgw5Vw';
  const SONG_START = 42.0; // song position at start. Zoom runs start+7s..start+10.4s (song 49..52.4)
  // t = song position (seconds) when each line starts typing. From YouTube auto-captions
  // of the lyrics upload (k4lgIXW6NzU), shifted +1.1s so "Dilruba" lands at 51.0 here.
  const LYRICS = [
    { t: 51.0, text: 'Dilruba dil-nasheen' },
    { t: 53.0, text: 'ba-khuda tu haseen' },
    { t: 55.1, text: 'tere jaisi hoor na koi' },
    { t: 59.1, text: 'tum mile, gul khile' },
    { t: 61.0, text: 'jo tum mile' },
    { t: 62.6, text: 'gulzaar zindagi ye ho gayi' },
  ];
  const TYPE_SPEED = 0.06; // seconds per character
  const HOLD_LAST = 4;     // seconds the last line stays after it finishes typing

  // --- text -> ASCII art: draw text big on a hidden canvas, map each cell's coverage to a char
  const RAMP = window.PORTRAIT_DATA.ramp; // same ramp as the portrait
  const CW = 5, CH = 9, FONT = 80;     // sample cell (px) ~ monospace aspect, source font size
  const FONT_CSS = `700 ${FONT}px "SF Mono", Menlo, Consolas, monospace`;
  const cvs = document.createElement('canvas');
  const c = cvs.getContext('2d', { willReadFrequently: true });

  function toAscii(text, maxCols) {
    c.font = FONT_CSS;
    const rows = [];
    let cur = '';
    for (const w of text.split(' ')) { // word-wrap to fit maxCols
      const t = cur ? cur + ' ' + w : w;
      if (cur && c.measureText(t).width / CW > maxCols) { rows.push(cur); cur = w; } else cur = t;
    }
    rows.push(cur);
    const lineH = FONT * 1.05;
    const W = Math.ceil(Math.max(...rows.map((r) => c.measureText(r).width)) / CW + 1) * CW;
    const H = Math.ceil((rows.length * lineH) / CH) * CH;
    cvs.width = W; cvs.height = H; // resets ctx state
    c.font = FONT_CSS; c.fillStyle = '#fff'; c.textBaseline = 'top';
    rows.forEach((r, i) => c.fillText(r, 0, i * lineH));
    const d = c.getImageData(0, 0, W, H).data;
    let out = '';
    for (let y = 0; y < H; y += CH) {
      let row = '';
      for (let x = 0; x < W; x += CW) {
        let a = 0;
        for (let yy = y; yy < y + CH; yy++) for (let xx = x; xx < x + CW; xx++) a += d[(yy * W + xx) * 4 + 3];
        row += RAMP[Math.round((a / (CW * CH * 255)) * (RAMP.length - 1))];
      }
      out += row.trimEnd() + '\n';
    }
    return out;
  }

  const box = document.getElementById('lyrics');
  const pp = document.getElementById('pp');
  // Columns that fit the box at its current char width (measured once per resize).
  let maxCols = 80;
  const probe = document.createElement('span');
  probe.textContent = '0'.repeat(100);
  probe.style.cssText = 'position:absolute;visibility:hidden';
  function measure() {
    box.appendChild(probe);
    maxCols = Math.max(20, Math.floor(box.clientWidth / (probe.getBoundingClientRect().width / 100)));
    probe.remove();
    shown = null; // force re-render
  }
  window.addEventListener('resize', measure);

  // --- player (hidden), auto-start, play/pause button
  // Hold the portrait at frame 0 until the song actually plays, so it assembles only once.
  window.__WALLPAPER__ && window.__WALLPAPER__.setElapsed(0);
  let player = null;
  let started = false;
  const tag = document.createElement('script');
  tag.src = 'https://www.youtube.com/iframe_api';
  document.head.appendChild(tag);
  window.onYouTubeIframeAPIReady = () => {
    player = new YT.Player('yt', {
      videoId: VIDEO_ID,
      width: 200,
      height: 113,
      playerVars: { start: Math.floor(SONG_START), autoplay: 1, controls: 0, playsinline: 1, rel: 0 },
      events: {
        onReady: () => { player.seekTo(SONG_START, true); player.playVideo(); pp.hidden = false; },
        onStateChange: (e) => {
          const playing = e.data === YT.PlayerState.PLAYING;
          pp.textContent = playing ? '❚❚' : '▶';
          pp.setAttribute('aria-label', playing ? 'Pause' : 'Play');
          if (playing && !started) {
            started = true;
            window.__WALLPAPER__ && window.__WALLPAPER__.clearElapsed(); // portrait in sync with song
          }
        },
      },
    });
  };
  // Browsers block sound autoplay until the first user gesture: any tap/key then starts it.
  const kick = () => { if (player && !started && player.playVideo) player.playVideo(); };
  window.addEventListener('pointerdown', kick);
  window.addEventListener('keydown', kick);
  pp.addEventListener('click', (e) => {
    e.stopPropagation();
    if (!player || !started) return kick();
    player.getPlayerState() === YT.PlayerState.PLAYING ? player.pauseVideo() : player.playVideo();
  });

  // --- one line at a time, replaced in place
  let shown = null;
  function tick() {
    const now = player && player.getCurrentTime ? player.getCurrentTime() : 0;
    let text = '';
    for (let i = LYRICS.length - 1; i >= 0; i--) {
      const l = LYRICS[i];
      if (now < l.t) continue;
      const n = Math.floor((now - l.t) / TYPE_SPEED);
      const last = i === LYRICS.length - 1;
      if (last && now > l.t + l.text.length * TYPE_SPEED + HOLD_LAST) break;
      text = n < l.text.length ? l.text.slice(0, n) + '_' : l.text;
      break;
    }
    if (text !== shown) {
      shown = text;
      box.textContent = text ? toAscii(text, maxCols) : '';
    }
    requestAnimationFrame(tick);
  }
  measure();
  requestAnimationFrame(tick);
})();
