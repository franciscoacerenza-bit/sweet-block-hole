import os, re, glob, math, wave
import numpy as np
import cairosvg
from PIL import Image, ImageDraw

os.makedirs("app/src/main/assets", exist_ok=True)
os.makedirs("app/src/main/res/drawable", exist_ok=True)
os.makedirs("app/src/main/res/raw", exist_ok=True)

gv_p = "app/src/main/java/com/sweet/blockhole/GameView.kt"
gv = open(gv_p).read()

gv = gv.replace('arrayOf("Castellano", "English", "Português", "中文")', 'arrayOf("English", "Castellano", "Português", "中文")')
gv = gv.replace('arrayOf("JUGAR", "PLAY", "JOGAR", "开始游戏")', 'arrayOf("PLAY", "JUGAR", "JOGAR", "开始游戏")')
gv = gv.replace('arrayOf("Nivel", "Level", "Nível", "关卡")', 'arrayOf("Level", "Nivel", "Nível", "关卡")')
gv = gv.replace('arrayOf("Líneas", "Lines", "Linhas", "消除行")', 'arrayOf("Lines", "Líneas", "Linhas", "消除行")')
gv = gv.replace('arrayOf("Puntos", "Score", "Pontos", "分数")', 'arrayOf("Score", "Puntos", "Pontos", "分数")')
gv = gv.replace('arrayOf("¡Nivel Superado!", "Level Clear!", "Nível Concluído!", "关卡完成！")', 'arrayOf("Level Clear!", "¡Nivel Superado!", "Nível Concluído!", "关卡完成！")')
gv = gv.replace('arrayOf("Siguiente Nivel", "Next Level", "Próximo Nível", "下一关")', 'arrayOf("Next Level", "Siguiente Nivel", "Próximo Nível", "下一关")')
gv = gv.replace('arrayOf("¡Sin espacio!", "No Moves Left!", "Sem Espaço!", "没有空间了！")', 'arrayOf("No Moves Left!", "¡Sin espacio!", "Sem Espaço!", "没有空间了！")')
gv = gv.replace('arrayOf("Reintentar", "Retry", "Tentar de Novo", "重试")', 'arrayOf("Retry", "Reintentar", "Tentar de Novo", "重试")')

gv = gv.replace("private var screenState = 0", "var screenState = 0\n    var lang = 0\n    fun launchFromIntro(selLang: Int) { lang = selLang; sound.stopBgm(); sound.bgmMode = 1; sound.startBgm(); startNewGame() }")
gv = gv.replace("private var lang = 0", "")
gv = gv.replace("private fun startNewGame()", "fun startNewGame()")
gv = gv.replace("var filledCount: Int = 1", "var filledCount: Int = 0")
gv = gv.replace("private fun onCakeEaten(cake: PitCake) {", "private fun onCakeEaten(cake: PitCake) {\n        val match = slots.firstOrNull { it != null && it.filledCount < it.template.cells.size && (it.flavor == cake.flavor || feverTimer > 0f) }\n        if (match != null) { match.filledCount++; eatNoteStep++; sound.playComboEat(eatNoteStep); if (feverTimer > 0f) { score += 15; sweetCoins += 1 }; if (pitCakes.size < 7) refillPit(); return }\n        if (slots.any { it != null && it.filledCount < it.template.cells.size }) { score += 5; sound.playEat(); if (pitCakes.size < 7) refillPit(); return }")
gv = gv.replace("private fun checkAnyMovePossible(): Boolean {", "private fun checkAnyMovePossible(): Boolean {\n        if (slots.any { it != null && it.filledCount == 0 }) return true")

gv = gv.replace("private var holeMouthOpen = 0f", "private var holeMouthOpen = 0f\n    private var holeEatPulse = 0f\n    private val falling3D = mutableListOf<FloatArray>()\n    private var levelCutsceneTimer = 0f\n    private var loseCutsceneTimer = 0f\n    private var prevScreenCut = 0\n    private var holdingHole = false\n    private var zoom3D = 0f\n    private var lastTouchX = 0f\n    private var lastTouchY = 0f\n    private var anchorX = 0f\n    private var anchorY = 0f\n    private var joyVX = 0f\n    private var joyVY = 0f\n    private var camOffX = 0f\n    private var camOffY = 0f")
gv = gv.replace("if (pitRect.contains(x, y)) {", "if (pitRect.contains(x, y)) {\n                    holdingHole = true; lastTouchX = x; lastTouchY = y; anchorX = width * 0.5f; anchorY = height * 0.54f; joyVX = 0f; joyVY = 0f; sound.bgmMode = 2; sound.startBgm()")
gv = gv.replace("} else if (event.action == MotionEvent.ACTION_MOVE && screenState == 1) {", "} else if (event.action == MotionEvent.ACTION_MOVE && screenState == 1) {\n            if (holdingHole) {\n                val dx = x - lastTouchX; val dy = y - lastTouchY\n                lastTouchX = x; lastTouchY = y\n                val maxOffX = ((width * 1.15f - holeRadius * 1.6f) / 2.4f).coerceAtLeast(20f)\n                val maxOffY = ((height * 0.78f * 1.15f - holeRadius * 1.6f) / 2.4f).coerceAtLeast(20f)\n                camOffX = (camOffX + dx * 0.45f).coerceIn(-maxOffX, maxOffX)\n                camOffY = (camOffY + dy * 0.45f).coerceIn(-maxOffY, maxOffY)\n                val ox = x - anchorX; val oy = y - anchorY\n                val dist = kotlin.math.hypot(ox, oy)\n                if (dist > 35f) { val sp = ((dist - 35f) / 140f).coerceIn(0f, 1.4f); joyVX = (ox / dist) * sp; joyVY = (oy / dist) * sp } else { joyVX = 0f; joyVY = 0f }\n                return true\n            }")
gv = gv.replace("else if (event.action == MotionEvent.ACTION_UP && screenState == 1) {", "else if ((event.action == MotionEvent.ACTION_UP || event.action == MotionEvent.ACTION_CANCEL) && screenState == 1) {\n            if (holdingHole) { holdingHole = false; zoom3D = 0f; joyVX = 0f; joyVY = 0f; camOffX = 0f; camOffY = 0f; holeX = pitRect.centerX(); holeY = pitRect.centerY(); sound.bgmMode = 1; sound.startBgm(); return true }")
gv = gv.replace("if (holeMouthOpen > 0f)", "val tz = if (holdingHole && screenState == 1) 1f else 0f; zoom3D += (tz - zoom3D) * kotlin.math.min(1f, dt * 11f); if (holeMouthOpen > 0f)")
ns_svg = "http://www." + "w3.org" + "/2000/svg"


