import math
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
SVG_PATH = os.path.join(OUT_DIR, "magpie_bike.svg")

# Geometry & physics constants
W, H = 1200, 800
GROUND_Y = 660.0
R_WHEEL = 1200.0 / (4.0 * math.pi)  # 95.4929658551372 -> C = 600.0 px
WHEEL_CY = GROUND_Y - R_WHEEL       # 564.5070341448628
REAR_CX = 430.0
FRONT_CX = 770.0

BB_X = 585.0
BB_Y = 564.5
R_CRANK = 42.0

HIP_X = 538.0
HIP_Y = 442.0
L1 = 96.0
L2 = 96.0


def solve_ik(hx, hy, px, py, l1, l2):
    vx = px - hx
    vy = py - hy
    d = math.hypot(vx, vy)
    d_clamped = max(abs(l1 - l2) + 1e-4, min(l1 + l2 - 1e-4, d))
    cos_a = (l1 * l1 + d_clamped * d_clamped - l2 * l2) / (2.0 * l1 * d_clamped)
    cos_a = max(-1.0, min(1.0, cos_a))
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    ux = vx / d
    uy = vy / d
    # Forward knee bend (+X direction): normal (uy, -ux)
    kx = hx + l1 * (cos_a * ux + sin_a * uy)
    ky = hy + l1 * (cos_a * uy - sin_a * ux)
    return kx, ky


def build_leg_keyframes(phase_offset_rad: float, n_steps: int = 72):
    key_times = []
    paths = []
    pedal_translates = []
    for i in range(n_steps + 1):
        u = i / n_steps
        theta = 2.0 * math.pi * u + phase_offset_rad
        px = BB_X + R_CRANK * math.cos(theta)
        py = BB_Y + R_CRANK * math.sin(theta)
        kx, ky = solve_ik(HIP_X, HIP_Y, px, py, L1, L2)
        assert kx > (HIP_X + px) * 0.5 - 5, f"Knee bent backward at u={u}: kx={kx}"
        key_times.append(f"{u:.6f}")
        # Thigh + calf smooth joint path
        paths.append(f"M {HIP_X:.2f} {HIP_Y:.2f} L {kx:.2f} {ky:.2f} L {px:.2f} {py:.2f}")
        pedal_translates.append(f"{px:.2f} {py:.2f}")
    return ";".join(key_times), ";".join(paths), ";".join(pedal_translates)


def wheel_svg(cx, cy, r, prefix, dur="4s"):
    spokes = []
    for k in range(12):
        ang = k * 30.0
        rad = math.radians(ang)
        x2 = (r - 8) * math.cos(rad)
        y2 = (r - 8) * math.sin(rad)
        spokes.append(
            f'<line x1="0" y1="0" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#CBD5E1" stroke-width="2.2"/>'
        )
    # Visible valve & colored spoke marker to make rotation crystal clear
    spokes_str = "\n      ".join(spokes)
    return f'''
  <g id="{prefix}" transform="translate({cx:.2f}, {cy:.2f})">
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="720 0 0" dur="{dur}" repeatCount="indefinite"/>
      <circle cx="0" cy="0" r="{r:.2f}" fill="none" stroke="#1E293B" stroke-width="11"/>
      <circle cx="0" cy="0" r="{r - 5:.2f}" fill="none" stroke="#475569" stroke-width="2.5" stroke-dasharray="14 8"/>
      <circle cx="0" cy="0" r="{r - 9:.2f}" fill="none" stroke="#E2E8F0" stroke-width="4"/>
      {spokes_str}
      <line x1="0" y1="0" x2="{r - 10:.2f}" y2="0" stroke="#F59E0B" stroke-width="4.2" stroke-linecap="round"/>
      <circle cx="{r - 12:.2f}" cy="0" r="4.5" fill="#F59E0B"/>
      <circle cx="0" cy="0" r="11" fill="#334155" stroke="#E2E8F0" stroke-width="2.5"/>
      <circle cx="0" cy="0" r="4" fill="#94A3B8"/>
    </g>
  </g>'''


