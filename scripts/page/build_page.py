"""build_page.py - writes github_page/index.html from the texts below.   python3 scripts/page/build_page.py
The pictures and films in github_page/media come from loops.py, pairs.py, film_web.sh and making_of/headset.py. Design: github_page/style.css, behavior: github_page/page.js"""
import os,sys,html,json
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P=R+'/github_page/'; M=P+'media/'
REPO='malachite-lighter'; USER='stevetalkowski'; BASE=f'https://{USER}.github.io/{REPO}/'; GIT=f'https://github.com/{USER}/{REPO}'
esc=lambda s: html.escape(s,quote=True)
def size(f): return Image.open(M+f).size
def img(n,alt,cls='',lazy=True): w,h=size(n+'.jpg'); return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="media/{n}.jpg" width="{w}" height="{h}" alt="{esc(alt)}"{" loading=lazy decoding=async".replace("=lazy","=\"lazy\"").replace("=async","=\"async\"") if lazy else ""}>'
SRC=lambda n,l='93': f'<source src="media/{n}_hevc.mp4" type=\'video/mp4; codecs="hvc1.2.4.L{l}.90"\'><source src="media/{n}_av1.mp4" type=\'video/mp4; codecs="av01.0.08M.10"\'><source src="media/{n}_h264.mp4" type="video/mp4">'
def loop(n,alt): w,h=size(n+'.jpg'); many=os.path.exists(M+n+'_hevc.mp4'); return f'<video class="loop"{"" if many else f" src={chr(34)}media/{n}.mp4{chr(34)}"} poster="media/{n}.jpg" width="{w}" height="{h}" aria-label="{esc(alt)}" muted loop playsinline preload="none" controls>{SRC(n) if many else ""}</video>'
def fig(m,cap='',cls=''): return f'<figure{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{m}'+(f'<figcaption>{cap}</figcaption>' if cap else '')+'</figure>'
def slide(a,b,la,lb,alt,cap='',start=50):                                # two pictures on top of each other, with a line to drag
    return fig(f'<div class="slide" style="--x:{start}%">{img(b,alt+": "+lb)}{img(a,alt+": "+la,"top")}<span class="l">{la}</span><span class="r">{lb}</span><input type="range" min="0" max="100" value="{start}" aria-label="{esc(alt)}: {la} on the left, {lb} on the right"></div>',cap)
def film(n,alt,cls=''): w,h=size(n+'_poster.jpg'); return f'<video{f" id={chr(34)}{cls}{chr(34)}" if cls else ""} controls playsinline preload="none" poster="media/{n}_poster.jpg" width="{w}" height="{h}" aria-label="{esc(alt)}">{SRC(n,"120")}</video>'
NO=[0]
def step(title,text,media,cls='',more='',below=''): NO[0]+=1; return f'<article class="step {cls}" id="step-{NO[0]}"><div class="words"><h3><span class="no">{NO[0]}</span>{title}</h3>{text}'+(f'<p class="more"><a href="guide/index.html#{more}">Do it yourself: part {more[1:]} of the guide</a></p>' if more else '')+f'</div><div class="media">{media}</div>'+(f'<div class="below">{below}</div>' if below else '')+'</article>'
def mb(f): b=os.path.getsize(P+f); return f'{b/1e6:.0f}&nbsp;MB' if b>=1e6 else f'{b/1e3:.0f}&nbsp;KB'
T=json.load(open(R+'/scripts/page/times.json'))
sys.path.insert(0,R+'/making_of'); from cut5 import CUT
CH=[]; t=0.
for c in CUT:
    if c.title and c.no!=18: CH.append((t,c.title))
    t+=c.dur
