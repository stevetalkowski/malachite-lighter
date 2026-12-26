// Short loops play only while they are on screen. Whoever prefers less motion gets a play button instead.
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const loops = [...document.querySelectorAll('video.loop')];
if (!calm && 'IntersectionObserver' in window) {
  const seen = new IntersectionObserver(list => {
    for (const { target, isIntersecting } of list) {
      if (isIntersecting) target.play().catch(() => { target.controls = true; });
      else target.pause();
    }
  }, { threshold: 0.3 });
  for (const v of loops) { v.controls = false; seen.observe(v); }
}

// Two pictures and a line to drag
for (const box of document.querySelectorAll('.slide')) {
  const range = box.querySelector('input');
  range.addEventListener('input', () => box.style.setProperty('--x', range.value + '%'));
}

// Can this device put a model into the room?
if (document.createElement('a').relList?.supports?.('ar')) document.documentElement.classList.add('has-ar');

// Chapters of the long video
const story = document.getElementById('story-video');
for (const b of document.querySelectorAll('.chapters button')) {
  b.addEventListener('click', () => {
    const go = () => { story.currentTime = Number(b.dataset.t) + 0.05; story.play(); };
    if (story.readyState > 0) go();
    else { story.addEventListener('loadedmetadata', go, { once: true }); story.preload = 'auto'; story.load(); }
    story.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' });
  });
}

// Sound from one video at a time
const films = [...document.querySelectorAll('video:not(.loop)')];
for (const f of films) f.addEventListener('play', () => { for (const g of films) if (g !== f) g.pause(); });

// Mark the part you are reading
const links = new Map([...document.querySelectorAll('nav a')].map(a => [a.hash.slice(1), a]));
if ('IntersectionObserver' in window) {
  const now = new Set();
  const where = new IntersectionObserver(list => {
    for (const e of list) now[e.isIntersecting ? 'add' : 'delete'](e.target.id);
    const here = [...links.keys()].find(id => now.has(id));
    for (const [id, a] of links) a.classList.toggle('on', id === here);
  }, { rootMargin: '-45% 0px -50% 0px' });
  for (const id of links.keys()) where.observe(document.getElementById(id));
}
