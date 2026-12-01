from pathlib import Path
from math import cos, sin, tau, hypot, sqrt
import json
import subprocess
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
RADIUS, CRANK = 94, 32
BLOCK = tau * RADIUS * 2
FAR = BLOCK / 2

def animation(prop, transform, values, duration=4):
    return f'<animateTransform attributeName="{prop}" type="{transform}" values="{values}" dur="{duration}s" repeatCount="indefinite"/>'

def limb(side):
    hip = (612, 492) if side == 'far' else (594, 483)
    paths, positions = [], []
    for n in range(97):
        angle = n*tau/48 + (tau/2 if side == 'far' else 0)
        foot = (611+CRANK*cos(angle), 619+CRANK*sin(angle))
        ankle = (foot[0]-8, foot[1]-7)
        dx, dy = ankle[0]-hip[0], ankle[1]-hip[1]
        d = hypot(dx, dy)
        a = (85**2 - 87**2 + d*d)/(2*d)
        h = sqrt(85**2-a*a)
        knee = (hip[0]+(a*dx+h*dy)/d, hip[1]+(a*dy-h*dx)/d)
        paths.append(f'M{hip[0]},{hip[1]} L{knee[0]:.4f},{knee[1]:.4f} L{ankle[0]:.4f},{ankle[1]:.4f}')
        positions.append(f'{foot[0]:.4f} {foot[1]:.4f}')
    weight, color = (10, '#ab3a3b') if side == 'far' else (12, '#e95343')
    leg = f'<path d="{paths[0]}" fill="none" stroke="{color}" stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round"><animate attributeName="d" values="{";".join(paths)}" dur="4s" repeatCount="indefinite"/></path>'
    motion = animation('transform', 'translate', ';'.join(positions))
    pedal = f'<g id="pedal-{side}" transform="translate({positions[0]})"><rect x="-14" y="-3" width="28" height="7" rx="3" fill="#192b37"/>{motion}</g>'
    shoe = f'<g id="shoe-{side}" transform="translate({positions[0]})"><path d="M-12 -3 Q-10 -12 -2 -7 L12 -4 Q19 -1 13 2 L-8 2Z" fill="{color}"/>{motion}</g>'
    return leg, pedal, shoe

def shop(x,w,h,name,paint,awning):
    windows = ''.join(f'<rect x="{x+16+i*38}" y="{555-h}" width="24" height="44" rx="2" fill="#385159"/><path d="M{x+28+i*38} {555-h}v44" stroke="#e5c9a8" opacity=".68"/>' for i in range(int((w-27)/38)))
    panels = ''.join(f'<path d="M{x+i*16} 510h16l9 20h-16z" fill="{awning if i%2==0 else "#f7e6c9"}"/>' for i in range(int((w-8)/16)))
    return f'''<g><rect x="{x}" y="{476-h}" width="{w}" height="{h+107}" fill="{paint}"/>
    <path d="M{x-6} {475-h}h{w+12}" stroke="#354953" stroke-width="7"/>{windows}
    <path d="M{x+6} 555H{x+w-5}v28h-{w-11}z" fill="#765d56"/>
    <rect x="{x+12}" y="479" width="{w-24}" height="30" rx="3" fill="#263e48"/>
    <text x="{x+w/2}" y="500" text-anchor="middle" fill="#f9e3af" font-size="17" letter-spacing="3">{name}</text>{panels}
    <rect x="{x+18}" y="531" width="{w-35}" height="48" fill="#4e6669"/><path d="M{x+w/2} 533v46" stroke="#d4b18c" stroke-width="4"/></g>'''

