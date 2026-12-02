# ═══════════════════════════════════════════════════════════════════════════════
#  Générateur de config/charybdis.keymap
#
#  Lancement (depuis la racine du dépôt) :
#      python tools/gen_keymap.py > config/charybdis.keymap   (Git Bash / Linux)
#      python tools/gen_keymap.py config/charybdis.keymap     (tout shell ; à préférer
#                                                              sous PowerShell)
#
#  RÈGLE : on modifie CE script, puis on régénère. On ne modifie JAMAIS
#  config/charybdis.keymap à la main : les changements seraient écrasés.
#
#  Le script vérifie que chaque layer a 56 bindings ; sortie en UTF-8, fins de ligne LF.
# ═══════════════════════════════════════════════════════════════════════════════
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else None
T, N = "&trans", "&none"
def kp(*xs): return ["&kp " + x for x in xs]

LEFT = [*range(0, 6), *range(12, 18), *range(24, 30), *range(36, 42), 48, 49, 50, 53, 54]
RIGHT = [*range(6, 12), *range(18, 24), *range(30, 36), *range(42, 48), 51, 52, 55]
THUMBS = list(range(48, 56))
THUMBS_WIN = [p for p in THUMBS if p not in (50, 51)]  # sans Entrée ni Espace
assert sorted(LEFT + RIGHT) == list(range(56))

# ── accents plug and play ──────────────────────────────────────────────────
# Windows : code Alt décimal (Verr Num actif) ; Linux : Ctrl+Shift+U + hexa + SPACE
# name, label, Windows min/maj, Linux min/maj
ACCENTS = [
    ("eac", "é", "0233", "0201", "e9", "c9"), ("egr", "è", "0232", "0200", "e8", "c8"),
    ("eci", "ê", "0234", "0202", "ea", "ca"), ("etr", "ë", "0235", "0203", "eb", "cb"),
    ("agr", "à", "0224", "0192", "e0", "c0"), ("aci", "â", "0226", "0194", "e2", "c2"),
    ("cce", "ç", "0231", "0199", "e7", "c7"), ("ugr", "ù", "0249", "0217", "f9", "d9"),
    ("uci", "û", "0251", "0219", "fb", "db"), ("utr", "ü", "0252", "0220", "fc", "dc"),
    ("ici", "î", "0238", "0206", "ee", "ce"), ("itr", "ï", "0239", "0207", "ef", "cf"),
    ("oci", "ô", "0244", "0212", "f4", "d4"), ("oe", "œ", "0156", "0140", "153", "152"),
]
# Sans majuscule (macro seule) : name, label, Windows, Linux
ACC_SINGLE = [
    ("laquo", "«", "0171", "ab"), ("raquo", "»", "0187", "bb"), ("euro", "€", "0128", "20ac"),
    ("mdash", "—", "0151", "2014"), ("ellip", "…", "0133", "2026"),
]
OSES = [("w", "Windows"), ("l", "Linux")]
CODE = [
    ("op_arrow", ["EQUAL", "GREATER_THAN"], "=>"),
    ("op_neq", ["EXCL", "EQUAL"], "!="),
    ("op_and", ["AMPS", "AMPS"], "&&"),
    ("op_or", ["PIPE", "PIPE"], "||"),
]

LABELS = {}
for o, _ in OSES:
    for n, lab, *_ in ACCENTS + ACC_SINGLE: LABELS[f"&{o}_{n}"] = lab
for n, _, lab in CODE: LABELS["&" + n] = lab

def macro(name, seq, comment, ms=10):
    keys = " ".join("&kp " + k for k in seq)
    return f"""        // {comment}
        {name}: {name} {{
            compatible = "zmk,behavior-macro";
            #binding-cells = <0>;
            wait-ms = <{ms}>;
            tap-ms = <{ms}>;
            bindings = <&macro_tap {keys}>;
        }};
"""