pup_defs = '''<defs>
  <g id="pup_body">
    <ellipse cx="256" cy="378" rx="92" ry="88" fill="#FFF8F0" stroke="#3D1A0A" stroke-width="12"/>
    <path d="M180 395 Q256 425 332 395 Q325 455 256 458 Q187 455 180 395 Z" fill="#F3E2CE"/>
    <line x1="215" y1="418" x2="215" y2="458" stroke="#3D1A0A" stroke-width="10" stroke-linecap="round"/>
    <line x1="256" y1="422" x2="256" y2="462" stroke="#3D1A0A" stroke-width="10" stroke-linecap="round"/>
    <line x1="297" y1="418" x2="297" y2="458" stroke="#3D1A0A" stroke-width="10" stroke-linecap="round"/>
    <rect x="174" y="302" width="164" height="32" rx="16" fill="#FF2E63" stroke="#3D1A0A" stroke-width="11"/>
    <circle cx="256" cy="336" r="22" fill="#FACC15" stroke="#3D1A0A" stroke-width="10"/>
    <ellipse cx="122" cy="238" rx="38" ry="74" transform="rotate(16 122 238)" fill="#A47148" stroke="#3D1A0A" stroke-width="12"/>
    <ellipse cx="390" cy="238" rx="38" ry="74" transform="rotate(-16 390 238)" fill="#A47148" stroke="#3D1A0A" stroke-width="12"/>
    <circle cx="256" cy="212" r="118" fill="#FFFDF9" stroke="#3D1A0A" stroke-width="13"/>
    <circle cx="304" cy="202" r="46" fill="#A47148"/>
    <polygon points="196,108 184,48 226,82 256,34 286,82 328,48 316,108" fill="#FACC15" stroke="#3D1A0A" stroke-width="12" stroke-linejoin="round"/>
    <circle cx="256" cy="84" r="12" fill="#FF2E63" stroke="#3D1A0A" stroke-width="6"/>
  </g>
</defs>'''

svg_pup_happy = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{pup_defs}
  <g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#pup_body"/></g><use href="#pup_body"/>
  <circle cx="208" cy="206" r="21" fill="#3D1A0A"/><circle cx="304" cy="206" r="21" fill="#3D1A0A"/>
  <circle cx="201" cy="198" r="8" fill="#FFF"/><circle cx="297" cy="198" r="8" fill="#FFF"/>
  <ellipse cx="174" cy="236" rx="22" ry="13" fill="#FF75A8" opacity="0.85"/><ellipse cx="338" cy="236" rx="22" ry="13" fill="#FF75A8" opacity="0.85"/>
  <ellipse cx="256" cy="234" rx="15" ry="10" fill="#3D1A0A"/>
  <path d="M234 252 Q245 268 256 252 Q267 268 278 252" stroke="#3D1A0A" stroke-width="9" fill="none" stroke-linecap="round"/>
  <path d="M244 258 Q256 286 268 258 Z" fill="#FF5C8A" stroke="#3D1A0A" stroke-width="7"/>
</svg>'''

svg_pup_cry = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{pup_defs}
  <g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#pup_body"/></g><use href="#pup_body"/>
  <rect x="186" y="210" width="32" height="125" rx="14" fill="#38BDF8" opacity="0.88"/>
  <rect x="294" y="210" width="32" height="125" rx="14" fill="#38BDF8" opacity="0.88"/>
  <polyline points="186,192 222,208 186,224" fill="none" stroke="#3D1A0A" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
  <polyline points="326,192 290,208 326,224" fill="none" stroke="#3D1A0A" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
  <ellipse cx="256" cy="236" rx="15" ry="10" fill="#3D1A0A"/>
  <ellipse cx="256" cy="268" rx="26" ry="20" fill="#FF4D8D" stroke="#3D1A0A" stroke-width="9"/>
</svg>'''

hole_defs = '''<defs>
  <radialGradient id="hg" cx="50%" cy="45%" r="55%">
    <stop offset="0%" stop-color="#05010D"/><stop offset="68%" stop-color="#19073B"/><stop offset="90%" stop-color="#6D28D9"/><stop offset="100%" stop-color="#F472B6"/>
  </radialGradient>
  <g id="hole_core">
    <circle cx="256" cy="256" r="184" fill="url(#hg)" stroke="#3B0764" stroke-width="14"/>
    <ellipse cx="256" cy="256" rx="218" ry="62" transform="rotate(-16 256 256)" fill="none" stroke="#7DD3FC" stroke-width="16"/>
    <ellipse cx="256" cy="256" rx="218" ry="62" transform="rotate(-16 256 256)" fill="none" stroke="#FFFFFF" stroke-width="6"/>
  </g>
</defs>'''

svg_hole_idle = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{hole_defs}
  <g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#hole_core"/></g><use href="#hole_core"/>
  <circle cx="196" cy="236" r="32" fill="#FFFFFF" stroke="#1E0636" stroke-width="8"/><circle cx="316" cy="236" r="32" fill="#FFFFFF" stroke="#1E0636" stroke-width="8"/>
  <circle cx="202" cy="238" r="17" fill="#1E0636"/><circle cx="322" cy="238" r="17" fill="#1E0636"/>
  <circle cx="193" cy="228" r="7" fill="#FFF"/><circle cx="313" cy="228" r="7" fill="#FFF"/>
  <path d="M224 286 Q256 326 288 286 Z" fill="#FF3D85" stroke="#FFFFFF" stroke-width="6"/>
