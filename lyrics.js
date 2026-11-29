// Song + typed lyrics, synced to the YouTube player's own clock.
(() => {
  const VIDEO_ID = 'Ddm7VUgw5Vw';
  const SONG_START = 41.0; // song position on tap. Zoom runs tap+7s..tap+10.4s (song 48..51.4)
  // t = song position (seconds) when each line starts typing. Tweak to match the vocals.
  const LYRICS = [
    { t: 51.0, text: 'Dilruba dil-nasheen' },
    { t: 54.5, text: 'ba-khuda tu haseen' },     // guess: confirm timing
    { t: 58.0, text: 'tere jaisi hoor na koi' }, // guess: confirm timing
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
      playerVars: { start: Math.floor(SONG_START), controls: 1, playsinline: 1, rel: 0 },
      events: { onReady: () => { ready = true; gate.classList.add('ready'); } },
    });
  };

  gate.addEventListener('click', () => {
    if (!ready) return;
    gate.remove();
    window.__WALLPAPER__ && window.__WALLPAPER__.clearElapsed(); // restart portrait in sync with song
    player.seekTo(SONG_START, true);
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