def win_macro(name, code, comment):
    assert len(code) == 4 and code.isdigit(), code
    keys = " ".join(f"&kp KP_N{d}" for d in code)
    return f"""        // {comment}
        {name}: {name} {{
            compatible = "zmk,behavior-macro";
            #binding-cells = <0>;
            wait-ms = <20>;
            tap-ms = <20>;
            bindings =
                <&macro_press &kp LALT>,
                <&macro_tap {keys}>,
                <&macro_release &kp LALT>;
        }};
"""

def lnx_macro(name, hexa, comment):
    keys = " ".join("&kp " + (f"N{c}" if c.isdigit() else c.upper()) for c in hexa)
    return f"""        // {comment}
        {name}: {name} {{
            compatible = "zmk,behavior-macro";
            #binding-cells = <0>;
            wait-ms = <20>;
            tap-ms = <20>;
            bindings =
                <&macro_tap &kp LC(LS(U))>,
                <&macro_tap {keys}>,
                <&macro_tap &kp SPACE>;
        }};
"""

def os_macro(o, name, code, comment):
    return (win_macro if o == "w" else lnx_macro)(name, code, comment)

def morph(name, lo, up, comment=None):
    head = f"        // {comment}\n" if comment else ""
    return head + f"""        {name}: {name} {{
            compatible = "zmk,behavior-mod-morph";
            #binding-cells = <0>;
            bindings = <{lo}>, <{up}>;
            mods = <(MOD_LSFT|MOD_RSFT)>;
        }};
"""

def positions(ps):
    rows, cur = [], []
    for p in ps:
        cur.append(f"{p:<2}")
    # group by 6 for readability
    for i in range(0, len(cur), 6):
        rows.append(("                " + " ".join(cur[i:i + 6])).rstrip())
    return "\n".join(rows)

# ── layers ─────────────────────────────────────────────────────────────────
def mk(name, disp, doc, r0, r1, r2, r3, th):
    rows = [r0, r1, r2, r3]
    for r in rows: assert len(r) == 12, (name, r)
    assert len(th) == 8, (name, th)
    return dict(name=name, disp=disp, doc=doc, rows=rows, th=th)

L = []
L.append(mk("base", "Base", "0 BASE - QWERTY + home row mods (A/S/D/F = GUI/ALT/CTRL/SHIFT, J/K/L/; = SHIFT/CTRL/ALT/GUI)",
    kp("ESC", "N1", "N2", "N3", "N4", "N5", "N6", "N7", "N8", "N9", "N0", "DEL"),
    kp("TAB", "Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", "MINUS"),
    ["&kp LCTRL", "&hml_win LGUI A", "&hml LALT S", "&hml LCTRL D", "&hml LSHIFT F", "&kp G",
     "&kp H", "&hmr RSHIFT J", "&hmr RCTRL K", "&hmr LALT L", "&hmr_win RGUI SEMI", "&kp SQT"],
    kp("LSHIFT", "Z", "X", "C", "V", "B", "N", "M", "COMMA", "DOT", "SLASH", "BSLH"),
    ["&tog SOURIS", "&kp BSPC", "&kp ENTER", "&kp SPACE", "&mo ACC",
     "&kp TAB", "&mo SYM", "&navdev NAV DEV"]))

L.append(mk("souris", "Souris", "1 SOURIS - toggle ; main droite transparente",
    ["&tog SOURIS", "&ls_mclk", N, N, N, N] + [T] * 6,
    [T, T, "&mkp MB4", "&mkp MB5", "&tog SCROLL", "&tog SNIP"] + [T] * 6,
    [T, "&kp LSHIFT", "&mkp MCLK", "&mkp RCLK", "&mkp LCLK", "&drag_on"] + [T] * 6,
    [T, "&kp LC(Z)", "&kp LC(X)", "&kp LC(C)", "&kp LC(V)", "&kp LC(Y)"] + [T] * 6,
    ["&tog SOURIS", "&mo SCROLL", "&mkp LCLK", T, T, "&mo SNIP", "&mkp RCLK", T]))