</svg>'''

cairosvg.svg2png(bytestring=svg_pup_happy.encode(), write_to="app/src/main/res/drawable/pup_happy.png", output_width=512, output_height=512)
cairosvg.svg2png(bytestring=svg_pup_cry.encode(), write_to="app/src/main/res/drawable/pup_cry.png", output_width=512, output_height=512)
cairosvg.svg2png(bytestring=svg_hole_idle.encode(), write_to="app/src/main/res/drawable/hole_idle.png", output_width=512, output_height=512)

for cname, c_main, c_light, c_dark in [("cake_0","#FF5C9D","#FFC2DC","#D81B60"),("cake_1","#8D5524","#D4A373","#4A2511"),("cake_2","#10B981","#A7F3D0","#065F46"),("cake_3","#F97316","#FED7AA","#9A3412"),("cake_4","#6366F1","#C7D2FE","#312E81"),("cake_5","#EAB308","#FEF08A","#854D0E")]:
    svg_ck = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512"><defs><g id="ck_g">
      <ellipse cx="256" cy="340" rx="164" ry="82" fill="{c_dark}" stroke="#3D1A0A" stroke-width="13"/>
      <rect x="92" y="216" width="328" height="124" fill="{c_main}" stroke="#3D1A0A" stroke-width="13"/>
      <ellipse cx="256" cy="340" rx="164" ry="82" fill="{c_main}"/>
      <path d="M92 276 Q256 348 420 276" fill="none" stroke="#FFF8E7" stroke-width="24" stroke-linecap="round"/>
      <ellipse cx="256" cy="216" rx="166" ry="84" fill="{c_light}" stroke="#3D1A0A" stroke-width="13"/>
      <circle cx="256" cy="154" r="38" fill="#FF1E56" stroke="#3D1A0A" stroke-width="11"/><circle cx="244" cy="142" r="11" fill="#FFFFFF"/>
      <circle cx="204" cy="322" r="16" fill="#3D1A0A"/><circle cx="308" cy="322" r="16" fill="#3D1A0A"/>
      <path d="M238 340 Q256 364 274 340" stroke="#3D1A0A" stroke-width="10" fill="none" stroke-linecap="round"/>
    </g></defs><g stroke="#FFFFFF" stroke-width="32" stroke-linejoin="round"><use href="#ck_g"/></g><use href="#ck_g"/></svg>'''
    cairosvg.svg2png(bytestring=svg_ck.encode(), write_to=f"app/src/main/res/drawable/{cname}.png", output_width=512, output_height=512)

svg_candy_hills = f'''<svg xmlns="{ns_svg}" width="720" height="1560" viewBox="0 0 720 1560">
  <defs><linearGradient id="skyCandy" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#1E0E45"/><stop offset="35%" stop-color="#5B21B6"/><stop offset="68%" stop-color="#EC4899"/><stop offset="100%" stop-color="#FEF3C7"/></linearGradient></defs>
  <rect width="720" height="1560" fill="url(#skyCandy)"/>
  <circle cx="585" cy="145" r="46" fill="#FEF08A" opacity="0.92"/><circle cx="564" cy="133" r="39" fill="#32146B"/>
  <g fill="none" stroke-linecap="round" opacity="0.78">
    <path d="M-40 860 A400 380 0 0 1 760 860" stroke="#FF75A8" stroke-width="34"/><path d="M-6 860 A366 346 0 0 1 726 860" stroke="#FDBA74" stroke-width="34"/>
    <path d="M28 860 A332 312 0 0 1 692 860" stroke="#FEF08A" stroke-width="34"/><path d="M62 860 A298 278 0 0 1 658 860" stroke="#6EE7B7" stroke-width="34"/><path d="M96 860 A264 244 0 0 1 624 860" stroke="#7DD3FC" stroke-width="34"/>
  </g>
  <path d="M-30 820 Q180 690 390 790 Q570 865 750 750 L750 1560 L-30 1560 Z" fill="#E9D5FF" stroke="#7E22CE" stroke-width="6"/>
  <rect x="92" y="755" width="24" height="90" rx="12" fill="#B57B4C"/><circle cx="76" cy="735" r="38" fill="#FF9EC7"/><circle cx="132" cy="735" r="38" fill="#FF9EC7"/><circle cx="104" cy="702" r="46" fill="#FFC2DC"/>
  <rect x="604" y="735" width="24" height="95" rx="12" fill="#B57B4C"/><circle cx="586" cy="715" r="40" fill="#93C5FD"/><circle cx="644" cy="715" r="40" fill="#93C5FD"/><circle cx="615" cy="680" r="48" fill="#BAE6FD"/>
  <path d="M-30 885 Q240 965 480 845 Q610 785 750 855 L750 1560 L-30 1560 Z" fill="#FCE7F3" stroke="#9D174D" stroke-width="6"/>
  <path d="M-30 965 Q190 905 380 965 Q560 1020 750 945 L750 1560 L-30 1560 Z" fill="#FFF1F7" stroke="#BE185D" stroke-width="7"/>
</svg>'''
cairosvg.svg2png(bytestring=svg_candy_hills.encode(), write_to="app/src/main/res/drawable/start_palace_bg.png", output_width=720, output_height=1560)
pup_nocrown = '''<defs>
  <g id="pup_nc">
    <ellipse cx="256" cy="378" rx="92" ry="88" fill="#FFF8F0" stroke="#3D1A0A" stroke-width="12"/>
    <rect x="174" y="302" width="164" height="32" rx="16" fill="#FF2E63" stroke="#3D1A0A" stroke-width="11"/>
    <circle cx="256" cy="336" r="22" fill="#FACC15" stroke="#3D1A0A" stroke-width="10"/>
    <ellipse cx="122" cy="242" rx="38" ry="72" transform="rotate(16 122 242)" fill="#A47148" stroke="#3D1A0A" stroke-width="12"/>
    <ellipse cx="390" cy="242" rx="38" ry="72" transform="rotate(-16 390 242)" fill="#A47148" stroke="#3D1A0A" stroke-width="12"/>
    <circle cx="256" cy="218" r="116" fill="#FFFDF9" stroke="#3D1A0A" stroke-width="13"/>
    <circle cx="304" cy="208" r="45" fill="#A47148"/>
  </g>
  <g id="pup_face">
    <circle cx="208" cy="212" r="20" fill="#3D1A0A"/><circle cx="304" cy="212" r="20" fill="#3D1A0A"/>
    <circle cx="201" cy="204" r="8" fill="#FFF"/><circle cx="297" cy="204" r="8" fill="#FFF"/>
    <ellipse cx="174" cy="242" rx="22" ry="13" fill="#FF75A8" opacity="0.85"/><ellipse cx="338" cy="242" rx="22" ry="13" fill="#FF75A8" opacity="0.85"/>
    <ellipse cx="256" cy="240" rx="15" ry="10" fill="#3D1A0A"/>
    <path d="M234 258 Q245 274 256 258 Q267 274 278 258" stroke="#3D1A0A" stroke-width="9" fill="none" stroke-linecap="round"/>
  </g>
</defs>'''