def far_tile(ox):
    # 400px repeating tile: distant mountains, Taipei-inspired skyline, clouds
    return f'''
    <g transform="translate({ox}, 0)">
      <path d="M 0 515 Q 70 430 150 475 Q 230 390 315 460 Q 365 485 400 515 L 400 580 L 0 580 Z" fill="#8FB3C9" opacity="0.55"/>
      <path d="M 0 530 Q 95 470 185 505 Q 275 450 360 495 L 400 530 L 400 580 L 0 580 Z" fill="#6E99B4" opacity="0.55"/>
      <!-- Distant skyline silhouettes -->
      <rect x="45" y="455" width="26" height="80" fill="#7CA0B8" opacity="0.5"/>
      <polygon points="175,535 182,430 186,382 190,430 197,535" fill="#6F94AE" opacity="0.6"/>
      <rect x="179" y="440" width="14" height="10" fill="#6F94AE" opacity="0.6"/>
      <rect x="177" y="460" width="18" height="10" fill="#6F94AE" opacity="0.6"/>
      <rect x="175" y="480" width="22" height="10" fill="#6F94AE" opacity="0.6"/>
      <rect x="295" y="470" width="32" height="65" fill="#7CA0B8" opacity="0.5"/>
      <!-- Clouds -->
      <g fill="#FFFFFF" opacity="0.82">
        <ellipse cx="95" cy="140" rx="46" ry="18"/>
        <ellipse cx="120" cy="130" rx="30" ry="20"/>
        <ellipse cx="72" cy="136" rx="24" ry="15"/>
        <ellipse cx="300" cy="195" rx="52" ry="16"/>
        <ellipse cx="322" cy="184" rx="28" ry="18"/>
      </g>
    </g>'''


def mid_tile(ox):
    # 600px repeating tile: Taiwanese apartment blocks & distant rooftops
    return f'''
    <g transform="translate({ox}, 0)">
      <rect x="15" y="340" width="110" height="220" rx="3" fill="#B8C4CC"/>
      <rect x="25" y="328" width="24" height="12" fill="#9AA8B2"/>
      <rect x="92" y="324" width="16" height="16" rx="2" fill="#7D8C96"/>
      <rect x="30" y="365" width="20" height="24" fill="#DCE6EC"/>
      <rect x="60" y="365" width="20" height="24" fill="#DCE6EC"/>
      <rect x="90" y="365" width="20" height="24" fill="#DCE6EC"/>
      <rect x="30" y="405" width="20" height="24" fill="#DCE6EC"/>
      <rect x="60" y="405" width="20" height="24" fill="#DCE6EC"/>
      <rect x="90" y="405" width="20" height="24" fill="#DCE6EC"/>

      <rect x="145" y="370" width="130" height="190" fill="#C9B9A6"/>
      <polygon points="140,370 210,338 280,370" fill="#9E5A47"/>
      <rect x="165" y="390" width="24" height="28" fill="#EFE8DF"/>
      <rect x="200" y="390" width="24" height="28" fill="#EFE8DF"/>
      <rect x="235" y="390" width="24" height="28" fill="#EFE8DF"/>

      <rect x="300" y="315" width="125" height="245" fill="#9DB4C0"/>
      <rect x="330" y="295" width="22" height="20" fill="#7F97A4"/>
      <rect x="375" y="299" width="22" height="16" rx="3" fill="#7F97A4"/>
      <g fill="#E2EDF2">
        <rect x="318" y="340" width="22" height="24"/>
        <rect x="352" y="340" width="22" height="24"/>
        <rect x="386" y="340" width="22" height="24"/>
        <rect x="318" y="382" width="22" height="24"/>
        <rect x="352" y="382" width="22" height="24"/>
        <rect x="386" y="382" width="22" height="24"/>
      </g>

      <rect x="445" y="385" width="138" height="175" fill="#D4C5B4"/>
      <rect x="445" y="375" width="138" height="12" fill="#5D7D6E"/>
      <rect x="468" y="405" width="28" height="30" fill="#F4EDE4"/>
      <rect x="515" y="405" width="28" height="30" fill="#F4EDE4"/>
    </g>'''