def acc_layer(o, name, disp, doc):
    a = lambda n: f"&{o}_{n}"
    return mk(name, disp, doc,
        [T] * 12,
        [T, a("etr"), a("eci"), a("eac"), a("egr"), T, T, a("ugr"), a("ici"), a("oci"), a("oe"), a("mdash")],
        [T, a("agr"), a("aci"), a("laquo"), a("raquo"), T, T, a("uci"), a("itr"), a("utr"), T, T],
        [T, T, T, a("cce"), a("euro"), T, T, T, T, a("ellip"), T, T],
        [T, T, T, T, T, T, "&kp LSHIFT", T])

L.append(acc_layer("w", "acc", "Accents", "2 ACC - accents Windows (codes Alt, Verr Num actif) ; Shift au pouce (54) pour les majuscules"))

L.append(mk("sym", "Sym", "3 SYM - maintien du pouce 54 ; symboles par frequence, paires ouvrant/fermant cote a cote a droite",
    [T] * 12,
    [T] + kp("EXCL", "PLUS", "DLLR", "PRCNT", "CARET", "MINUS", "LBKT", "RBKT", "SEMI", "STAR", "HASH"),
    [T] + kp("GRAVE", "TILDE", "SLASH", "BSLH", "PIPE", "EQUAL", "LPAR", "RPAR", "DQT", "UNDER", "COLON"),
    [T, "&op_arrow", "&op_neq", "&op_and", "&op_or"] + kp("QMARK", "AMPS", "LBRC", "RBRC", "LESS_THAN", "GREATER_THAN", "AT"),
    [T] * 8))

L.append(mk("nav", "Nav", "4 NAV - maintien du pouce 55 ; fleches a gauche, raccourcis et mods a droite",
    kp("F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12"),
    [T] + kp("PG_UP", "HOME", "UP", "END", "DEL", "LC(LS(TAB))", "LC(TAB)", "LC(F)", "LC(S)", "LC(W)") + [T],
    # LALT (et non RALT) en 33 : RALT = AltGr sur les dispositions internationales
    [T] + kp("PG_DN", "LEFT", "DOWN", "RIGHT") + [T] + kp("LC(A)", "RSHIFT", "RCTRL", "LALT", "RGUI") + [T],
    [T, "&kp KP_NUM", "&kp LC(LEFT)", T, "&kp LC(RIGHT)", T] + kp("LC(Z)", "LC(X)", "LC(C)", "LC(V)", "LC(Y)") + [T],
    [T] * 8))

L.append(mk("dev", "Dev", "5 DEV - appui court sur 55 (sticky layer, une seule touche) ; un pouce annule",
    [N] + kp("F8", "F10", "F11", "LS(F11)", "LC(BSLH)", "LC(MINUS)", "LC(EQUAL)", "LC(N0)") + [N] * 3,
    [N] + kp("LC(LS(J))", "LC(LS(K))", "LC(LS(E))", "LC(LS(D))", "LC(LS(S))",
             "LA(LEFT)", "LA(RIGHT)", "F5", "LC(F5)", "LC(U)") + [N],
    [N] + kp("LC(LS(P))", "LC(P)", "F12", "LC(LS(C))", "LC(LS(M))",
             "LC(L)", "LC(T)", "LC(LS(T))", "LC(H)", "LC(J)") + [N],
    [N] + kp("LC(LBKT)", "LC(RBKT)", "LC(L)", "LC(LS(DEL))", "LC(LS(N))",
             "LC(LS(P))", "LC(LS(F))", "LC(GRAVE)", "LS(LA(F))", "LC(LS(E))") + [N],
    [N] * 8))

L.append(mk("rgl", "Reglages", "6 RGL - NAV (55) + SYM (54) maintenus ensemble (conditional layer)",
    ["&bootloader"] + [N] * 10 + ["&bootloader"],
    ["&tog LNX", "&bt BT_SEL 0", "&bt BT_SEL 1", "&bt BT_SEL 2", "&bt BT_CLR", "&out OUT_TOG"] + [N] * 6,
    ["&sys_reset"] + kp("C_PREV", "C_PP", "C_NEXT", "C_MUTE") + [N, N] + kp("C_VOL_DN", "C_VOL_UP") + [N, N, "&sys_reset"],
    [N, "&kp CAPS", "&kp KP_NUM"] + [N] * 9,
    [T] * 8))