svg_s0 = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{pup_nocrown}
  <g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#pup_nc"/><circle cx="198" cy="76" r="44"/><circle cx="256" cy="60" r="52"/><circle cx="314" cy="76" r="44"/><rect x="184" y="84" width="144" height="44" rx="14"/></g>
  <use href="#pup_nc"/><use href="#pup_face"/>
  <circle cx="198" cy="76" r="44" fill="#FFFFFF" stroke="#3D1A0A" stroke-width="11"/><circle cx="314" cy="76" r="44" fill="#FFFFFF" stroke="#3D1A0A" stroke-width="11"/><circle cx="256" cy="60" r="52" fill="#FFFFFF" stroke="#3D1A0A" stroke-width="11"/>
  <rect x="184" y="84" width="144" height="44" rx="14" fill="#FFFFFF" stroke="#3D1A0A" stroke-width="11"/><rect x="188" y="108" width="136" height="16" fill="#FF2E63"/>
</svg>'''

svg_s1 = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{pup_nocrown}
  <g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#pup_nc"/><polygon points="196,114 184,54 226,88 256,40 286,88 328,54 316,114"/></g>
  <use href="#pup_nc"/><use href="#pup_face"/>
  <polygon points="196,114 184,54 226,88 256,40 286,88 328,54 316,114" fill="#FACC15" stroke="#3D1A0A" stroke-width="12" stroke-linejoin="round"/>
  <rect x="164" y="186" width="82" height="46" rx="12" fill="#0F172A" stroke="#00F0FF" stroke-width="9"/><rect x="266" y="186" width="82" height="46" rx="12" fill="#0F172A" stroke="#00F0FF" stroke-width="9"/>
  <line x1="246" y1="204" x2="266" y2="204" stroke="#00F0FF" stroke-width="9"/>
</svg>'''

svg_s2 = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{pup_nocrown}
  <g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#pup_nc"/><ellipse cx="212" cy="76" rx="28" ry="74" transform="rotate(-10 212 76)"/><ellipse cx="300" cy="76" rx="28" ry="74" transform="rotate(10 300 76)"/></g>
  <ellipse cx="212" cy="76" rx="28" ry="74" transform="rotate(-10 212 76)" fill="#FF6B9D" stroke="#3D1A0A" stroke-width="12"/>
  <ellipse cx="300" cy="76" rx="28" ry="74" transform="rotate(10 300 76)" fill="#FF6B9D" stroke="#3D1A0A" stroke-width="12"/>
  <use href="#pup_nc"/><use href="#pup_face"/>
  <circle cx="256" cy="116" r="16" fill="#FACC15" stroke="#3D1A0A" stroke-width="8"/>
</svg>'''

svg_s3 = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{hole_defs}
  <circle cx="256" cy="256" r="224" fill="#FFFDF9"/><circle cx="256" cy="256" r="206" fill="#7C3F1D" stroke="#3D1A0A" stroke-width="12"/>
  <g transform="translate(256 256) scale(0.76) translate(-256 -256)"><use href="#hole_core"/>
    <circle cx="196" cy="236" r="32" fill="#FFF"/><circle cx="316" cy="236" r="32" fill="#FFF"/><circle cx="202" cy="238" r="17" fill="#1E0636"/><circle cx="322" cy="238" r="17" fill="#1E0636"/>
  </g>
</svg>'''

svg_s4_hole = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{hole_defs}
  <circle cx="256" cy="256" r="224" fill="#FFFDF9"/><circle cx="256" cy="256" r="206" fill="none" stroke="#FF4D94" stroke-width="16"/><circle cx="256" cy="256" r="190" fill="none" stroke="#FACC15" stroke-width="16"/><circle cx="256" cy="256" r="174" fill="none" stroke="#34D399" stroke-width="16"/><circle cx="256" cy="256" r="158" fill="none" stroke="#38BDF8" stroke-width="16"/>
  <g transform="translate(256 256) scale(0.74) translate(-256 -256)"><use href="#hole_core"/>
    <circle cx="196" cy="236" r="32" fill="#FFF"/><circle cx="316" cy="236" r="32" fill="#FFF"/><circle cx="202" cy="238" r="17" fill="#1E0636"/><circle cx="322" cy="238" r="17" fill="#1E0636"/>
  </g>
</svg>'''

svg_s5_hole = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{hole_defs}
  <g fill="#FFFFFF"><circle cx="256" cy="86" r="64"/><circle cx="376" cy="136" r="64"/><circle cx="426" cy="256" r="64"/><circle cx="376" cy="376" r="64"/><circle cx="256" cy="426" r="64"/><circle cx="136" cy="376" r="64"/><circle cx="86" cy="256" r="64"/><circle cx="136" cy="136" r="64"/></g>
  <g fill="#FF9EC7"><circle cx="256" cy="96" r="46"/><circle cx="426" cy="256" r="46"/><circle cx="256" cy="416" r="46"/><circle cx="86" cy="256" r="46"/></g>
  <g fill="#93C5FD"><circle cx="372" cy="140" r="46"/><circle cx="372" cy="372" r="46"/><circle cx="140" cy="372" r="46"/><circle cx="140" cy="140" r="46"/></g>
  <g transform="translate(256 256) scale(0.74) translate(-256 -256)"><use href="#hole_core"/>
    <circle cx="196" cy="236" r="32" fill="#FFF"/><circle cx="316" cy="236" r="32" fill="#FFF"/><circle cx="202" cy="238" r="17" fill="#1E0636"/><circle cx="322" cy="238" r="17" fill="#1E0636"/>
  </g>
</svg>'''

for si, s_svg in enumerate([svg_s0, svg_s1, svg_s2, svg_s3, svg_s4_hole, svg_s5_hole]):
    cairosvg.svg2png(bytestring=s_svg.encode(), write_to=f"app/src/main/res/drawable/shop_skin_{si}.png", output_width=512, output_height=512)

