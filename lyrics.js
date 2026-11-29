// Song + typed lyrics, synced to the YouTube player's own clock.
(() => {
  const VIDEO_ID = 'Ddm7VUgw5Vw';
  const ZOOM_AT = 7.0;     // wallpaper.js REVEAL_END: zoom starts this many seconds after start
  const SONG_CUE = 19.0;   // song position that should land exactly when the zoom starts
  // t = song position (seconds) when each line starts typing. Tweak to match the vocals.
  const LYRICS = [
    { t: 19.0, text: 'Dilruba dil-nasheen' },
    { t: 22.5, text: 'ba-khuda tu haseen' },
    { t: 26.0, text: 'tere jaisi hoor na koi' },
  ];
  const TYPE_SPEED = 0.06; // seconds per character

  const box = document.getElementById('lyrics');
  const gate = document.getElementById('start');
  const lines = LYRICS.map((l) => {
    const el = document.createElement('div');
    el.className = 'line';
    box.appendChild(el);
    return el;
  });

  let player = null;
  let ready = false;
  const tag = document.createElement('script');
  tag.src = 'https://www.youtube.com/iframe_api';
  document.head.appendChild(tag);
  window.onYouTubeIframeAPIReady = () => {
    player = new YT.Player('yt', {
      videoId: VIDEO_ID,
      width: 200,
      height: 113,
      playerVars: { start: Math.floor(SONG_CUE - ZOOM_AT), controls: 1, playsinline: 1, rel: 0 },
      events: { onReady: () => { ready = true; gate.classList.add('ready'); } },
    });
  };

  gate.addEventListener('click', () => {
    if (!ready) return;
    gate.remove();
    window.__WALLPAPER__ && window.__WALLPAPER__.clearElapsed(); // restart portrait in sync with song
    player.seekTo(SONG_CUE - ZOOM_AT, true);
    player.playVideo();
    requestAnimationFrame(tick);
  });

  function tick() {
    const now = player.getCurrentTime ? player.getCurrentTime() : 0;
    LYRICS.forEach((l, i) => {
      const n = Math.max(0, Math.floor((now - l.t) / TYPE_SPEED));
      const shown = l.text.slice(0, n);
      if (lines[i].textContent !== shown) lines[i].textContent = shown;
      const next = LYRICS[i + 1];
      lines[i].classList.toggle('past', !!next && now >= next.t);
      lines[i].classList.toggle('typing', n > 0 && n < l.text.length);
    });
    requestAnimationFrame(tick);
  }
})();