L.append(mk("scroll", "Scroll", "7 SCROLL - transparent ; le pilote trackball passe en defilement (scroll-layers)",
    [T] * 12, [T] * 12, [T] * 12, [T] * 12, [T] * 8))
L.append(mk("snip", "Snipe", "8 SNIP - transparent ; le pilote trackball passe en mode precis (snipe-layers)",
    [T] * 12, [T] * 12, [T] * 12, [T] * 12, [T] * 8))
L.append(mk("lnx", "Linux", "9 LNX - mode Linux (toggle depuis RGL) ; pouce 52 = ACC_LNX",
    [T] * 12, [T] * 12, [T] * 12, [T] * 12, [T] * 4 + ["&mo ACC_LNX"] + [T] * 3))
L.append(acc_layer("l", "acc_lnx", "Accents Linux", "10 ACC_LNX - accents Linux (Ctrl+Shift+U + hexa) ; Shift au pouce (54) pour les majuscules"))

# Contrôles de position demandés
_rgl = next(l for l in L if l["name"] == "rgl"); _fl = [b for r in _rgl["rows"] for b in r]
assert _fl[12] == "&tog LNX" and _fl[25] == "&kp C_PREV" and _fl[37] == "&kp CAPS" and _fl[38] == "&kp KP_NUM"
_lnx = next(l for l in L if l["name"] == "lnx"); assert _lnx["th"][52 - 48] == "&mo ACC_LNX"
assert L[0]["th"] == ["&tog SOURIS", "&kp BSPC", "&kp ENTER", "&kp SPACE", "&mo ACC",
                      "&kp TAB", "&mo SYM", "&navdev NAV DEV"]