svg_hole_worried = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512">{hole_defs}
  <g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#hole_core"/></g><use href="#hole_core"/>
  <circle cx="182" cy="252" r="34" fill="#FFFFFF" stroke="#1E0636" stroke-width="8"/><circle cx="294" cy="252" r="34" fill="#FFFFFF" stroke="#1E0636" stroke-width="8"/>
  <circle cx="170" cy="254" r="17" fill="#1E0636"/><circle cx="282" cy="254" r="17" fill="#1E0636"/>
  <line x1="146" y1="214" x2="202" y2="200" stroke="#F472B6" stroke-width="12" stroke-linecap="round"/><line x1="274" y1="200" x2="330" y2="214" stroke="#F472B6" stroke-width="12" stroke-linecap="round"/>
  <ellipse cx="236" cy="316" rx="32" ry="22" fill="#FF3D85" stroke="#FFFFFF" stroke-width="6"/>
  <path d="M374 176 Q396 218 374 234 Q352 218 374 176 Z" fill="#38BDF8" stroke="#FFFFFF" stroke-width="6"/>
  <g stroke="#FF2E7E" stroke-width="12" stroke-linecap="round" fill="none"><path d="M312 126 Q332 146 312 166"/><path d="M358 126 Q338 146 358 166"/><path d="M316 122 Q335 140 354 122"/><path d="M316 170 Q335 152 354 170"/></g>