STEPS=[
 step('My photos','<p>It started with 47 iPhone photos, from every side, with the lever up and with the lever pressed. Eight of them became measuring photos. The others show details, and how the parts move.</p>',loop('photos','The 47 photos, then the eight that were used for measuring')),
 step('Real size from a photo','<p>Auction listings give the width: 1⅞ inches, or 47.6 mm. And every iPhone photo stores its focal length, here about 6,100 pixels. So when the lighter is 1,072 pixels wide, the camera was 271 mm away.</p><p>The gold bands are circles, but in a photo they look like ellipses. Their shape tells how high the camera was, and how it was tilted.</p><dl class="sizes"><div><dt>Lighter</dt><dd>47.6 mm wide, 79.3 mm high</dd></div><div><dt>Ashtray</dt><dd>101.6 mm wide</dd></div></dl>',loop('camera','The gold bands fitted as ellipses, and the cameras of five photos around the lighter')),
 step('Straight views','<p>Once the camera is known, every pixel can go back onto the surface and be seen from straight ahead. With a millimeter grid it reads like a technical drawing. The white outline is the finished model.</p>',loop('straight','A photo turns into a straight front view with a millimeter grid')),
 step('Taking the malachite off the lighter','<p>The body is a cylinder, so a photo of it unrolls like a paper label. Five photos gave five strips, and they had to agree.</p><p>Light changes slowly across the china. The pattern changes quickly. Take out the slow part, and only the paint is left: pure color, without light or shadow.</p>',loop('texture','Five photo strips become one even malachite texture'),more='p1'),
 step('The relief','<p>The monogram and the raised lines were traced as curves, each with its own width in millimeters. That gives a height map, where brightness is height, and from it a normal map. Monogram and gold band even became real geometry.</p>',loop('relief','The monogram as a height map, a normal map and as geometry'),more='p2'),
 step('The mechanism','<p>29 parts sit on top of the lighter. My photos of the pressed lever show how they work together: a rack turns a pinion, the arm swings open by 92 degrees, and the wheel scrapes the flint. The lever itself moves only 5.3 mm.</p><p class="more"><a href="models/Dior_Lighter_and_Ashtray.blend">Take it apart yourself: the complete Blender scene, '+mb('models/Dior_Lighter_and_Ashtray.blend')+'</a></p>',loop('mechanism','The mechanism comes apart, goes together again and strikes')),
 step('Photo against model','<p>The model was rendered through the same cameras as my photos, so both lie exactly on top of each other. Drag the line.</p>','<div class="four">'+slide('match_front_photo','match_front_render','Photo','Model','Front view')+slide('match_side_photo','match_side_render','Photo','Model','Side view')+slide('match_close_photo','match_close_render','Photo','Model','Close view')+slide('match_ashtray_photo','match_ashtray_render','Photo','Model','Ashtray')+'</div><p class="say">This is how mistakes were found, and fixed:</p><div class="three">'+''.join(f'<div class="found"><div class="two">{img(f"found_{n}_photo",f"Photo: {a}")}{slide(f"found_{n}_before",f"found_{n}_after","Before","After",a)}</div><p>{c}</p></div>' for n,a,c in (('japan','the word Japan on the mechanism','The J of JAPAN was mirrored.'),('post','the post under the lever','The post under the lever was smooth instead of ribbed.'),('pale','the ashtray','The ashtray was too pale.')))+'</div>','wide',more='p3'),
 step('Sparks and flame','<p>The flame is an outline, bent by a noise pattern that rises through it, with gold inside and a thin blue shell at the base. There is no simulation in it.</p><p>The first sparks flew up to 130 mm away. So I sent a movie of the real ones, and Claude built them again: a white ball with short spikes, some with small spikes at their tips, and none longer than 23 mm.</p>',loop('flame','The flame in five layers: outline, turbulence, gold body, blue base, added together')+fig(img('spark_compare','Left the real sparks, right the sparks in Blender'),'Left: my own lighter, from the movie. Right: Blender.'),more='p4',
  below=fig(loop('slow_motion','Both strikes of the film in slow motion: sparks burst from the wheel, and the flame stands behind them'),'Both strikes of the film, first at normal speed, then picture by picture. The first sparks and the flame start in the same picture. A fifth of a second later the sparks are gone, and the flame burns on.','full')),
 step('One light for everything','<p>All light comes from a single panorama, my favorite: the small hangar. Turn it, and the bright hangar door moves, and with it every reflection in the metal.</p>',fig(img('lights','The lighter under six positions of the same panorama'),'The same model, the same light, turned six ways.'),more='p6'),
 step('Into the headset','<p>A headset draws about 90 pictures every second. So the model went from 824,000 to 185,000 triangles, and its materials were baked into plain pictures.</p><p>Glowing volumes do not play there at all. The flame became 20 nested glowing shells, and the sparks are seven small meshes, each shown for 1/24 of a second.</p>',loop('headset_model','The lighter model for Vision Pro and its baked pictures')+loop('headset_fire','The seven bursts of sparks, ten times slower'),more='p7'),
 step('The music','<p>I asked for an elegant, quiet soundtrack, and for a few options to listen to. Claude wrote four pieces in Python and played them with the instrument recordings that come with GarageBand and Logic Pro, both already on my laptop.</p><p>I picked number three, a jazz trio called “Avenue Montaigne”. When I asked for a shorter video, it was arranged again to fit. In the last shot, the final chord falls exactly on the spark.</p>',fig('<div class="scroll">'+open(R+'/guide/build/media/roll.svg').read()+'</div>','The first eight bars of the melody. Every block is one note.'),more='p9')]