LABELS.update({
    "&trans": "", "&none": "xxx", "&bootloader": "BOOT", "&sys_reset": "RESET",
    "&kp LSHIFT": "SHIFT", "&kp LCTRL": "CTRL", "&kp LGUI": "GUI", "&kp LALT": "ALT",
    "&kp RSHIFT": "SHIFT", "&kp RCTRL": "CTRL", "&kp RGUI": "GUI",
    "&kp SPACE": "SPACE", "&kp ENTER": "ENTER", "&kp BSPC": "BSPC", "&kp GRAVE": "`",
    "&kp BSLH": "\\", "&kp SLASH": "/", "&kp COMMA": ",", "&kp DOT": ".", "&kp SQT": "'",
    "&kp MINUS": "-", "&kp EQUAL": "=", "&kp EXCL": "!", "&kp AT": "@", "&kp HASH": "#",
    "&kp DLLR": "$", "&kp PRCNT": "%", "&kp CARET": "^", "&kp AMPS": "&", "&kp STAR": "*",
    "&kp QMARK": "?", "&kp SEMI": ";", "&kp LESS_THAN": "<", "&kp GREATER_THAN": ">",
    "&kp LBRC": "{", "&kp RBRC": "}", "&kp LBKT": "[", "&kp RBKT": "]", "&kp LPAR": "(",
    "&kp RPAR": ")", "&kp DQT": "\"", "&kp TILDE": "~", "&kp PIPE": "|", "&kp PLUS": "+",
    "&kp COLON": ":", "&kp UNDER": "_", "&hml_win LGUI A": "A/GUI", "&hml LALT S": "S/ALT", "&hml LCTRL D": "D/CTL",
    "&hml LSHIFT F": "F/SFT", "&hmr RSHIFT J": "J/SFT", "&hmr RCTRL K": "K/CTL",
    "&hmr LALT L": "L/ALT", "&hmr_win RGUI SEMI": ";/GUI", "&navdev NAV DEV": "NAV/DEV",
    "&tog SOURIS": "SOURIS", "&mo ACC": "ACC", "&mo SYM": "SYM", "&ls_mclk": "S+MCLK",
    "&mkp MB4": "MB4", "&mkp MB5": "MB5", "&tog SCROLL": "tSCRL", "&tog SNIP": "tSNIP", "&tog LNX": "tLNX", "&kp KP_NUM": "NUMLK",
    "&mo ACC_LNX": "ACC_LNX",
    "&mkp MCLK": "MCLK", "&mkp RCLK": "RCLK", "&mkp LCLK": "LCLK", "&drag_on": "DRAG",
    "&mo SCROLL": "SCROLL", "&mo SNIP": "SNIP", "&kp PG_UP": "PGUP", "&kp PG_DN": "PGDN",
    "&kp C_PREV": "PREV", "&kp C_PP": "PLAY", "&kp C_NEXT": "NEXT", "&kp C_MUTE": "MUTE",
    "&kp C_VOL_DN": "VOL-", "&kp C_VOL_UP": "VOL+", "&bt BT_SEL 0": "BT0",
    "&bt BT_SEL 1": "BT1", "&bt BT_SEL 2": "BT2", "&bt BT_CLR": "BTCLR",
    "&out OUT_TOG": "OUTTOG", "&kp LC(LS(TAB))": "C-S-TAB", "&kp LC(TAB)": "C-TAB",
    "&kp LC(LEFT)": "C-LEFT", "&kp LC(RIGHT)": "C-RIGHT", "&kp LS(F11)": "S-F11",
    "&kp LA(LEFT)": "A-LEFT", "&kp LA(RIGHT)": "A-RIGHT", "&kp LC(LS(DEL))": "C-S-DEL",
    "&kp LS(LA(F))": "S-A-F", "&kp LC(BSLH)": "C-\\", "&kp LC(MINUS)": "C--",
    "&kp LC(EQUAL)": "C-=", "&kp LC(N0)": "C-0", "&kp LC(LBKT)": "C-[", "&kp LC(RBKT)": "C-]",
    "&kp LC(GRAVE)": "C-`",
})

def label(b):
    if b in LABELS: return LABELS[b]
    s = b
    if s.startswith("&kp "): s = s[4:]
    s = s.replace("LC(LS(", "C-S-").replace("LC(", "C-").replace("LS(", "S-").replace(")", "")
    if len(s) == 2 and s[0] == "N" and s[1].isdigit(): s = s[1]
    return s[:7]

W = 7
def cells(bs): return "|".join(f"{label(b):^{W}}" for b in bs)
SEP = "+" + "+".join(["-" * W] * 6) + "+"

def thumb_rows(th, blank):
    # 48 49 50 sous col 3-5 | 51 52 sous col 6-7 ; 53 54 sous col 4-5 | 55 sous col 6
    r1 = [blank] * 3 + th[0:3] + th[3:5] + [blank] * 4
    r2 = [blank] * 4 + th[5:7] + th[7:8] + [blank] * 5
    return r1, r2

def ascii_layer(l):
    out = [f"// {SEP}   {SEP}"]
    for r in l["rows"]:
        out.append(f"// |{cells(r[:6])}|   |{cells(r[6:])}|")
        out.append(f"// {SEP}   {SEP}")
    th = l["th"]
    pad = lambda n: " " * (n * (W + 1))
    out.append(f"// {pad(3)}|{cells(th[0:3])}|   |{cells(th[3:5])}|")
    out.append(f"// {pad(4)}|{cells(th[5:7])}|   |{cells(th[7:8])}|")
    return "\n".join(out)