def fore_tile(ox):
    # 1200px repeating tile: Taiwanese streetscape (arcade shops, tea shop, postboxes, utility pole, trees, sidewalk & road markings)
    bricks = []
    for bx in range(0, 1200, 60):
        bricks.append(f'<line x1="{bx}" y1="590" x2="{bx}" y2="660" stroke="#B65B43" stroke-width="1.5" opacity="0.45"/>')
    dashes = []
    for dx in range(25, 1200, 150):
        dashes.append(f'<rect x="{dx}" y="718" width="76" height="10" rx="3" fill="#F8FAFC" opacity="0.88"/>')

    return f'''
    <g transform="translate({ox}, 0)">
      <!-- Shop row (qilou / arcade) -->
      <!-- Shop 1: Bubble Tea -->
      <rect x="40" y="330" width="240" height="260" fill="#F5E9D6" stroke="#D7C3A5" stroke-width="2"/>
      <rect x="40" y="330" width="240" height="48" fill="#1F6F54"/>
      <text x="160" y="362" font-family="Microsoft JhengHei, Noto Sans TC, sans-serif" font-size="24" font-weight="bold" fill="#FFF8E7" text-anchor="middle">山嵐手搖茶飲</text>
      <rect x="60" y="410" width="200" height="180" fill="#4B3B2B" opacity="0.18"/>
      <rect x="58" y="410" width="24" height="180" fill="#D97757"/>
      <rect x="238" y="410" width="24" height="180" fill="#D97757"/>
      <polygon points="36,410 284,410 274,436 46,436" fill="#E05A47"/>
      <rect x="96" y="452" width="128" height="82" rx="4" fill="#FFFDF8" stroke="#C8B69E" stroke-width="2"/>
      <rect x="112" y="468" width="96" height="14" rx="3" fill="#E2E8F0"/>
      <!-- Vertical lantern sign -->
      <rect x="285" y="355" width="38" height="105" rx="6" fill="#F59E0B" stroke="#92400E" stroke-width="2"/>
      <text x="304" y="388" font-family="Microsoft JhengHei, Noto Sans TC, sans-serif" font-size="18" font-weight="bold" fill="#78350F" text-anchor="middle">珍</text>
      <text x="304" y="414" font-family="Microsoft JhengHei, Noto Sans TC, sans-serif" font-size="18" font-weight="bold" fill="#78350F" text-anchor="middle">珠</text>
      <text x="304" y="440" font-family="Microsoft JhengHei, Noto Sans TC, sans-serif" font-size="18" font-weight="bold" fill="#78350F" text-anchor="middle">奶</text>

      <!-- Tree 1 -->
      <rect x="358" y="460" width="22" height="130" fill="#6D4C3D"/>
      <circle cx="369" cy="432" r="52" fill="#2F7D4E"/>
      <circle cx="336" cy="452" r="36" fill="#3B915C"/>
      <circle cx="404" cy="448" r="38" fill="#276940"/>

      <!-- Shop 2: Taiwanese Noodle Shop -->
      <rect x="445" y="345" width="250" height="245" fill="#EFE4D2" stroke="#CBB99B" stroke-width="2"/>
      <rect x="445" y="345" width="250" height="44" fill="#B91C1C"/>
      <text x="570" y="375" font-family="Microsoft JhengHei, Noto Sans TC, sans-serif" font-size="22" font-weight="bold" fill="#FEF3C7" text-anchor="middle">阿伯古早味麵攤</text>
      <rect x="470" y="418" width="200" height="172" fill="#FAF4E8"/>
      <rect x="462" y="418" width="22" height="172" fill="#C49A6C"/>
      <rect x="656" y="418" width="22" height="172" fill="#C49A6C"/>
      <rect x="498" y="440" width="144" height="150" fill="#78350F" opacity="0.12"/>
      <!-- Red lanterns -->
      <ellipse cx="515" cy="435" rx="14" ry="18" fill="#EF4444" stroke="#991B1B" stroke-width="1.5"/>
      <ellipse cx="625" cy="435" rx="14" ry="18" fill="#EF4444" stroke="#991B1B" stroke-width="1.5"/>

      <!-- Utility Pole with black/yellow hazard stripes -->
      <rect x="742" y="210" width="18" height="380" fill="#64748B"/>
      <rect x="742" y="455" width="18" height="16" fill="#FACC15"/>
      <rect x="742" y="487" width="18" height="16" fill="#FACC15"/>
      <rect x="742" y="519" width="18" height="16" fill="#FACC15"/>
      <rect x="722" y="232" width="58" height="8" fill="#475569"/>
      <path d="M 0 245 Q 375 280 750 236 Q 975 268 1200 245" fill="none" stroke="#334155" stroke-width="2" opacity="0.65"/>

      <!-- Taiwanese Postboxes (Green & Red) -->
      <rect x="815" y="516" width="28" height="74" rx="4" fill="#15803D" stroke="#0F5132" stroke-width="2"/>
      <rect x="812" y="512" width="34" height="10" rx="3" fill="#166534"/>
      <rect x="821" y="528" width="16" height="4" fill="#052E16"/>
      <rect x="850" y="516" width="28" height="74" rx="4" fill="#DC2626" stroke="#7F1D1D" stroke-width="2"/>
      <rect x="847" y="512" width="34" height="10" rx="3" fill="#B91C1C"/>
      <rect x="856" y="528" width="16" height="4" fill="#450A0A"/>

      <!-- Shop 3: Book & Stationery / Cafe -->
      <rect x="915" y="335" width="230" height="255" fill="#E8ECEF" stroke="#B6C2CC" stroke-width="2"/>
      <rect x="915" y="335" width="230" height="46" fill="#2563EB"/>
      <text x="1030" y="366" font-family="Microsoft JhengHei, Noto Sans TC, sans-serif" font-size="22" font-weight="bold" fill="#FFFFFF" text-anchor="middle">山城書屋咖啡</text>
      <rect x="940" y="405" width="180" height="125" rx="4" fill="#BAE6FD" stroke="#64748B" stroke-width="2"/>
      <line x1="1030" y1="405" x2="1030" y2="530" stroke="#64748B" stroke-width="2"/>

      <!-- Tree 2 -->
      <rect x="1162" y="472" width="18" height="118" fill="#6D4C3D"/>
      <circle cx="1171" cy="445" r="44" fill="#368854"/>

      <!-- Sidewalk -->
      <rect x="0" y="590" width="1200" height="70" fill="#D97B60"/>
      {''.join(bricks)}
      <line x1="0" y1="625" x2="1200" y2="625" stroke="#B65B43" stroke-width="1.5" opacity="0.45"/>
      <!-- Curb with yellow/red line accents -->
      <rect x="0" y="652" width="1200" height="10" fill="#94A3B8"/>
      <rect x="120" y="652" width="160" height="10" fill="#EF4444"/>
      <rect x="620" y="652" width="210" height="10" fill="#FACC15"/>

      <!-- Asphalt Road -->
      <rect x="0" y="662" width="1200" height="138" fill="#3B4252"/>
      <rect x="0" y="662" width="1200" height="5" fill="#2E3440"/>
      {''.join(dashes)}
      <rect x="0" y="772" width="1200" height="6" fill="#F8FAFC" opacity="0.7"/>
    </g>'''