FAULTS=[
 ('Two gold rings were missing','Every face of a 3D model has a front and a back. Blender draws both, so nobody noticed. A headset draws only the front, and these two parts were inside out.','Turned around. A script now checks every part.',slide('fx_front_a','fx_front_b','First','Final','The first and the final file')),
 ('The flame was gray','The flame used a shader of its own. It passed the check and played on the Mac, but the Vision Pro viewer refused it, without a word.','20 thin shells with a standard material.',fig(img('fx_gray','Two gray flames and one that glows, in the Vision Pro simulator'),'Three test flames. Only the right one, made of shells, glows.')),
 ('Dark specks on the bronze','When the metal was laid flat for its picture, 112 single triangles were left over and picked up the color of their neighbors.','They stay with the piece they belong to.',slide('fx_specks_a','fx_specks_b','First','Final','The bronze dome')),
 ('Rough reflections','The waves in the glaze were finer than one step of the picture that stored them. Only rounding errors were left.','No relief picture for the glaze.',slide('fx_grain_a','fx_grain_b','First','Final','A reflection in the china')),
 ('Streaks in the metal','The picture of the dome was squeezed up to twelve times in one direction.','Unfolded again with the least stretch.',slide('fx_streak_a','fx_streak_b','First','Final','The side of the dome')),
 ('The china was black','Three values were packed into one picture, a normal thing in 3D. On the Mac all was right. In the Vision Pro simulator, all the china was black. Three tests with eight copies each, one change per copy, found the reason.','One gray picture for each value.',slide('vp_black','vp_right','First','Final','The set in the Vision Pro simulator'))]
QUOTES=[('make the button press on the mechanism much quicker','2.17 seconds','0.125 seconds'),('the spark needs to be instantaneous with the flame starting simultaneously','1.5 seconds apart','in the same frame'),('they are much more contained','sparks up to 130 mm','23 mm at most'),('a finger pinch will activate the animation','a film','a lighter you can light'),('if we can get it to 5 minutes, that would be great','8:14','5:00')]
TIPS=['Bring references: photos, movies, real sizes.','Direct: say what is wrong, and how it should feel.','Ask for proof: measure, compare, test.','Go around again, one change at a time.','Make the final decision yourself.']
FILES=[('The guide','guide/index.html','Nine parts, from the first photo to the music. Every step with its real values, and most with a way to do it by hand.','web page'),
 ('Lighter and ashtray for Blender','models/Dior_Lighter_and_Ashtray.blend','The complete scene of the film: model, materials, mechanism, sparks, flame, light and all nine cameras. Press the space bar to light it.','.blend, '+mb('models/Dior_Lighter_and_Ashtray.blend')),
 ('Lighter and ashtray for Vision Pro and iPhone','models/Dior_Lighter_and_Ashtray.usdz','The animated set at real size.','.usdz, '+mb('models/Dior_Lighter_and_Ashtray.usdz')),
 ('Lighter for Vision Pro and iPhone','models/Dior_Lighter.usdz','The same lighter by itself.','.usdz, '+mb('models/Dior_Lighter.usdz')),
 ('Photo to texture, for Blender','guide/photo_to_texture_demo.blend','Five small scenes: from a photo to color, height and relief.','.blend, '+mb('guide/photo_to_texture_demo.blend')),
 ('Spark and flame, for Blender','guide/spark_and_flame_demo.blend','The strike on a simple burner, ready to play.','.blend, '+mb('guide/spark_and_flame_demo.blend')),
 ('Spark and flame, as a script','guide/spark_and_flame.py','Adds both effects to your own scene.','.py'),
 ('Avenue Montaigne, as notes','music/Avenue_Montaigne.mid','Opens in GarageBand, Logic Pro and other music programs.','.mid'),
 ('All scripts',GIT+'/tree/main/scripts','How the model, the film, the Vision Pro files and this page were made.','on GitHub')]