def bindings_block(l):
    allb = [b for r in l["rows"] for b in r] + l["th"]
    assert len(allb) == 56
    t1, t2 = thumb_rows(l["th"], "")
    grid = l["rows"] + [t1, t2]
    widths = [max(len(r[c]) for r in grid) for c in range(12)]
    lines = []
    for r in grid:
        left = "  ".join(f"{b:<{widths[c]}}" for c, b in enumerate(r[:6]))
        right = "  ".join(f"{b:<{widths[c + 6]}}" for c, b in enumerate(r[6:]))
        lines.append(f"{left}    {right}".rstrip())
    return "\n".join(lines)

# ── combos (BASE uniquement) ───────────────────────────────────────────────
# name, touches, positions, binding, action
COMBOS = [
    ("combo_undo", "Z+X", (37, 38), "&kp LC(Z)", "annuler"),
    ("combo_copy", "X+C", (38, 39), "&kp LC(C)", "copier"),
    ("combo_paste", "C+V", (39, 40), "&kp LC(V)", "coller"),
    ("combo_select_all", "V+B", (40, 41), "&kp LC(A)", "tout selectionner"),
]
_base = [b for r in L[0]["rows"] for b in r]
for _, keys, pos, *_r in COMBOS:
    assert [_base[p] for p in pos] == kp(*keys.split("+")), keys

def combo(name, keys, pos, binding, action):
    return f"""        // {keys} : {action}
        {name} {{
            timeout-ms = <40>;
            require-prior-idle-ms = <150>;
            key-positions = <{' '.join(map(str, pos))}>;
            bindings = <{binding}>;
            layers = <BASE>;
        }};
"""
combos_txt = "\n".join(combo(*c) for c in COMBOS)
combos_head = "\n".join(f"//    {k} ({p[0]} {p[1]}) : {b[4:].replace('LC(', 'Ctrl+').rstrip(')')} ({a})"
                        for _, k, p, b, a in COMBOS)

# ── assemble ───────────────────────────────────────────────────────────────
behav = {}
for o, osname in OSES:
    out = []
    for n, lab, wlo, wup, llo, lup in ACCENTS:
        lo, up = (wlo, wup) if o == "w" else (llo, lup)
        out.append(os_macro(o, f"{o}_{n}_lo", lo, f"{lab} minuscule ({osname}) : {lo}"))
        out.append(os_macro(o, f"{o}_{n}_up", up, f"{lab} majuscule ({osname}) : {up}"))
        out.append(morph(f"{o}_{n}", f"&{o}_{n}_lo", f"&{o}_{n}_up"))
    for n, lab, w, l in ACC_SINGLE:
        out.append(os_macro(o, f"{o}_{n}", w if o == "w" else l, f"{lab} ({osname}) : {w if o == 'w' else l}"))
    behav[o] = out
behav_code = [macro(n, s, f"{lab}") for n, s, lab in CODE]

layers_txt = []
for i, l in enumerate(L):
    layers_txt.append(f"""        // ══════════════════════════════════════════════════════════════════════
        // Layer {l['doc']}
        // ══════════════════════════════════════════════════════════════════════
{chr(10).join('        ' + x for x in ascii_layer(l).splitlines())}
        {l['name']} {{
            display-name = "{l['disp']}";
            bindings = <
{bindings_block(l)}
            >;
            sensor-bindings = <&scroll_vertical_encoder>, <&scroll_horizontal_encoder>;
        }};
""")