</svg>'''
cairosvg.svg2png(bytestring=svg_hole_worried.encode(), write_to="app/src/main/res/drawable/cut_hole_worried.png", output_width=512, output_height=512)

for r_idx, (p_ang1, p_ang2) in enumerate([(-34, 32), (28, -30)]):
    svg_pup_angry = f'''<svg xmlns="{ns_svg}" width="512" height="512" viewBox="0 0 512 512"><defs><g id="prunA_{r_idx}">
      <circle cx="104" cy="296" r="34" fill="#FFF8F0" stroke="#3D1A0A" stroke-width="12"/>
      <rect x="115" y="334" width="76" height="36" rx="18" transform="rotate({p_ang1} 150 350)" fill="#F5D0A9" stroke="#3D1A0A" stroke-width="12"/>
      <rect x="295" y="328" width="84" height="36" rx="18" transform="rotate({p_ang2} 325 344)" fill="#FFFDF9" stroke="#3D1A0A" stroke-width="12"/>
      <ellipse cx="232" cy="308" rx="108" ry="64" fill="#FFFDF9" stroke="#3D1A0A" stroke-width="13"/>
      <circle cx="322" cy="206" r="96" fill="#FFFDF9" stroke="#3D1A0A" stroke-width="13"/>
      <ellipse cx="236" cy="196" rx="64" ry="32" transform="rotate(-22 236 196)" fill="#A47148" stroke="#3D1A0A" stroke-width="12"/>
      <polygon points="274,118 266,64 300,94 324,52 348,94 382,64 372,118" fill="#FACC15" stroke="#3D1A0A" stroke-width="11" stroke-linejoin="round"/>
    </g></defs><g stroke="#FFFFFF" stroke-width="34" stroke-linejoin="round"><use href="#prunA_{r_idx}"/></g><use href="#prunA_{r_idx}"/>
    <circle cx="352" cy="198" r="19" fill="#3D1A0A"/><line x1="326" y1="166" x2="378" y2="184" stroke="#3D1A0A" stroke-width="13" stroke-linecap="round"/>
    <ellipse cx="412" cy="208" rx="14" ry="10" fill="#3D1A0A"/><ellipse cx="384" cy="244" rx="22" ry="18" fill="#FF2E63" stroke="#3D1A0A" stroke-width="8"/></svg>'''
    cairosvg.svg2png(bytestring=svg_pup_angry.encode(), write_to=f"app/src/main/res/drawable/cut_pup_run{r_idx + 1}.png", output_width=512, output_height=512)

SR = 44100
def save_wav(fname, sig, rev_mix=0.18, vol=0.85):
    sig = np.asarray(sig, dtype=np.float32)
    if rev_mix > 0.0:
        wet = np.zeros_like(sig)
        for d_ms, g in [(37, 0.45), (67, 0.32), (103, 0.22), (149, 0.14)]:
            sh = int(SR * d_ms / 1000)
            if sh < len(sig): wet[sh:] += sig[:-sh] * g
        sig = sig * (1.0 - rev_mix) + wet * rev_mix
    mx = np.max(np.abs(sig))
    if mx > 1e-6: sig = (sig / mx) * vol
    pcm = np.int16(np.clip(sig, -1.0, 1.0) * 32767)
    with wave.open(f"app/src/main/res/raw/{fname}.wav", "wb") as wf_out:
        wf_out.setnchannels(1); wf_out.setsampwidth(2); wf_out.setframerate(SR)
        wf_out.writeframes(pcm.tobytes())

def marimba_note(freq, dur, amp=0.65):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-t * 6.5) * (1.0 - np.exp(-t * 280.0))
    return (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-t * 18.0)) * env * amp

def pizz_note(freq, dur, amp=0.45):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * 5.0) * amp

bgm_m = np.zeros(int(SR * 8.0))
for f, st, d in [(523.25,0.0,0.45),(659.25,0.5,0.45),(783.99,1.0,0.45),(1046.5,1.5,0.65),(987.77,2.25,0.4),(783.99,2.75,0.45),(659.25,3.25,0.65),(587.33,4.0,0.45),(698.46,4.5,0.45),(880.0,5.0,0.45),(1174.66,5.5,0.65),(1046.5,6.25,0.4),(880.0,6.75,0.45),(783.99,7.25,0.7)]:
    s_i = int(st * SR); n_s = marimba_note(f, d + 0.25, 0.55); bgm_m[s_i:s_i+len(n_s)] += n_s[:len(bgm_m)-s_i]
for b in range(16):
    bf = [130.81, 196.0, 146.83, 196.0, 174.61, 220.0, 196.0, 246.94][b % 8]
    s_i = int(b * 0.5 * SR); p_s = pizz_note(bf, 0.48, 0.42); bgm_m[s_i:s_i+len(p_s)] += p_s[:len(bgm_m)-s_i]
save_wav("bgm_menu", bgm_m, rev_mix=0.22, vol=0.68)

bgm_g = np.zeros(int(SR * 6.4))
for f, st, d in [(659.25,0.0,0.35),(783.99,0.4,0.35),(880.0,0.8,0.35),(1046.5,1.2,0.5),(880.0,1.8,0.35),(783.99,2.2,0.35),(659.25,2.6,0.5),(587.33,3.2,0.35),(698.46,3.6,0.35),(880.0,4.0,0.35),(987.77,4.4,0.5),(880.0,5.0,0.35),(698.46,5.4,0.35),(783.99,5.8,0.55)]:
    s_i = int(st * SR); n_s = marimba_note(f, d + 0.2, 0.52); bgm_g[s_i:s_i+len(n_s)] += n_s[:len(bgm_g)-s_i]
save_wav("bgm_game", bgm_g, rev_mix=0.18, vol=0.62)

t_e = np.linspace(0, 0.22, int(SR * 0.22), endpoint=False); f_e = 480.0 * (1.85 ** (t_e / 0.22))
save_wav("sfx_eat", (np.sin(2 * np.pi * np.cumsum(f_e) / SR) * np.exp(-t_e * 14.0) * 0.65) + marimba_note(1046.5, 0.22, 0.45), rev_mix=0.15, vol=0.88)

t_p = np.linspace(0, 0.18, int(SR * 0.18), endpoint=False); f_p = 320.0 * (0.45 ** (t_p / 0.18))
save_wav("sfx_place", np.sin(2 * np.pi * np.cumsum(f_p) / SR) * np.exp(-t_p * 22.0) * 0.7 + marimba_note(783.99, 0.18, 0.4), rev_mix=0.14, vol=0.88)

sfx_c = np.zeros(int(SR * 0.65))
for idx_c, fc in enumerate([523.25, 659.25, 783.99, 1046.5, 1318.51]):
    si = int(idx_c * 0.065 * SR); ns = marimba_note(fc, 0.32, 0.55); sfx_c[si:si+len(ns)] += ns[:len(sfx_c)-si]
save_wav("sfx_clear", sfx_c, rev_mix=0.22, vol=0.90)

shift = 2.0 ** (5.0 / 12.0); tb = np.linspace(0, 0.42, int(SR * 0.42), endpoint=False); bark_sig = np.zeros_like(tb)
t1 = tb[tb < 0.14]; f1 = (540.0 * shift) + (260.0 * shift) * np.sin(np.pi * t1 / 0.14); ph1 = 2 * np.pi * np.cumsum(f1) / SR
bark_sig[:len(t1)] += (np.sin(ph1) + 0.45 * np.sin(2 * ph1)) * np.sin(np.pi * t1 / 0.14) * np.exp(-t1 * 8.5) * 0.85
for j_off, j_amp in [(0.06, 0.45), (0.14, 0.38), (0.23, 0.25)]:
    mask_j = tb >= j_off; tj = tb[mask_j] - j_off
    bark_sig[mask_j] += (np.sin(2 * np.pi * 2480.0 * shift * tj) + 0.65 * np.sin(2 * np.pi * 3720.0 * shift * tj)) * np.exp(-tj * 24.0) * j_amp
save_wav("sfx_bark", bark_sig, rev_mix=0.10, vol=0.90)

t_emp = np.linspace(0, 0.36, int(SR * 0.36), endpoint=False); f_emp = 420.0 * (0.14 ** (t_emp / 0.36))
emp_wave = np.sin(2 * np.pi * np.cumsum(f_emp) / SR) * np.exp(-t_emp * 9.5) * 0.65
crackle = np.random.default_rng(42).standard_normal(len(t_emp)) * np.exp(-t_emp * 14.0)
bursts = np.zeros_like(t_emp)
for b_off in [0.01, 0.06, 0.12, 0.19, 0.27]:
    bursts[(t_emp >= b_off) & (t_emp < b_off + 0.028)] = 1.0
save_wav("sfx_emp_spark", emp_wave + crackle * bursts * 0.85, rev_mix=0.22, vol=0.92)
open("app/src/main/java/com/sweet/blockhole/SoundEngine.kt", "w").write("""package com.sweet.blockhole
import android.content.Context
import android.media.AudioAttributes
import android.media.MediaPlayer
import android.media.SoundPool

class SoundEngine(private val ctx: Context? = null) {
    companion object { var appCtx: Context? = null }
    private val context: Context get() = ctx ?: appCtx!!
    var bgmMode = 0
    var muted = false
        set(value) { field = value; if (value) stopBgm() else startBgm() }
    private val attrs = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()
    private val sp by lazy { SoundPool.Builder().setMaxStreams(8).setAudioAttributes(attrs).build() }
    private val idEat by lazy { sp.load(context, R.raw.sfx_eat, 1) }
    private val idPlace by lazy { sp.load(context, R.raw.sfx_place, 1) }
    private val idClear by lazy { sp.load(context, R.raw.sfx_clear, 1) }
    private val idBark by lazy { sp.load(context, R.raw.sfx_bark, 1) }
    private val idEmp by lazy { sp.load(context, R.raw.sfx_emp_spark, 1) }
    private var mpBgm: MediaPlayer? = null
    private var curResId = 0

    fun isMuted(): Boolean = muted
    fun startBgm() {
        if (muted) return
        val targetRes = if (bgmMode == 0) R.raw.bgm_menu else R.raw.bgm_game
        if (mpBgm != null && curResId == targetRes) {
            try { if (mpBgm?.isPlaying == false) mpBgm?.start() } catch (_: Exception) {}
            return
        }
        try {
            mpBgm?.stop(); mpBgm?.release()
            mpBgm = MediaPlayer.create(context, targetRes)
            mpBgm?.isLooping = true
            mpBgm?.setVolume(0.55f, 0.55f)
            mpBgm?.start()
            curResId = targetRes
        } catch (_: Exception) {}
    }
    fun stopBgm() { try { mpBgm?.pause() } catch (_: Exception) {} }
    fun playEat() { if (!muted) sp.play(idEat, 0.90f, 0.90f, 1, 0, 1.0f) }
    fun playComboEat(step: Int) {
        if (!muted) {
            val rate = Math.pow(1.059463, (step % 8).toDouble()).toFloat().coerceIn(0.8f, 1.8f)
            sp.play(idEat, 0.92f, 0.92f, 1, 0, rate)
        }
    }
    fun playPlace() { if (!muted) sp.play(idPlace, 0.90f, 0.90f, 1, 0, 1.0f) }
    fun playClear(lines: Int) { if (!muted) sp.play(idClear, 0.95f, 0.95f, 2, 0, 1.0f) }
    fun playBark() { if (!muted) sp.play(idBark, 0.90f, 0.90f, 2, 0, 1.0f) }
    fun playSingleBark(pitch: Number = 1.0f) { playBark() }
    fun playKiss() { if (!muted) sp.play(idClear, 0.70f, 0.70f, 1, 0, 1.25f) }
    fun playWhimper() { if (!muted) sp.play(idPlace, 0.75f, 0.75f, 1, 0, 0.65f) }
    fun playSparkleCrack() { if (!muted) sp.play(idEmp, 0.92f, 0.92f, 2, 0, 1.0f) }
}
""")

open("app/src/main/java/com/sweet/blockhole/MainActivity.kt", "w").write("""package com.sweet.blockhole
import android.app.AlertDialog
import android.graphics.Color
import android.os.Bundle
import android.view.View
import android.webkit.JavascriptInterface
import android.webkit.WebView
import android.widget.FrameLayout
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {
    private lateinit var soundEngine: SoundEngine
    private lateinit var gameView: GameView
    private lateinit var introWeb: WebView
    override fun onCreate(savedInstanceState: Bundle?) {
        SoundEngine.appCtx = applicationContext
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.BLACK
        window.navigationBarColor = Color.BLACK
        window.decorView.systemUiVisibility = (View.SYSTEM_UI_FLAG_FULLSCREEN or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY)
        soundEngine = SoundEngine(this)
        gameView = GameView(this, soundEngine)
        val root = FrameLayout(this)
        root.addView(gameView)
        introWeb = WebView(this).apply {
            setBackgroundColor(Color.BLACK)
            settings.javaScriptEnabled = true
            settings.mediaPlaybackRequiresUserGesture = false
            addJavascriptInterface(object {
                @JavascriptInterface fun spark() { soundEngine.playSparkleCrack() }
                @JavascriptInterface fun startMenuMusic() { soundEngine.bgmMode = 0; soundEngine.startBgm() }
                @JavascriptInterface fun bark() { soundEngine.playBark() }
                @JavascriptInterface fun showTitle() {
                    runOnUiThread { introWeb.stopLoading(); introWeb.loadUrl("about:blank"); introWeb.visibility = View.GONE }
                }
                @JavascriptInterface fun playGame(langIdx: Int) {
                    runOnUiThread { introWeb.stopLoading(); introWeb.loadUrl("about:blank"); introWeb.visibility = View.GONE; gameView.launchFromIntro(langIdx) }
                }
            }, "AndroidBridge")
            loadUrl("file:///android_asset/intro.html")
        }
        root.addView(introWeb)
        setContentView(root)
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                when (gameView.screenState) {
                    1, 2, 3 -> {
                        gameView.pauseDialogOpen = true
                        val isEs = (gameView.lang == 1)
                        AlertDialog.Builder(this@MainActivity)
                            .setTitle("🐾 Sweet Block Hole")
                            .setMessage(if (isEs) "¿Quieres volver al inicio?" else "Return to Home Screen?")
                            .setCancelable(false)
                            .setPositiveButton(if (isEs) "Sí" else "Yes") { _, _ ->
                                gameView.pauseDialogOpen = false; gameView.screenState = 0
                                soundEngine.bgmMode = 0; soundEngine.startBgm(); gameView.invalidate()
                            }
                            .setNegativeButton("No") { d, _ -> gameView.pauseDialogOpen = false; d.dismiss() }
                            .show()
                    }
                    4, 6 -> { gameView.screenState = 0; soundEngine.bgmMode = 0; soundEngine.startBgm(); gameView.invalidate() }
                    5 -> { gameView.screenState = 4; gameView.invalidate() }
                    else -> { isEnabled = false; onBackPressedDispatcher.onBackPressed() }
                }
            }
        })
    }
    override fun onPause() { super.onPause(); soundEngine.stopBgm() }
    override fun onResume() { super.onResume(); if (gameView.screenState == 1) soundEngine.startBgm() }
}
""")

open("app/src/main/assets/intro.html", "w").write("""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><style>*{margin:0;padding:0;user-select:none}html,body{width:100%;height:100%;overflow:hidden;background:#000}#splash{position:fixed;inset:0;background:#000;display:flex;flex-direction:column;align-items:center;justify-content:center;transition:opacity .7s}.brand{font-family:system-ui,sans-serif;font-weight:800;font-size:38px;color:#00F0FF;text-shadow:0 0 14px rgba(0,240,255,.9),0 0 28px rgba(56,189,248,.55);margin-top:14px}.loading{position:absolute;bottom:14%;color:#fff;font-family:monospace;font-size:18px;letter-spacing:3px;animation:blink 1.1s infinite}@keyframes blink{0%,100%{opacity:.25}50%{opacity:1}}@keyframes empPulse{0%{r:22;opacity:.85;stroke-width:2.5}100%{r:56;opacity:0;stroke-width:.4}}@keyframes boltFlash{0%,100%{opacity:.88}50%{opacity:1}}@keyframes sparkPop{0%,100%{transform:scale(.4);opacity:.15}50%{transform:scale(1.3);opacity:1}}.emp-ring{animation:empPulse 1.6s cubic-bezier(.16,1,.3,1) infinite}.emp-ring2{animation:empPulse 1.6s cubic-bezier(.16,1,.3,1) .8s infinite}.bolt-svg{animation:boltFlash 1.1s ease-in-out infinite}.spk{transform-box:fill-box;transform-origin:center;animation:sparkPop .65s ease-in-out infinite}</style></head><body><div id="splash"><svg width="72" height="72" viewBox="0 0 120 120" style="overflow:visible"><defs><filter id="neonGlow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.6" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter><linearGradient id="boltGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#FFFFFF"/><stop offset="50%" stop-color="#7DD3FC"/><stop offset="100%" stop-color="#00F0FF"/></linearGradient></defs><circle class="emp-ring" cx="60" cy="60" r="24" fill="none" stroke="#00F0FF"/><circle class="emp-ring2" cx="60" cy="60" r="24" fill="none" stroke="#7DD3FC"/><g filter="url(#neonGlow)" stroke="#00F0FF" fill="none"><circle cx="60" cy="60" r="46" stroke-width="2.6"/><circle cx="60" cy="60" r="40" stroke-width="1.2" opacity=".75"/><path d="M56 32 C42 30,33 38,34 48 C28 53,29 64,35 69 C33 78,42 87,56 86 Z" stroke-width="2.2"/><path d="M64 32 C78 30,87 38,86 48 C92 53,91 64,85 69 C87 78,78 87,64 86 Z" stroke-width="2.2"/><path d="M40 46 Q47 49 52 45 M38 60 Q46 57 53 61 M42 73 Q48 70 53 74" stroke-width="1.5" opacity=".85"/><path d="M80 46 Q73 49 68 45 M82 60 Q74 57 67 61 M78 73 Q72 70 67 74" stroke-width="1.5" opacity=".85"/><circle cx="40" cy="46" r="2" fill="#FFFFFF"/><circle cx="38" cy="60" r="2" fill="#FFFFFF"/><circle cx="42" cy="73" r="2" fill="#FFFFFF"/><circle cx="80" cy="46" r="2" fill="#FFFFFF"/><circle cx="82" cy="60" r="2" fill="#FFFFFF"/><circle cx="78" cy="73" r="2" fill="#FFFFFF"/><polygon class="bolt-svg" points="66,7 49,61 61,61 54,113 71,57 59,57" fill="url(#boltGrad)" stroke="#FFFFFF" stroke-width=".8"/><g fill="#FFFFFF" stroke="none"><polygon class="spk" style="animation-delay:0s" points="41,22 43,26 47,28 43,30 41,34 39,30 35,28 39,26"/><polygon class="spk" style="animation-delay:.22s" points="81,26 83,30 87,32 83,34 81,38 79,34 75,32 79,30"/><polygon class="spk" style="animation-delay:.44s" points="36,86 38,89 41,91 38,93 36,96 34,93 31,91 34,89"/><polygon class="spk" style="animation-delay:.15s" points="83,84 85,87 88,89 85,91 83,94 81,91 78,89 81,87"/></g></g></svg><div class="brand">FranSoft</div><div class="loading">loading</div></div><div id="blackout"></div><script>let spInt=setInterval(()=>{if(window.AndroidBridge)AndroidBridge.spark();},420);setTimeout(()=>{clearInterval(spInt);document.getElementById('splash').style.opacity='0';},4800);setTimeout(()=>{document.getElementById('splash').style.display='none';if(window.AndroidBridge)AndroidBridge.startMenuMusic();if(window.AndroidBridge&&AndroidBridge.showTitle)AndroidBridge.showTitle();},5600);</script></body></html>""")

props_all = """private var animTime = 0f
    private var playedCry = false
    var pauseDialogOpen = false
    private var tutDone = false
    private var showHowToPlay = false
    private var bestScore = 0
    private var sweetCoins = 0
    private var isNewBest = false
    private var eatNoteStep = 0
    private var feverTimer = 0f
    private var streakWindow = 0f
    private var comboBannerText = ""
    private var comboBannerTimer = 0f
    private var dogSkin = 0
    private var holeSkin = 0
    private var unlockedMask = 0
    private val bmpPupHappy by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.pup_happy) }
    private val bmpPupCry by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.pup_cry) }
    private val bmpHoleIdle by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.hole_idle) }
    private val bmpPalaceBg by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.start_palace_bg) }
    private val bmpHoleWorried by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cut_hole_worried) }
    private val bmpPupRun1 by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cut_pup_run1) }
    private val bmpPupRun2 by lazy { android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cut_pup_run2) }
    private val bmpCakes by lazy { arrayOf(android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_0), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_1), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_2), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_3), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_4), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.cake_5)) }
    private val bmpShopSkins by lazy { arrayOf(android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_0), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_1), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_2), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_3), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_4), android.graphics.BitmapFactory.decodeResource(resources, R.drawable.shop_skin_5)) }"""

gv = gv.replace("private var animTime = 0f", props_all)
gv = gv.replace("init {", 'init { SoundEngine.appCtx = context.applicationContext; try { val sp = context.getSharedPreferences("sbh_save", android.content.Context.MODE_PRIVATE); bestScore = sp.getInt("best", 0); sweetCoins = sp.getInt("coins", 0); dogSkin = sp.getInt("dskin", 0); holeSkin = sp.getInt("hskin", 0); unlockedMask = sp.getInt("umask", 0); tutDone = sp.getBoolean("tut_done", false) } catch (_: Exception) {}; ')
gv = gv.replace("if (screenState != 1) return", "if (screenState != 1 || pauseDialogOpen) return")

for fn_name, bmp_code in [
    ("fun drawAnimePuppy(", "val curPupBmp = if (screenState == 3) bmpPupCry else if (dogSkin in 1..3) bmpShopSkins[dogSkin - 1] else bmpPupHappy; if (curPupBmp != null) { paint.alpha = 255; val r = size * 1.18f; canvas.drawBitmap(curPupBmp, null, RectF(x - r, y - r, x + r, y + r), paint); return }; "),
    ("fun drawAnimeBlackHole(", "val curHoleBmp = if (holeSkin in 1..3) bmpShopSkins[holeSkin + 2] else bmpHoleIdle; if (curHoleBmp != null) { paint.alpha = 255; paint.style = Paint.Style.FILL; paint.color = Color.BLACK; canvas.drawCircle(x, y, r * 0.92f, paint); val hr = r * 1.32f; canvas.drawBitmap(curHoleBmp, null, RectF(x - hr, y - hr, x + hr, y + hr), paint); return }; "),
    ("fun drawKawaiiCake(", "val bCk = bmpCakes.getOrNull(flavor.ordinal % bmpCakes.size); if (bCk != null) { paint.alpha = 255; val rr = r * 1.24f; canvas.drawBitmap(bCk, null, RectF(x - rr, y - rr, x + rr, y + rr), paint); return }; ")
]:
    p_fn = gv.find(fn_name)
    if p_fn != -1:
        b_fn = gv.find("{", p_fn)
        gv = gv[:b_fn+1] + "\n        " + bmp_code + gv[b_fn+1:]

p_sp = gv.find("drawSparkles(canvas)")
if p_sp != -1:
    extra_3d_tut = """if (screenState == 1 && zoom3D >= 0.25f) {
        val hx3 = width * 0.5f + (holeX - camOffX) * width * 0.68f
        val hy3 = height * 0.52f + (holeY - camOffY) * height * 0.36f
        val hr3 = (holeRadius * width * 0.72f).coerceIn(58f, 165f)
        canvas.save(); canvas.translate(hx3, hy3); canvas.scale(1.18f, 0.74f)
        drawAnimeBlackHole(canvas, 0f, 0f, hr3)
        canvas.restore()
    }
"""
    gv = gv[:p_sp] + extra_3d_tut + gv[p_sp:]

open(gv_p, "w").write(gv)
print("PATCH_COMPLETED_OK")