near = ''.join(shop(*a) for a in [(42,142,122,'山腳茶行','#d18d72','#913f41'),(202,171,183,'松風書局','#e5c799','#34706b'),(396,154,105,'溪畔豆花','#ddb28f','#c2664c'),(715,157,146,'南來布行','#c5a58e','#6e6960'),(904,207,177,'港口食堂','#edbc92','#a45043')])
for x in (13, 580, 660, 1125):
    near += f'''<g><path d="M{x} 586V468" stroke="#5d5e50" stroke-width="6"/><path d="M{x-35} 480q-12-24 13-30q-3-33 25-31q26 1 28 24q22 12 14 32q-19 19-80 5z" fill="#667e68"/><path d="M{x-30} 460q33-30 59-11" stroke="#8a9a71" fill="none" stroke-width="5"/></g>'''
for x in range(38, 1170, 103):
    near += f'<path d="M{x} 609h59l-13 5h-58z" fill="#e1ac88"/><path d="M{x} 746h58l-16 5h-58z" fill="#d6b58c"/>'
spokes = ''.join(f'<path d="M0 0L{86*cos(tau*i/18):.3f} {86*sin(tau*i/18):.3f}"/>' for i in range(18))
far_leg, far_pedal, far_shoe = limb('far')
leg, pedal, shoe = limb('near')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" width="1200" height="800" lang="zh-TW" role="img" aria-labelledby="title">
<title id="title">台灣藍鵲的街角單車行</title>
<defs>
 <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#e5b49b"/><stop offset="1" stop-color="#f8deb1"/></linearGradient>
 <linearGradient id="plumage" x2=".8" y2="1"><stop stop-color="#4b98c7"/><stop offset=".62" stop-color="#266fa5"/><stop offset="1" stop-color="#194a78"/></linearGradient>
 <linearGradient id="wing" x2="1" y2=".75"><stop stop-color="#488db9"/><stop offset="1" stop-color="#24496e"/></linearGradient>
 <pattern id="paper" width="8" height="8" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".5" fill="#fff4d8" opacity=".3"/><circle cx="6" cy="5" r=".4" fill="#293e4b" opacity=".15"/></pattern>
 <g id="hills"><path d="M0 456V387Q60 347 108 372T215 352T323 366T420 343T510 370Q544 399 {FAR} 387V456Z" fill="#87978d"/><path d="M0 510V440Q60 463 126 422T244 428T336 418T455 445T{FAR} 440V510Z" fill="#768a7d"/>
 <path d="M47 311q16-7 27 7q8-12 23-11m168 3q10-5 18 5q7-10 18-8" fill="none" stroke="#867f76" stroke-width="2"/></g>
 <g id="street">
 {near}
 <path d="M0 582H{BLOCK}v21H0Z" fill="#b68d78"/><path d="M0 583H{BLOCK}" stroke="#e8bc9d" stroke-width="3"/>
 <path d="M0 630H{BLOCK}" stroke="#a37868" opacity=".55"/>{''.join(f'<path d="M{x} 609h59l-13 5h-58zM{x} 746h58l-16 5h-58z" fill="#ccb091"/>' for x in range(38,1170,103))}
 </g>
 <g id="wheel"><circle r="91.5" fill="#23323b" stroke="#142028" stroke-width="5"/><circle r="86" fill="#dfc495" fill-opacity=".24" stroke="#f0dac0" stroke-width="3"/><g stroke="#f7e2c7" stroke-width="1.6" opacity=".79">{spokes}<path d="M-4 -75v-11h8v11z" fill="#e7ad56" stroke="none"/></g><circle r="10" fill="#dfaf6d" stroke="#232c36" stroke-width="4"/>{animation('transform','rotate','0;720')}</g>