def main():
    kt_r, path_r, trans_r = build_leg_keyframes(0.0, 72)
    kt_l, path_l, trans_l = build_leg_keyframes(math.pi, 72)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" id="scene">
  <defs>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#6EB5E5"/>
      <stop offset="55%" stop-color="#B9E1F6"/>
      <stop offset="100%" stop-color="#FCE7C8"/>
    </linearGradient>
    <linearGradient id="magpieBlue" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#2563EB"/>
      <stop offset="60%" stop-color="#1D4ED8"/>
      <stop offset="100%" stop-color="#1E3A8A"/>
    </linearGradient>
    <linearGradient id="bikeFrame" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#F59E0B"/>
      <stop offset="100%" stop-color="#D97706"/>
    </linearGradient>
    <clipPath id="stageClip">
      <rect x="0" y="0" width="{W}" height="{H}"/>
    </clipPath>
  </defs>

  <g clip-path="url(#stageClip)">
    <!-- Sky & Sun -->
    <rect x="0" y="0" width="{W}" height="{H}" fill="url(#skyGrad)"/>
    <circle cx="980" cy="145" r="56" fill="#FEF08A" opacity="0.88"/>
    <circle cx="980" cy="145" r="76" fill="#FDE68A" opacity="0.28"/>

    <!-- Layer 1: Far Parallax Background (0.333x speed, period=400px, shift=-400px in 4s) -->
    <g id="bg-far">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-400 0" dur="4s" repeatCount="indefinite"/>
      {far_tile(0)}
      {far_tile(400)}
      {far_tile(800)}
      {far_tile(1200)}
    </g>

    <!-- Layer 2: Mid Parallax Background (0.5x speed, period=600px, shift=-600px in 4s) -->
    <g id="bg-mid">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-600 0" dur="4s" repeatCount="indefinite"/>
      {mid_tile(0)}
      {mid_tile(600)}
      {mid_tile(1200)}
    </g>

    <!-- Layer 3: Foreground Streetscape (1.0x speed = 2 * wheel circumference = 1200px in 4s) -->
    <g id="bg-fore">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-1200 0" dur="4s" repeatCount="indefinite"/>
      {fore_tile(0)}
      {fore_tile(1200)}
    </g>

    <!-- Bicycle & Taiwan Blue Magpie Rider -->
    <g id="cyclist-rig">
      <!-- Ground contact shadow -->
      <ellipse cx="600" cy="{GROUND_Y + 4:.1f}" rx="235" ry="12" fill="#1E293B" opacity="0.32"/>

      <!-- Left Pedal & Crank (far side) -->
      <g id="crank-left-group" transform="translate({BB_X:.2f}, {BB_Y:.2f})">
        <g>
          <animateTransform attributeName="transform" type="rotate" from="180 0 0" to="540 0 0" dur="2s" repeatCount="indefinite"/>
          <line x1="0" y1="0" x2="{R_CRANK:.2f}" y2="0" stroke="#64748B" stroke-width="8" stroke-linecap="round"/>
          <circle id="pedal-left-center" cx="{R_CRANK:.2f}" cy="0" r="4" fill="#475569"/>
        </g>
      </g>
      <!-- Left Pedal Platform (horizontal) -->
      <g id="pedal-left-plate">
        <animateTransform attributeName="transform" type="translate" values="{trans_l}" keyTimes="{kt_l}" calcMode="linear" dur="2s" repeatCount="indefinite"/>
        <rect x="-15" y="-4" width="30" height="8" rx="3" fill="#334155"/>
      </g>
      <!-- Left Leg (far side, articulated 2-link IK) -->
      <path id="leg-left" d="M {HIP_X:.2f} {HIP_Y:.2f} L {HIP_X+40:.2f} {HIP_Y+55:.2f} L {BB_X-R_CRANK:.2f} {BB_Y:.2f}"
            fill="none" stroke="#B91C1C" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">
        <animate attributeName="d" values="{path_l}" keyTimes="{kt_l}" calcMode="linear" dur="2s" repeatCount="indefinite"/>
      </path>
      <!-- Left Foot (always on left pedal) -->
      <g id="foot-left">
        <animateTransform attributeName="transform" type="translate" values="{trans_l}" keyTimes="{kt_l}" calcMode="linear" dur="2s" repeatCount="indefinite"/>
        <path d="M -8 -2 L 15 -2 C 18 -2 19 3 15 4 L -10 4 Z" fill="#B91C1C" stroke="#7F1D1D" stroke-width="1.2"/>
        <circle cx="0" cy="0" r="3" fill="#DC2626"/>
      </g>

      <!-- Rear & Front Wheels -->
      {wheel_svg(REAR_CX, WHEEL_CY, R_WHEEL, "wheel-rear", "4s")}
      {wheel_svg(FRONT_CX, WHEEL_CY, R_WHEEL, "wheel-front", "4s")}

      <!-- Bicycle Frame -->
      <g id="bicycle-frame">
        <!-- Rear triangle & main diamond -->
        <line x1="{REAR_CX:.1f}" y1="{WHEEL_CY:.1f}" x2="{BB_X:.1f}" y2="{BB_Y:.1f}" stroke="url(#bikeFrame)" stroke-width="9" stroke-linecap="round"/>
        <line x1="{REAR_CX:.1f}" y1="{WHEEL_CY:.1f}" x2="540" y2="478" stroke="url(#bikeFrame)" stroke-width="8" stroke-linecap="round"/>
        <line x1="{BB_X:.1f}" y1="{BB_Y:.1f}" x2="528" y2="446" stroke="#94A3B8" stroke-width="8" stroke-linecap="round"/>
        <line x1="{BB_X:.1f}" y1="{BB_Y:.1f}" x2="540" y2="478" stroke="url(#bikeFrame)" stroke-width="10" stroke-linecap="round"/>
        <line x1="540" y1="478" x2="704" y2="462" stroke="url(#bikeFrame)" stroke-width="10" stroke-linecap="round"/>
        <line x1="{BB_X:.1f}" y1="{BB_Y:.1f}" x2="710" y2="482" stroke="url(#bikeFrame)" stroke-width="10" stroke-linecap="round"/>
        <!-- Front fork & stem -->
        <line x1="702" y1="448" x2="{FRONT_CX:.1f}" y2="{WHEEL_CY:.1f}" stroke="url(#bikeFrame)" stroke-width="10" stroke-linecap="round"/>
        <line x1="702" y1="448" x2="693" y2="412" stroke="#CBD5E1" stroke-width="8" stroke-linecap="round"/>
        <!-- Handlebar -->
        <path d="M 693 412 Q 674 404 654 414" fill="none" stroke="#334155" stroke-width="8" stroke-linecap="round"/>
        <circle cx="652" cy="415" r="6" fill="#1E293B"/>
        <!-- Front Basket & Headlight -->
        <polygon points="712,422 762,422 752,462 716,462" fill="#C28E56" stroke="#78350F" stroke-width="2.5"/>
        <line x1="714" y1="436" x2="758" y2="436" stroke="#78350F" stroke-width="2"/>
        <line x1="715" y1="449" x2="755" y2="449" stroke="#78350F" stroke-width="2"/>
        <circle cx="755" cy="478" r="9" fill="#FEF08A" stroke="#475569" stroke-width="2.5"/>
        <!-- Saddle -->
        <path d="M 505 446 Q 530 436 556 446 Q 544 457 510 455 Z" fill="#1E293B"/>
        <!-- Chain & Chainring -->
        <line x1="{REAR_CX:.1f}" y1="{WHEEL_CY - 12:.1f}" x2="{BB_X:.1f}" y2="{BB_Y - 22:.1f}" stroke="#475569" stroke-width="3.5" stroke-dasharray="6 4"/>
        <line x1="{REAR_CX:.1f}" y1="{WHEEL_CY + 12:.1f}" x2="{BB_X:.1f}" y2="{BB_Y + 22:.1f}" stroke="#475569" stroke-width="3.5" stroke-dasharray="6 4"/>
        <circle cx="{BB_X:.1f}" cy="{BB_Y:.1f}" r="24" fill="#94A3B8" stroke="#475569" stroke-width="3"/>
        <circle cx="{BB_X:.1f}" cy="{BB_Y:.1f}" r="14" fill="#3B4252"/>
      </g>

      <!-- Taiwan Blue Magpie (Urocissa caerulea) -->
      <g id="magpie-body">
        <!-- Subtle rider bob synced with 2s pedal cycle (2 bobs per revolution = 1s) -->
        <animateTransform attributeName="transform" type="translate" values="0 0; 0 -3; 0 0; 0 -3; 0 0" keyTimes="0;0.25;0.5;0.75;1" dur="2s" repeatCount="indefinite"/>

        <!-- Long Streaming Tail Feathers (blue body, black band, white tips) swaying in the wind -->
        <g id="tail-feathers">
          <!-- Secondary upper tail feather -->
          <g>
            <animateTransform attributeName="transform" type="rotate" values="-4 495 415; 5 495 415; -4 495 415" keyTimes="0;0.5;1" dur="2s" repeatCount="indefinite"/>
            <path d="M 500 412 Q 385 385 268 355 Q 262 365 270 374 Q 385 404 498 424 Z" fill="#1D4ED8"/>
            <path d="M 308 365 Q 290 361 275 357 Q 271 365 277 372 Q 292 376 309 380 Z" fill="#0F172A"/>
            <path d="M 277 357 Q 263 354 252 353 Q 254 366 266 372 L 278 372 Z" fill="#FFFFFF"/>
          </g>
          <!-- Primary longest tail feather -->
          <g>
            <animateTransform attributeName="transform" type="rotate" values="3 495 420; -6 495 420; 3 495 420" keyTimes="0;0.5;1" dur="2s" repeatCount="indefinite"/>
            <path d="M 498 418 Q 365 408 212 390 Q 204 402 214 412 Q 365 428 496 432 Z" fill="#2563EB"/>
            <path d="M 258 395 Q 238 393 220 391 Q 215 401 223 411 Q 241 413 260 415 Z" fill="#0F172A"/>
            <path d="M 222 391 Q 203 389 190 392 Q 194 408 210 412 L 224 411 Z" fill="#FFFFFF"/>
          </g>
          <!-- Lower tail feather -->
          <g>
            <animateTransform attributeName="transform" type="rotate" values="-2 495 426; 6 495 426; -2 495 426" keyTimes="0;0.5;1" dur="2s" repeatCount="indefinite"/>
            <path d="M 500 424 Q 395 430 296 436 Q 292 446 300 453 Q 398 446 498 436 Z" fill="#1E40AF"/>
            <path d="M 332 434 Q 316 435 303 436 Q 300 444 306 451 Q 319 450 334 449 Z" fill="#0F172A"/>
            <path d="M 304 436 Q 288 437 278 441 Q 282 452 296 453 L 307 451 Z" fill="#FFFFFF"/>
          </g>
        </g>

        <!-- Blue Torso -->
        <path d="M 495 418 C 500 370 538 340 582 344 C 612 348 625 385 604 418 C 585 446 530 452 495 418 Z" fill="url(#magpieBlue)"/>
        <!-- Black Breast & Neck -->
        <path d="M 556 344 C 582 320 620 322 634 350 C 642 368 632 398 606 416 C 584 410 568 386 556 344 Z" fill="#111827"/>
        <!-- Head -->
        <circle cx="606" cy="336" r="34" fill="#111827"/>
        <!-- Yellow Eye & Pupil -->
        <circle cx="620" cy="328" r="8.5" fill="#FACC15"/>
        <circle cx="622" cy="328" r="4.5" fill="#0F172A"/>
        <circle cx="624" cy="326" r="1.8" fill="#FFFFFF"/>
        <!-- Red Beak (Taiwan Blue Magpie signature red bill) -->
        <path d="M 634 324 C 655 322 674 328 680 338 C 668 344 646 344 633 341 Z" fill="#EF4444"/>
        <path d="M 633 338 C 650 338 666 340 674 343 C 661 348 644 348 632 345 Z" fill="#DC2626"/>

        <!-- Wing reaching handlebar with gentle flap -->
        <g id="magpie-wing">
          <animateTransform attributeName="transform" type="rotate" values="-3 565 376; 4 565 376; -3 565 376" keyTimes="0;0.5;1" dur="2s" repeatCount="indefinite"/>
          <path d="M 552 374 C 584 362 630 384 654 412 C 638 424 592 414 552 396 Z" fill="#1D4ED8" stroke="#1E3A8A" stroke-width="2"/>
          <path d="M 564 382 C 590 376 620 390 638 408" fill="none" stroke="#60A5FA" stroke-width="3" stroke-linecap="round"/>
        </g>
      </g>

      <!-- Right Leg (near side, articulated 2-link IK) -->
      <path id="leg-right" d="M {HIP_X:.2f} {HIP_Y:.2f} L {HIP_X+40:.2f} {HIP_Y+55:.2f} L {BB_X+R_CRANK:.2f} {BB_Y:.2f}"
            fill="none" stroke="#EF4444" stroke-width="12" stroke-linecap="round" stroke-linejoin="round">
        <animate attributeName="d" values="{path_r}" keyTimes="{kt_r}" calcMode="linear" dur="2s" repeatCount="indefinite"/>
      </path>

      <!-- Right Crank Arm & Pedal Center (near side) -->
      <g id="crank-right-group" transform="translate({BB_X:.2f}, {BB_Y:.2f})">
        <g>
          <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="2s" repeatCount="indefinite"/>
          <line x1="0" y1="0" x2="{R_CRANK:.2f}" y2="0" stroke="#E2E8F0" stroke-width="9" stroke-linecap="round"/>
          <circle id="pedal-right-center" cx="{R_CRANK:.2f}" cy="0" r="4" fill="#94A3B8"/>
        </g>
      </g>

      <!-- Right Pedal Platform (horizontal) -->
      <g id="pedal-right-plate">
        <animateTransform attributeName="transform" type="translate" values="{trans_r}" keyTimes="{kt_r}" calcMode="linear" dur="2s" repeatCount="indefinite"/>
        <rect x="-15" y="-4" width="30" height="8" rx="3" fill="#1E293B"/>
      </g>

      <!-- Right Foot (always on right pedal) -->
      <g id="foot-right">
        <animateTransform attributeName="transform" type="translate" values="{trans_r}" keyTimes="{kt_r}" calcMode="linear" dur="2s" repeatCount="indefinite"/>
        <path d="M -8 -2 L 16 -2 C 19 -2 20 3 16 4 L -10 4 Z" fill="#EF4444" stroke="#991B1B" stroke-width="1.2"/>
        <circle cx="0" cy="0" r="3" fill="#FCA5A5"/>
      </g>
    </g>
  </g>
</svg>
'''
    with open(SVG_PATH, "w", encoding="utf-8") as f:
        f.write(svg)
    print("Generated:", SVG_PATH, "size:", os.path.getsize(SVG_PATH))


if __name__ == "__main__":
    main()