mx=max(v for _,v,*_ in T['bars']); hm=lambda m: (f'{m//60} h {m%60:02d} min' if m>=60 else f'{m} min')
BARS=''.join(f'<div class="bar {c}"><dt>{l}</dt><dd><i style="width:{100*v/mx:.1f}%"></i><b>{hm(v)}</b></dd></div>' for l,v,c in T['bars'])
TITLE='From 47 photos to fire'; DESC='A learning experiment: a vintage Christian Dior table lighter, rebuilt in Blender from 47 phone photos. Directed by Steve Talkowski, built with Claude 5.6. With film, Vision Pro models, guide and all files.'
PAGE=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}: a learning experiment with Blender and Claude 5.6</title>
<meta name="description" content="{DESC}">
<meta name="author" content="Steve Talkowski">
<meta name="theme-color" content="#151311">
<link rel="canonical" href="{BASE}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESC}">
<meta property="og:image" content="{BASE}media/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A malachite and bronze table lighter with a burning flame">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="media/icon.png">
<link rel="stylesheet" href="style.css">
<script src="page.js" defer></script>
</head>
<body>
<header class="hero">
<picture><source media="(max-width: 760px)" srcset="media/hero_phone.jpg" width="1080" height="1021"><img src="media/hero_2880.jpg" srcset="media/hero_1680.jpg 1680w, media/hero_2880.jpg 2880w" sizes="(min-aspect-ratio: 2/1) 100vw, 200vh" width="2880" height="1440" alt="The lighter in Blender: bronze mechanism, a burning flame, green malachite and gold bands" fetchpriority="high"></picture>
<div class="wrap"><div class="title">
<h1><span>From 47 photos</span> <span>to fire</span></h1>
<p class="lead">This is a learning experiment. I wanted to find out what the newest AI tools can really do, so I gave Claude 5.6 the 47 phone photos I took of a vintage Christian Dior table lighter and asked for all of it: model, textures, animation, sparks and flame.</p>
<p>Claude built, I directed. Now I’m sharing everything with the community, open source, so that you can learn from it, take it apart, or try it yourself.</p>
<p class="by">Steve Talkowski</p>
</div></div>
</header>
<nav aria-label="On this page"><div class="wrap"><a href="#film">Film</a><a href="#headset">Vision Pro</a><a href="#why">Why</a><a href="#steps">Steps</a><a href="#failed">What went wrong</a><a href="#directed">Directing</a><a href="#story">Full video</a><a href="#files">Files</a></div></nav>
<main>
<section id="film"><div class="wrap">
<h2>The result</h2>
{fig(film('film','The finished film: 42 seconds, without sound'),'42 seconds, rendered in Blender on a MacBook Pro. No sound.','full')}
</div></section>
<section id="headset"><div class="wrap">
<h2>One of these three is real</h2>
{fig(loop('same','A dark table with three lighters in a row. A hand pinches, and the right one lights up.'),'Recorded in my Apple Vision Pro, on a dim evening.','full')}
<div class="cols"><div><p>It is the one in the middle, my own lighter on its ashtray. The other two are the models, at the same size. I look at one and pinch two fingers. The lever snaps down, the sparks fly, and the flame burns for two seconds.</p></div>
<div class="two">{fig(loop('close','Close-up in the headset: a burst of sparks, then the flame'),'The strike from close up.')}{fig(loop('three','The real lighter goes back on its ashtray, then each model is lit with a pinch'),'One pinch for each. I made the left one bigger here.')}</div></div>
<div class="ar"><div><h3>Put it on your own table</h3>
<p class="can">Tap a picture to open the model on your iPhone, iPad or Vision Pro. Then tap the lighter to light it. On Vision Pro, look at it and pinch.</p>
<p class="cannot">Open this page on an iPhone, iPad or Vision Pro and tap a picture. The model appears in your room at real size, and lights with a tap or a pinch. On this device, the pictures save the files.</p></div>
<div class="two"><figure><a rel="ar" href="models/Dior_Lighter_and_Ashtray.usdz">{img('ar_set','Open the lighter with its ashtray in your room')}</a><figcaption>Lighter and ashtray, {mb('models/Dior_Lighter_and_Ashtray.usdz')}</figcaption></figure><figure><a rel="ar" href="models/Dior_Lighter.usdz">{img('ar_lighter','Open the lighter by itself in your room')}</a><figcaption>Lighter by itself, {mb('models/Dior_Lighter.usdz')}</figcaption></figure></div></div>
</div></section>
<section id="why" class="why"><div class="wrap">
<h2>Why I did this</h2>
<div class="big"><p>I decided to do this as a learning experiment, to test what these new tools are able to do.</p><p>The lighter is a good test. It is small and shiny, it is full of moving parts, and I can hold the real one next to the result.</p><p>I’m offering all of it to the community as a chance to learn: what worked, what failed, and how it was fixed. AI is an assist here, for modeling, textures, animation and rendering. The eye and the decisions are still yours.</p></div>
</div></section>
<section id="steps"><div class="wrap">
<h2>How it was made</h2>
{chr(10).join(STEPS)}
</div></section>
<section id="failed" class="sheet"><div class="wrap">
<h2>The first Vision Pro file failed</h2>
<div class="cols"><p class="lead">At 5:12 PM the first complete file was ready, and Apple’s own checker said “Success!”. Then we looked at it.</p><p>A green check means that a file is valid. It does not mean that it looks right. Here is what was wrong, why, and what fixed it. It took 27 minutes from that file to one that was right in the simulator. The streaks took one more round.</p></div>
{chr(10).join(f'<article class="fault"><div class="words"><h3>{a}</h3><p>{b}</p><p class="fix"><b>Fix:</b> {c}</p></div><div class="media">{d}</div></article>' for a,b,c,d in FAULTS)}
<div class="cols tests"><div><h3>How the black china was solved</h3><p>Instead of guessing, Claude put eight copies next to each other and changed one thing in each. It still took a wrong turn: after the second test the picture sizes looked guilty, because the good copies had two changes at once. The third test separated them.</p><p class="more"><a href="guide/index.html#p8">All faults, tests and checks: part 8 of the guide</a></p></div>
<div class="three">{fig(img('fx_test1','First test: seven bodies stay black, one is plain green'),'Test 1: one value replaced in each copy. Only the last one, without any pictures, is green. So the pictures were to blame.')}{fig(img('fx_test2','Second test: upper row black, lower row green'),'Test 2: new picture sizes above, still black. Below, new sizes and separate pictures: right.')}{fig(img('fx_test3','Third test: only the first body is black'),'Test 3: one single change in each copy. Separate pictures are enough.')}</div></div>
</div></section>
<section id="directed"><div class="wrap">
<h2>Directed, not prompted once</h2>
<p class="lead">One prompt gave a good start. Everything after that came from looking, saying what was wrong, and going around again.</p>
<div class="scroll"><table><thead><tr><th>What I said</th><th>Before</th><th>After</th></tr></thead><tbody>{''.join(f'<tr><td>“{q}”</td><td>{b}</td><td>{a}</td></tr>' for q,b,a in QUOTES)}</tbody></table></div>
<h3 class="tipshead">What helped the most</h3>
<ol class="tips">{''.join(f'<li>{x}</li>' for x in TIPS)}</ol>
<h3 class="tipshead">What it took</h3>
<dl class="bars">{BARS}</dl>
<p class="note">{T['note']}</p>
</div></section>
<section id="story"><div class="wrap">
<h2>The whole story in five minutes</h2>
{fig(film('making_of','The making-of: five minutes, with music and captions','story-video'),'All steps, with captions. Music: “Avenue Montaigne”.','full')}
<ol class="chapters" aria-label="Chapters of the video">{''.join(f'<li><button type="button" data-t="{a:.1f}"><span>{int(a//60)}:{int(a%60):02d}</span>{html.escape(n)}</button></li>' for a,n in CH)}</ol>
</div></section>
<section id="files"><div class="wrap">
<h2>Take it apart</h2>
<p class="lead">Learn from it, teach with it, or start an experiment of your own.</p>
<ul class="files">{''.join(f'<li><a href="{u}"{" download" if u.endswith((".blend",".py",".mid")) else ""}><b>{n}</b><span>{d}</span><i>{k}</i></a></li>' for n,u,d,k in FILES)}</ul>
<p>The scripts are free to use under the MIT license. Guide, models, pictures and videos are under CC BY 4.0: use them, change them, and name the source. Questions and results are welcome <a href="{GIT}/issues">on GitHub</a>.</p>
</div></section>
</main>
<footer><div class="wrap">
<p>Directed by <a href="https://sketchbot.tv">Steve Talkowski</a>. Built with Claude 5.6 in Blender 5.3.</p>
<p>Light: <a href="https://polyhaven.com/a/small_hangar_01">Small Hangar 01</a> by Sergej Majboroda, Poly Haven, CC0.</p>
<p>An independent project for learning, not affiliated with or endorsed by Christian Dior. The name, the monogram and the design of the original belong to their owners.</p>
</div></footer>
</body>
</html>
'''
open(P+'index.html','w').write(PAGE); print('index.html',len(PAGE)//1024,'KB'); import re
miss=[u for u in set(re.findall(r'(?:src|href|poster)="((?:media|models|guide|music)/[^"#]+)',PAGE)+re.findall(r'(media/[\w.]+) \d+w',PAGE)) if not os.path.exists(P+u)]; print('missing:',sorted(miss) or 'nothing')