src = f"""// ═══════════════════════════════════════════════════════════════════════════════
//  Charybdis 4x6 sans fil - nice!nano v2, trackball PMW3610 a droite (central)
//  ZMK v0.3
//
//  Layers : 0 BASE  1 SOURIS  2 ACC  3 SYM  4 NAV  5 DEV  6 RGL  7 SCROLL  8 SNIP
//           9 LNX  10 ACC_LNX
//  SCROLL (7) et SNIP (8) doivent correspondre a scroll-layers / snipe-layers
//  dans charybdis_right.overlay.
//
//  Positions : 0-47 = 4 rangees x 12 colonnes (6 gauche | 6 droite)
//              48 49 50 = pouces gauche haut (ext -> int) | 51 52 = droite haut (int -> ext)
//              53 54    = pouces gauche bas  (ext -> int) | 55    = droite bas
//
//  Pouces BASE : 48 SOURIS  49 Retour arriere  50 Entree | 51 Espace  52 ACC
//                53 Tab     54 SYM                       | 55 NAV (maintenu) / DEV (appui court)
//  RGL : maintenir 54 (SYM) + 55 (NAV)
//
//  Combos (BASE uniquement, 40 ms, apres 150 ms sans frappe) :
{combos_head}
//
//  Accents : codes Alt (Windows, Verr Num actif) ou Ctrl+Shift+U (Linux, sélecteur
//  NAV+SYM → touche OS). Aucun logiciel ni réglage système requis.
//  Le clavier démarre en mode Windows.
// ═══════════════════════════════════════════════════════════════════════════════

#include <behaviors.dtsi>
#include <dt-bindings/zmk/bt.h>
#include <dt-bindings/zmk/keys.h>
#include <dt-bindings/zmk/rgb.h>
#include <dt-bindings/zmk/outputs.h>
#include <dt-bindings/zmk/pointing.h>
#include <dt-bindings/zmk/mouse.h>
#include <input/processors.dtsi>
#include <zephyr/dt-bindings/input/input-event-codes.h>

#define ZMK_POINTING_DEFAULT_MOVE_VAL 1000 // 600
#define ZMK_POINTING_DEFAULT_SCRL_VAL 12   // 10

// ─── Indices des layers ───────────────────────────────────────────────────────
#define BASE   0
#define SOURIS 1
#define ACC    2
#define SYM    3
#define NAV    4
#define DEV    5
#define RGL    6
#define SCROLL 7
#define SNIP   8
#define LNX    9
#define ACC_LNX 10

&lt {{
    tapping-term-ms = <200>;
    flavor = "balanced";
    quick-tap-ms = <150>;
}};

// ─── Trackball / souris ───────────────────────────────────────────────────────
&mmv_input_listener {{ input-processors = <&zip_xy_scaler 2 1>; }};

&msc_input_listener {{ input-processors = <&zip_scroll_scaler 2 1>; }};

&msc {{
    acceleration-exponent = <0>;      // 0
    time-to-max-speed-ms = <100>;     // 300
    delay-ms = <0>;                   // 0
}};

&mmv {{
    time-to-max-speed-ms = <300>;
    acceleration-exponent = <1>;
    trigger-period-ms = <16>;
}};

// ─── Sticky layer (DEV) : une seule touche, puis retour automatique ──────────
&sl {{
    release-after-ms = <1500>;
    quick-release;
}};

/ {{
    // ─── Encodeurs ────────────────────────────────────────────────────────────
    scroll_vertical_encoder: scroll_vertical_encoder {{
        compatible = "zmk,behavior-sensor-rotate";
        #sensor-binding-cells = <0>;
        bindings = <&msc SCRL_DOWN>, <&msc SCRL_UP>;
        tap-ms = <100>;
    }};

    scroll_horizontal_encoder: scroll_horizontal_encoder {{
        compatible = "zmk,behavior-sensor-rotate";
        #sensor-binding-cells = <0>;
        bindings = <&msc SCRL_LEFT>, <&msc SCRL_RIGHT>;
        tap-ms = <100>;
    }};

    // ─── Layer conditionnelle : NAV + SYM = RGL ───────────────────────────────
    conditional_layers {{
        compatible = "zmk,conditional-layers";
        nav_sym_rgl {{
            if-layers = <NAV SYM>;
            then-layer = <RGL>;
        }};
    }};

    // ─── Combos (BASE uniquement) ─────────────────────────────────────────────
    combos {{
        compatible = "zmk,combos";

{combos_txt}    }};

    behaviors {{
        // ─── Home row mods ────────────────────────────────────────────────────
        // hml : mods main GAUCHE -> hold uniquement si touche DROITE ou pouce
        hml: hml {{
            compatible = "zmk,behavior-hold-tap";
            #binding-cells = <2>;
            flavor = "balanced";
            tapping-term-ms = <280>;
            quick-tap-ms = <175>;
            require-prior-idle-ms = <150>;
            bindings = <&kp>, <&kp>;
            hold-trigger-key-positions = <
{positions(RIGHT[:24])}
                {' '.join(map(str, THUMBS))}
            >;
            hold-trigger-on-release;
        }};

        // hml_win : comme hml, mais Entree (50) et Espace (51) ne declenchent pas Win
        hml_win: hml_win {{
            compatible = "zmk,behavior-hold-tap";
            #binding-cells = <2>;
            flavor = "balanced";
            tapping-term-ms = <280>;
            quick-tap-ms = <175>;
            require-prior-idle-ms = <150>;
            bindings = <&kp>, <&kp>;
            hold-trigger-key-positions = <
{positions(RIGHT[:24])}
                {' '.join(map(str, THUMBS_WIN))}
            >;
            hold-trigger-on-release;
        }};

        // hmr : mods main DROITE -> hold uniquement si touche GAUCHE ou pouce
        hmr: hmr {{
            compatible = "zmk,behavior-hold-tap";
            #binding-cells = <2>;
            flavor = "balanced";
            tapping-term-ms = <280>;
            quick-tap-ms = <175>;
            require-prior-idle-ms = <150>;
            bindings = <&kp>, <&kp>;
            hold-trigger-key-positions = <
{positions(LEFT[:24])}
                {' '.join(map(str, THUMBS))}
            >;
            hold-trigger-on-release;
        }};

        // hmr_win : comme hmr, mais Entree (50) et Espace (51) ne declenchent pas Win
        hmr_win: hmr_win {{
            compatible = "zmk,behavior-hold-tap";
            #binding-cells = <2>;
            flavor = "balanced";
            tapping-term-ms = <280>;
            quick-tap-ms = <175>;
            require-prior-idle-ms = <150>;
            bindings = <&kp>, <&kp>;
            hold-trigger-key-positions = <
{positions(LEFT[:24])}
                {' '.join(map(str, THUMBS_WIN))}
            >;
            hold-trigger-on-release;
        }};

        // ─── navdev : maintenu = &mo NAV, appui court = &sl DEV ───────────────
        navdev: navdev {{
            compatible = "zmk,behavior-hold-tap";
            #binding-cells = <2>;
            flavor = "hold-preferred";
            tapping-term-ms = <200>;
            bindings = <&mo>, <&sl>;
        }};

        // ─── Accents Windows : code Alt decimal, Verr Num actif (layer ACC) ──
{''.join(behav['w'])}
        // ─── Accents Linux : Ctrl+Shift+U, hexa, SPACE (layer ACC_LNX) ─────────
{''.join(behav['l'])}
        // ─── Operateurs de code ───────────────────────────────────────────────
{''.join(behav_code)}
        // ─── Souris ───────────────────────────────────────────────────────────
        // drag_on : garde le clic gauche enfonce (un clic gauche normal le relache)
        drag_on: drag_on {{
            compatible = "zmk,behavior-macro";
            #binding-cells = <0>;
            bindings = <&macro_press &mkp LCLK>;
        }};

        // ls_mclk : Shift + clic milieu (ouvrir un lien dans un nouvel onglet)
        ls_mclk: ls_mclk {{
            compatible = "zmk,behavior-macro";
            #binding-cells = <0>;
            wait-ms = <10>;
            tap-ms = <10>;
            bindings =
                <&macro_press &kp LSHIFT>,
                <&macro_tap &mkp MCLK>,
                <&macro_release &kp LSHIFT>;
        }};
    }};

    // Pas de combo studio_unlock : ZMK Studio n'est pas active (ni CONFIG_ZMK_STUDIO,
    // ni snippet studio-rpc-usb-uart), &studio_unlock ne compilerait pas.

    keymap {{
        compatible = "zmk,keymap";

{chr(10).join(layers_txt)}    }};
}};
"""
if OUT:
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)
else:
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(src)