</defs>
<rect width="1200" height="800" fill="url(#sky)"/>
<circle cx="892" cy="247" r="81" fill="#ffe9a7"/><ellipse cx="892" cy="247" rx="98" ry="98" fill="none" stroke="#ffedba" stroke-width="1.5" opacity=".65"/>
<path d="M107 258h153m-97 10h123m623 28h180m-74 12h108" fill="none" stroke="#fff1cc" stroke-width="2.5" opacity=".7"/>
<g><use href="#hills"/><use href="#hills" x="{FAR}"/><use href="#hills" x="{2*FAR}"/>{animation('transform','translate',f'0 0;{-FAR} 0')}</g>
<path d="M0 586h1200v214H0z" fill="#bd9281"/>
<g id="foreground"><use href="#street"/><use href="#street" x="{BLOCK}"/><use href="#street" x="{2*BLOCK}"/>{animation('transform','translate',f'0 0;{-BLOCK} 0')}</g>
<rect width="1200" height="800" fill="url(#paper)" pointer-events="none"/>
<ellipse cx="618" cy="713" rx="259" ry="19" fill="#684c4b" opacity=".34"/>
<use href="#wheel" x="442" y="613"/><use href="#wheel" x="792" y="613"/>
<path d="M442 613L557 513L612 619L442 613M557 513L730 509L612 619M791 613L730 509L717 478L746 457H767" fill="none" stroke="#25363e" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M442 613L557 513L612 619L442 613M557 513L730 509L612 619M791 613L730 509L717 478L746 457H767" fill="none" stroke="#77b4a7" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M553 513l-15-30m-27 1h60m176-27h29" stroke="#27333c" stroke-width="10" stroke-linecap="round"/>
<path d="M442 605l167-9m-167 25l167 11" stroke="#584c4b" stroke-width="3"/>
<circle cx="611" cy="619" r="25" fill="#37575b" stroke="#242d35" stroke-width="4"/><circle cx="611" cy="619" r="17" fill="none" stroke="#e1ba86" stroke-dasharray="3 3" stroke-width="3"/>
<g><path d="M579 619h64" stroke="#25363e" stroke-width="6"/>{animation('transform','rotate','0 611 619;720 611 619')}</g>
{far_leg}{far_pedal}{far_shoe}
<g>
<path d="M558 448Q473 476 269 426Q264 437 272 446Q456 514 568 471Z" fill="#122d49"/>
<path d="M280 429l27 7-6 20-29-10q-8-9-3-20z" fill="#fff1d8"/>
<path d="M552 451Q436 486 242 471Q224 480 244 492Q452 528 577 470Z" fill="#27537e"/>
<path d="M244 471l45 3-1 25-44-7q-20-12-2-21z" fill="#fff2de"/><path d="M289 474l21 1-1 27-21-3z" fill="#152d46"/>
<path d="M548 457Q440 509 292 518Q282 525 290 539Q472 537 579 471Z" fill="#397aa7"/>
<path d="M292 518l34-3 3 22-39 2q-8-14 2-21Z" fill="#fff3df"/><path d="M326 515l21-3 3 23-21 2z" fill="#172d47"/>
{animation('transform','rotate','-3 555 463;4 555 463;-3 555 463',2)}</g>
{leg}{pedal}{shoe}
<path d="M523 447Q550 411 606 398Q632 391 656 371Q693 366 714 393Q715 417 686 449Q651 500 605 503Q546 507 523 471Q517 461 523 447Z" fill="url(#plumage)" stroke="#234766" stroke-width="2"/>
<path d="M642 388Q636 347 653 320Q675 291 710 302Q749 314 751 350Q750 366 733 379Q718 408 686 418Q652 419 642 388Z" fill="#172732"/>
<path d="M733 339q28-10 63 14q-24 6-58 11z" fill="#d25546" stroke="#9e3d3b" stroke-width="2"/><path d="M743 356l43-3" stroke="#8d3937" stroke-width="2"/>
<circle cx="722" cy="334" r="9" fill="#f0bd60"/><circle cx="724" cy="334" r="5" fill="#111d24"/><circle cx="726" cy="332" r="1.6" fill="#fff2dc"/>
<path d="M550 457Q605 406 645 418Q680 430 660 452Q624 486 553 474Z" fill="url(#wing)" stroke="#2d5274" stroke-width="2"/>
<path d="M557 463q45 1 80-24m-62 33q42-3 69-21m-31 23q27-6 43-20" fill="none" stroke="#81b2cb" stroke-opacity=".53" stroke-width="2"/>
<path d="M668 425Q713 426 749 454Q716 450 685 447" fill="#245984"/>
<path d="M907 525q32-13 77-7m-63 16q20-5 36-4m-666-55q-39-5-64-20" stroke="#ffebc7" stroke-width="2.5" fill="none" stroke-linecap="round" opacity=".75"/>
<g fill="#29404a" font-family="Noto Sans TC, Microsoft JhengHei, sans-serif"><text x="61" y="81" font-size="17" font-weight="600" letter-spacing="5">島嶼散策</text><path d="M62 98h175" stroke="#5b6259"/><text x="58" y="155" font-size="47" font-weight="800" letter-spacing="3">街角的藍影</text><text x="63" y="188" font-size="16" letter-spacing="3">台灣藍鵲・單車小旅行</text></g>
<path d="M22 22h1156v756H22Z" fill="none" stroke="#f7e7bd" stroke-width="2" opacity=".84"/>
</svg>'''
(OUT/'magpie_bike.svg').write_text(svg, encoding='utf-8')

with TemporaryDirectory() as temp, sync_playwright() as pw:
    tmp = Path(temp)
    browser = pw.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width':1200,'height':800}, device_scale_factor=1)
    page.goto((OUT/'magpie_bike.svg').as_uri())
    page.evaluate('document.documentElement.pauseAnimations()')
    checks = []
    def seek(t):
        return page.evaluate('''t => {
          const root = document.documentElement; root.setCurrentTime(t); root.getBoundingClientRect();
          return ['near','far'].map(side => {
            const point = p => new DOMPoint(0,0).matrixTransform(document.getElementById(p+'-'+side).getCTM());
            const a=point('shoe'), b=point('pedal');
            return Math.hypot(a.x-b.x,a.y-b.y);
          });
        }''', t)
    for i in range(120):
        distances = seek(i/30)
        assert max(distances) <= 4
        if i%10 == 0:
            checks.append({'time_seconds': round(i/30,6),'near_foot_px':distances[0],'far_foot_px':distances[1]})
        page.screenshot(path=tmp/f'{i:03d}.png', timeout=15000)
    seek(0)
    a = page.screenshot()
    seek(4)
    b = page.screenshot()
    assert a == b
    browser.close()
    out = Image.new('RGB',(1200,680),'#162d39')
    draw = ImageDraw.Draw(out)
    font = ImageFont.truetype('C:/Windows/Fonts/NotoSansTC-VF.ttf',17)
    for j in range(12):
        x,y = 12+(j%4)*294,10+(j//4)*222
        frame = Image.open(tmp/f'{j*10:03d}.png').resize((282,188),Image.Resampling.LANCZOS)
        out.paste(frame,(x,y))
        draw.text((x+2,y+191),f'{j/3:.3f} 秒',font=font,fill='#ffe5b9')
    out.save(OUT/'frames_contact.png')
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-stream_loop','2','-framerate','30','-i',str(tmp/'%03d.png'),'-frames:v','360','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'preview.mp4')],check=True)
    metadata = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(OUT/'preview.mp4')]))['streams'][0]
    assert metadata['nb_frames']=='360' and float(metadata['duration'])==12
(OUT/'check.json').write_text(json.dumps({'method':'Chromium 暫停 SVG SMIL，逐格取腳掌中心與踏板中心的螢幕座標矩陣','samples':checks,'checked_frames':120,'loop_pixel_identical':True,'wheel_radius_px':RADIUS,'wheel_turns':2,'foreground_travel_px':BLOCK,'background_travel_px':FAR,'preview_seconds':12,'preview_fps':30},ensure_ascii=False,indent=2),encoding='utf-8')
