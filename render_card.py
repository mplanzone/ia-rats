#!/usr/bin/env python3
# Renderiza um cartao-sintese no terminal com ANSI truecolor (paleta Seazone).
# VARIOS MODOS visuais (process, pipeline, dashboard, timeline, comparison, tree)
# pra os posts diarios do #ai-rats nao ficarem identicos. O modo vem em data["mode"];
# se ausente, e escolhido conforme os campos presentes (com um toque de variacao).
# Uso: python3 render_card.py <card.json>
import json, sys, random

PAL = {
    "navy":  (0, 20, 61),      # #00143D
    "coral": (252, 96, 88),    # #FC6058
    "ice":   (232, 239, 254),  # #E8EFFE
    "white": (245, 248, 255),
    "green": (95, 209, 138),
    "dim":   (90, 102, 122),
    "amber": (242, 183, 75),
}
W = 80
BAR = 32
BADGE = "①②③④⑤⑥⑦⑧⑨⑩"

def fg(c): r, g, b = PAL[c]; return f"\x1b[38;2;{r};{g};{b}m"
def bg(c): r, g, b = PAL[c]; return f"\x1b[48;2;{r};{g};{b}m"
RST = "\x1b[0m"; BOLD = "\x1b[1m"

def dwidth(s):
    w = 0
    for ch in str(s):
        o = ord(ch)
        if (0x1F000 <= o <= 0x1FAFF) or (0x2600 <= o <= 0x27BF) or o in (0x26A1, 0x2728):
            w += 2
        else:
            w += 1
    return w

def wrap(text, width):
    out, line = [], ""
    for word in str(text).split():
        if dwidth(line) + dwidth(word) + (1 if line else 0) > width:
            out.append(line); line = word
        else:
            line = (line + " " + word) if line else word
    if line: out.append(line)
    return out or [""]

def band(text, bgc, fgc):
    pad = max(W - dwidth(text), 0)
    print(f"{bg(bgc)}{fg(fgc)}{BOLD}{text}{' ' * pad}{RST}")

def blank(): print()

def section(label):
    print(f"  {fg('coral')}{BOLD}▌{RST} {fg('ice')}{BOLD}{label}{RST}")

def body(text, color="white"):
    for ln in wrap(text, W - 6):
        print(f"     {fg(color)}{ln}{RST}")

# ---- helpers do modo "process" ----
def _steps(items):
    for i, s in enumerate(items):
        b = BADGE[i] if i < len(BADGE) else f"{i+1}"
        lines = wrap(s, W - 9)
        print(f"     {fg('coral')}{BOLD}{b}{RST}  {fg('ice')}{lines[0]}{RST}")
        for cont in lines[1:]:
            print(f"        {fg('white')}{cont}{RST}")

def _chips(items, label_color="ice"):
    line = "     "
    for s in items:
        line += f"{bg('navy')}{fg(label_color)} {s} {RST} "
    print(line)

def _flow(steps_list):
    arrow = f" {fg('coral')}{BOLD}──▶{RST} "
    parts = [f"{bg('navy')}{fg('ice')} {s} {RST}" for s in steps_list]
    print("     " + arrow.join(parts))

def _bars(items):
    labw = min(max((dwidth(i.get("label", "")) for i in items), default=0), 18)
    for it in items:
        lab = it.get("label", "")[:18]
        frac = max(0.0, min(1.0, float(it.get("frac", 0))))
        col = it.get("color", "coral")
        val = it.get("value", "")
        fill = int(round(BAR * frac))
        bar = fg(col) + "█" * fill + fg("dim") + "░" * (BAR - fill) + RST
        padlab = lab + " " * (labw - dwidth(lab))
        print(f"     {fg('ice')}{padlab}{RST}  {bar}  {fg('white')}{val}{RST}")

def render_process(data):
    if data.get("solucao"):
        section("A SOLUÇÃO"); body(data["solucao"], "ice"); blank()
    if data.get("etapas"):
        section("O PROCESSO"); _steps(data["etapas"]); blank()
    if data.get("componentes"):
        section("COMPONENTES"); _chips(data["componentes"]); blank()
    if data.get("fluxo"):
        section("FLUXO"); _flow(data["fluxo"]); blank()
    if data.get("impacto"):
        section("RESULTADO"); _bars(data["impacto"]); blank()
    if data.get("problema"):
        section("CONTEXTO"); body(data["problema"], "dim"); blank()

# ============================ MODOS GERADOS ============================

def render_pipeline(data):
    # ---- helpers locais ----
    STT = {
        "done": ("green", "OK "),
        "run":  ("coral", ">> "),
        "warn": ("amber", "/!\\"),
        "wait": ("dim",   "..."),
    }

    def trunc(s, n):
        s = str(s)
        if n <= 0:
            return ""
        if dwidth(s) <= n:
            return s
        mark = "..."
        mw = dwidth(mark)
        if n <= mw:
            out = ""
            for ch in s:
                if dwidth(out + ch) > n:
                    break
                out += ch
            return out
        out = ""
        for ch in s:
            if dwidth(out + ch) > n - mw:
                break
            out += ch
        return out + mark

    def pad(s, n):
        return s + " " * max(0, n - dwidth(s))

    def hardwrap(text, width):
        lines = []
        for ln in wrap(str(text), width):
            while dwidth(ln) > width:
                piece = ""
                for ch in ln:
                    if dwidth(piece + ch) > width:
                        break
                    piece += ch
                lines.append(piece)
                ln = ln[len(piece):]
            lines.append(ln)
        return lines or [""]

    summ = data.get("summary") or ""
    if summ:
        section("FLUXO")
        for ln in hardwrap(summ, W - 6):
            print("     " + fg("white") + ln + RST)
        blank()

    stages = data.get("stages") or []
    src = [s for s in stages if s.get("branch") == "in"]
    mid = [s for s in stages if s.get("branch") == "mid"]
    out = [s for s in stages if s.get("branch") == "out"]
    rest = [s for s in stages if s.get("branch") not in ("in", "mid", "out")]
    if not (src or mid or out) and rest:
        mid = rest
        rest = []
    else:
        mid = mid + rest

    BOXW = 26  # largura interna da caixa (colunas entre as barras)

    def box_lines(st, accent="coral"):
        scode = st.get("status")
        col, tag = STT.get(scode, ("dim", "   "))
        tagw = dwidth(tag)
        # label ocupa a largura interna menos 1 de margem de cada lado
        lbl = trunc(st.get("label") or st.get("id") or "?", BOXW - 2)
        # detalhe deixa espaco para: 1 margem esq + 1 gap minimo + badge + 1 margem dir
        det = trunc(st.get("detail") or "", BOXW - 3 - tagw)
        ac = fg(accent)
        top = ac + "┌" + "─" * BOXW + "┐" + RST
        # linha do label (negrito ice): " " + label + preenche + " "
        midl = (ac + "│" + RST + " " + fg("ice") + BOLD + pad(lbl, BOXW - 2) + RST
                + " " + ac + "│" + RST)
        # linha de detalhe + badge: " " + det + gap + badge + " " == BOXW internas
        gap = BOXW - 2 - dwidth(det) - tagw
        left = fg("dim") + det + RST
        badge = fg(col) + BOLD + tag + RST
        detl = (ac + "│" + RST + " " + left + " " * max(1, gap) + badge + " "
                + ac + "│" + RST)
        bot = ac + "└" + "─" * BOXW + "┘" + RST
        return [top, midl, detl, bot]

    indent = "   "  # 3 colunas (caixa BOXW+2=28; 3+28=31 < W=80)

    def emit_box(st, accent, extra=""):
        for ln in box_lines(st, accent):
            print(indent + extra + ln)

    conn_x = indent + " " * (BOXW // 2)  # coluna central aproximada do tronco

    def pipe(color="coral"):
        print(conn_x + fg(color) + "│" + RST)

    def arrow_down(color="coral"):
        print(conn_x + fg(color) + "▼" + RST)

    # ---- FONTES (convergencia: varias entradas -> tronco) ----
    if src:
        section("FONTES")
        for i, st in enumerate(src):
            emit_box(st, "navy" if i % 2 else "dim")
            if i < len(src) - 1:
                print(indent + fg("dim") + "├─▸ alimenta" + RST)
            else:
                print(indent + fg("coral") + "└─▸ converge" + RST)
        print(indent + fg("coral") + "│" + RST)
        print(indent + fg("coral") + "▼" + RST + " " + fg("dim") + "merge das fontes" + RST)
        blank()

    # ---- PROCESSAMENTO (cadeia central) ----
    if mid:
        section("PROCESSAMENTO")
        for i, st in enumerate(mid):
            emit_box(st, "coral")
            if i < len(mid) - 1:
                pipe("coral")
                arrow_down("coral")
        blank()

    # ---- SAIDAS (ramificacao: tronco -> varias saidas) ----
    if out:
        section("SAIDAS")
        print(indent + fg("coral") + "┬" + "─" * 8 + "┐" + RST
              + " " + fg("dim") + "split do resultado" + RST)
        for i, st in enumerate(out):
            last = (i == len(out) - 1)
            elbow = "└" if last else "├"
            print(indent + fg("coral") + elbow + "─▸" + RST)
            accent = "green" if st.get("status") == "done" else "amber"
            emit_box(st, accent, extra="   ")
        blank()

    # ---- INDICADORES (faixa de chips navy) ----
    metrics = data.get("metrics") or []
    if metrics:
        section("INDICADORES")
        line = "     "
        linew = 0
        for m in metrics:
            k = trunc(m.get("k") or "", 18)
            v = trunc(m.get("v") or "", 12)
            s = m.get("s") or "ice"
            chip = (bg("navy") + " " + fg("dim") + k + " " + fg(s) + BOLD + v + " " + RST)
            cw = dwidth(k) + dwidth(v) + 3  # largura visivel real do chip
            if linew + cw + 1 > W - 5 and linew > 0:
                print(line)
                line = "     "
                linew = 0
            line += chip + " "
            linew += cw + 1
        if linew > 0:
            print(line)
        blank()

    # ---- NOTA ----
    note = data.get("note") or ""
    if note:
        section("NOTA")
        for j, ln in enumerate(hardwrap(note, W - 8)):
            mark = fg("coral") + "◆ " + RST if j == 0 else "  "
            print("     " + mark + fg("white") + ln + RST)
        blank()

    # ---- fallback total ----
    if not (summ or stages or metrics or note):
        section("PIPELINE")
        body("Sem etapas para exibir.", "dim")
        blank()
def render_dashboard(data):
    # ---- helpers locais (so usam o que ja existe no arquivo) ----
    SPARK = "▁▂▃▄▅▆▇█"  # 8 niveis de bloco
    FULL, HALF, EMPTY = "█", "▌", "░"

    def as_dict(v):
        return v if isinstance(v, dict) else {}

    def dict_list(v):
        # so itens-dict; descarta lixo (string/int/None) sem quebrar
        if not isinstance(v, (list, tuple)):
            return []
        return [x for x in v if isinstance(x, dict)]

    def clip(s, width):
        if width <= 0:
            return ""
        if dwidth(s) <= width:
            return s
        out = ""
        for ch in s:
            if dwidth(out + ch) > width - 1:
                break
            out += ch
        return out + "…"

    def pad(s, width):
        return s + " " * max(0, width - dwidth(s))

    def lpad(s, width):
        return " " * max(0, width - dwidth(s)) + s

    def fmt_num(v):
        # numero amigavel: 1234567 -> 1,23M  /  12500 -> 12,5k
        try:
            n = float(v)
        except (TypeError, ValueError):
            return str(v)
        neg = n < 0
        n = abs(n)
        if n >= 1000000:
            s = ("%.2f" % (n / 1000000)).replace(".", ",") + "M"
        elif n >= 1000:
            s = ("%.1f" % (n / 1000)).replace(".", ",") + "k"
        else:
            s = ("%g" % n).replace(".", ",")
        return ("-" + s) if neg else s

    def sparkline(values, n=24):
        nums = []
        for v in values:
            try:
                nums.append(float(v))
            except (TypeError, ValueError):
                pass
        if not nums:
            return EMPTY * n
        nums = nums[-n:]
        lo, hi = min(nums), max(nums)
        rng = (hi - lo) or 1.0
        out = ""
        for v in nums:
            idx = int(round((v - lo) / rng * (len(SPARK) - 1)))
            out += SPARK[max(0, min(len(SPARK) - 1, idx))]
        return out

    STAT = {
        "ok":    ("green", "●", "OK"),
        "good":  ("green", "●", "OK"),
        "warn":  ("amber", "◆", "ATENCAO"),
        "alert": ("coral", "▲", "ALERTA"),
        "bad":   ("coral", "▲", "ALERTA"),
    }

    # =====================================================================
    # 1) FAIXA DE KPIs EM DESTAQUE (ate 3 chips grandes lado a lado)
    # =====================================================================
    kpis = dict_list(data.get("kpis"))[:3]
    if kpis:
        section("INDICADORES")
        gap = "  "
        ncol = max(1, min(3, len(kpis)))
        # cada chip ocupa cellw+2 (bordas); cabe em W-5 com (ncol-1) gaps
        avail = W - 5
        cellw = (avail - (ncol - 1) * len(gap) - 2 * ncol) // ncol
        cellw = max(8, min(23, cellw))

        def chip_top():
            return "┌" + "─" * cellw + "┐"

        def chip_bot():
            return "└" + "─" * cellw + "┘"

        tops, labels, vals, deltas, bots = [], [], [], [], []
        for k in kpis:
            label = clip(str(k.get("label", "")).upper(), cellw - 2)
            raw = k.get("value", "")
            value = fmt_num(raw) if raw != "" else "-"
            unit = str(k.get("unit", ""))
            big = clip((value + (" " + unit if unit else "")).strip(), cellw - 2)
            delta = k.get("delta", "")
            dcol = "dim"
            dtxt = ""
            if delta not in ("", None):
                try:
                    dv = float(delta)
                    arrow = "▲" if dv > 0 else ("▼" if dv < 0 else "▬")
                    sign = "+" if dv > 0 else ""
                    dtxt = arrow + " " + sign + (("%g" % dv).replace(".", ",")) + "%"
                    good = bool(k.get("up_is_good", True))
                    if dv == 0:
                        dcol = "dim"
                    elif (dv > 0) == good:
                        dcol = "green"
                    else:
                        dcol = "coral"
                except (TypeError, ValueError):
                    dtxt = clip(str(delta), cellw - 2)
            dtxt = clip(dtxt, cellw - 2)

            tops.append(fg("dim") + chip_top() + RST)
            labels.append(
                fg("dim") + "│" + RST + " "
                + fg("ice") + pad(label, cellw - 1) + RST
                + fg("dim") + "│" + RST
            )
            vals.append(
                fg("dim") + "│" + RST + " "
                + fg("coral") + BOLD + pad(big, cellw - 1) + RST
                + fg("dim") + "│" + RST
            )
            deltas.append(
                fg("dim") + "│" + RST + " "
                + fg(dcol) + pad(dtxt, cellw - 1) + RST
                + fg("dim") + "│" + RST
            )
            bots.append(fg("dim") + chip_bot() + RST)

        def row(parts):
            print("     " + gap.join(parts))

        row(tops); row(labels); row(vals); row(deltas); row(bots)
        blank()

    # =====================================================================
    # 2) BARRAS HORIZONTAIS COMPARATIVAS (orcado x realizado, rateios etc.)
    # =====================================================================
    bars = dict_list(data.get("bars"))
    if bars:
        section(str(data.get("bars_title", "COMPARATIVO")).upper())
        labw = 0
        valw = 0
        norm = []
        for b in bars:
            lab = str(b.get("label", ""))
            try:
                val = float(b.get("value", 0))
            except (TypeError, ValueError):
                val = 0.0
            vtxt = b.get("display")
            vtxt = fmt_num(val) if vtxt is None else str(vtxt)
            st = b.get("status", "")
            norm.append((lab, val, vtxt, st))
            labw = max(labw, dwidth(lab))
            valw = max(valw, dwidth(vtxt))
        labw = min(labw, 18)
        valw = min(valw, 14)
        peak = data.get("bars_max")
        try:
            peak = float(peak)
        except (TypeError, ValueError):
            peak = max([abs(v) for _, v, _, _ in norm] + [1.0])
        peak = peak or 1.0
        # trilho: indent5 + label + sp + trilho + sp + valor <= W
        track = W - 5 - labw - 1 - 1 - valw
        track = max(10, min(40, track))
        for lab, val, vtxt, st in norm:
            frac = max(0.0, min(1.0, abs(val) / peak))
            filled = frac * track
            whole = int(filled)
            half = (filled - whole) >= 0.5
            color = STAT[st][0] if st in STAT else "coral"
            barstr = FULL * whole + (HALF if half and whole < track else "")
            rest = track - dwidth(barstr)
            bar = fg(color) + barstr + RST + fg("navy") + (EMPTY * rest) + RST
            print(
                "     "
                + fg("ice") + pad(clip(lab, labw), labw) + RST
                + " " + bar + " "
                + fg("white") + BOLD + lpad(clip(vtxt, valw), valw) + RST
            )
        blank()

    # =====================================================================
    # 3) SPARKLINE / TENDENCIA (serie temporal em mini-grafico)
    # =====================================================================
    trend = as_dict(data.get("trend"))
    series = trend.get("series")
    series = series if isinstance(series, (list, tuple)) else []
    if series:
        section(str(trend.get("title", "TENDENCIA")).upper())
        nums = []
        for v in series:
            try:
                nums.append(float(v))
            except (TypeError, ValueError):
                pass
        spark = clip(sparkline(series), W - 12)
        lo = fmt_num(min(nums)) if nums else "-"
        hi = fmt_num(max(nums)) if nums else "-"
        last = fmt_num(nums[-1]) if nums else "-"
        print("     " + fg("coral") + spark + RST)
        meta = "min " + lo + "   max " + hi + "   atual " + last
        print("     " + fg("dim") + clip(meta, W - 6) + RST)
        cap = str(trend.get("caption", ""))
        if cap:
            print("     " + fg("dim") + clip(cap, W - 6) + RST)
        blank()

    # =====================================================================
    # 4) STATUS / VEREDITO FINAL (chip de saude da rotina)
    # =====================================================================
    status = as_dict(data.get("status"))
    if status:
        st = str(status.get("level", "ok")).lower()
        col, glyph, deflabel = STAT.get(st, ("dim", "●", "INFO"))
        label = str(status.get("label", deflabel)).upper()
        msg = str(status.get("message", ""))
        chip = " " + glyph + " " + label + " "
        head = "     " + bg(col) + fg("navy") + BOLD + clip(chip, W - 6) + RST
        if msg:
            avail = max(12, W - 6 - dwidth(chip) - 1)
            mlines = wrap(msg, avail)                      # quebra em vez de truncar
            print(head + " " + fg(col) + mlines[0] + RST)
            cont_indent = "     " + " " * (dwidth(chip) + 1)
            for cont in mlines[1:]:
                print(cont_indent + fg(col) + cont + RST)
        else:
            print(head)
        blank()
def render_timeline(data):
    # ---- helpers locais (so usam os globais ja disponiveis) ----
    # glifos via escapes \uXXXX -> codigo-fonte 100% ASCII; viram unicode no print
    DOT    = "●"  # circulo cheio   (concluido / falha)
    DIA    = "◆"  # losango         (atencao)
    EYE    = "◉"  # fisheye         (em curso)
    RING   = "○"  # circulo vazado  (info)
    BAR    = "─"  # traco horizontal
    PIPE   = "│"  # trilho vertical
    TICK   = "╶"  # terminacao do trilho
    HOOK   = "↳"  # seta de nota
    CORNER = "└"  # canto inferior esquerdo
    ELL    = ".."       # marcador de truncamento (ASCII)

    def clip(s, n):
        # trunca por largura de exibicao (dwidth), nunca por len()
        if n <= 0:
            return ""
        if dwidth(s) <= n:
            return s
        out = ""
        for ch in s:
            if dwidth(out) + dwidth(ch) > n - len(ELL):
                break
            out += ch
        return out + ELL

    def wrap_safe(text, width):
        # wrap() nao corta palavra unica maior que a largura (URL/hash/emoji).
        # blindagem: clipa cada linha quebrada pra NUNCA estourar a largura W.
        return [ln if dwidth(ln) <= width else clip(ln, width)
                for ln in wrap(text, width)]

    # status -> (cor, glifo do no, badge a direita)
    STATUS = {
        "done":   ("green", DOT,  "OK"),
        "ok":     ("green", DOT,  "OK"),
        "warn":   ("amber", DIA,  "ATENCAO"),
        "active": ("coral", EYE,  "EM CURSO"),
        "doing":  ("coral", EYE,  "EM CURSO"),
        "fail":   ("coral", DOT,  "FALHA"),
        "info":   ("ice",   RING, ""),
    }

    title = data.get("title", "") or data.get("subtitle", "") or ""
    events = data.get("events") or data.get("steps") or []
    if not isinstance(events, (list, tuple)):
        events = [events]

    section("LINHA DO TEMPO DA SESSAO")
    if title:
        body(str(title), "dim")
    blank()

    GUT = 5  # indentacao base (igual aos helpers)
    rail = fg("dim") + PIPE + RST  # trilho vertical entre nos

    if not events:
        print((" " * GUT) + fg("dim") + PIPE + RST)
        print((" " * GUT) + fg("dim") + CORNER + BAR + " sem eventos registrados" + RST)
        blank()
        return

    n = len(events)

    for i, ev in enumerate(events):
        if not isinstance(ev, dict):
            ev = {"what": str(ev)}
        when = str(ev.get("when") or ev.get("time") or "")
        what = str(ev.get("what") or ev.get("label") or ev.get("title") or "").strip()
        note = str(ev.get("note") or ev.get("detail") or "").strip()
        st = str(ev.get("status") or "info").lower()
        scol, glyph, badge = STATUS.get(st, STATUS["info"])
        last = (i == n - 1)

        # chip de WHEN: fundo navy + texto ice (cap em 16 colunas uteis)
        if when:
            wclip = clip(when, 16)
            chip = bg("navy") + fg("ice") + " " + wclip + " " + RST
            chip_w = dwidth(wclip) + 2
        else:
            chip = ""
            chip_w = 0

        # cabecalho do no:  [GUT] glifo(1) BAR*2(2) " "(1) [chip + " "] what
        head_used = GUT + 1 + 2 + 1 + ((chip_w + 1) if chip else 0)
        what_room = W - head_used
        what_txt = clip(what, max(8, what_room))

        line = (" " * GUT)
        line += fg(scol) + BOLD + glyph + RST + fg(scol) + (BAR * 2) + RST + " "
        if chip:
            line += chip + " "
        line += fg("white") + BOLD + what_txt + RST

        # badge encostado a direita, se couber na largura
        if badge:
            curw = head_used + dwidth(what_txt)
            badgetxt = " " + badge + " "
            if curw + 1 + dwidth(badgetxt) <= W:
                gap = W - curw - dwidth(badgetxt)
                line += " " * gap + bg(scol) + fg("navy") + BOLD + badgetxt + RST
        print(line)

        # nota(s) sob o trilho, com seta sutil
        if note:
            railhead = (" " * GUT) + (rail if not last else " ")
            note_w = W - (GUT + 5)  # prefixo visivel: GUT + rail(1) + 2 espacos + seta "X "(2)
            for j, ln in enumerate(wrap_safe(note, note_w)):
                ptr = fg("dim") + (HOOK + " " if j == 0 else "  ") + RST
                print(railhead + "  " + ptr + fg("dim") + ln + RST)

        # segmento de trilho entre nos
        if not last:
            print((" " * GUT) + rail)

    # marcador de fim + desfecho da sessao
    blank()
    outcome = str(data.get("outcome") or "fim da sessao")
    print((" " * GUT) + fg("dim") + TICK + RST + " "
          + fg("coral") + BOLD + clip(outcome, W - GUT - 2) + RST)
    blank()
def render_comparison(data):
    title_old = data.get("antes_titulo") or "ANTES"
    title_new = data.get("depois_titulo") or "DEPOIS"

    box_w = W - 6              # panel total width (5-col indent -> right edge at col 79)
    cw = box_w - 4            # content width between "| " and " |"
    ELL = "..."               # ASCII ellipsis (keep source ASCII-only)
    ELLW = 3                  # dwidth of ELL

    def clip(s, n):
        s = str(s)
        if dwidth(s) <= n:
            return s
        if n <= ELLW:
            return ELL[:max(0, n)]
        out = ""
        w = 0
        for ch in s:
            cwid = dwidth(ch)
            if w + cwid > n - ELLW:
                break
            out += ch
            w += cwid
        return out + ELL

    def pad(s, n):
        s = clip(s, n)
        return s + " " * (n - dwidth(s))

    def panel_top(label, accent, badge):
        left = "┌── "
        lab = clip(label, box_w - 18) + " "
        bad = " " + str(badge).upper() + " " if badge else ""
        used = dwidth(left) + dwidth(lab) + dwidth(bad) + 1
        fill = box_w - used
        if fill < 1:
            fill = 1
        line = (fg(accent) + left + RST + fg("ice") + BOLD + lab + RST
                + fg(accent) + "─" * fill + RST)
        if bad:
            line += bg(accent) + fg("navy") + BOLD + bad + RST
        line += fg(accent) + "┐" + RST
        print("     " + line)

    def panel_bot(accent):
        print("     " + fg(accent) + "└" + "─" * (box_w - 2) + "┘" + RST)

    def panel_row(text, accent, txtcolor, icon):
        prefix = (icon + " ") if icon else ""
        cell = pad(prefix + str(text), cw)
        print("     " + fg(accent) + "│" + RST + " " + fg(txtcolor) + cell + RST
              + " " + fg(accent) + "│" + RST)

    def panel_blank(accent):
        print("     " + fg(accent) + "│" + RST + " " * (cw + 2) + fg(accent) + "│" + RST)

    def bar_row(label, value, maxv, barcolor, suffix, accent):
        labw = 16
        valw = 9
        lab = pad(label, labw)
        try:
            frac = float(value) / float(maxv) if maxv else 0
        except (TypeError, ValueError, ZeroDivisionError):
            frac = 0
        frac = max(0.0, min(1.0, frac))
        barlen = cw - labw - valw - 2
        if barlen < 4:
            barlen = 4
        filled = int(round(frac * barlen))
        if filled > barlen:
            filled = barlen
        valtxt = pad(str(value) + str(suffix), valw)
        inner = (fg("dim") + lab + RST + " "
                 + fg(barcolor) + "▓" * filled + RST
                 + fg("dim") + "░" * (barlen - filled) + RST + " "
                 + fg(barcolor) + BOLD + valtxt + RST)
        print("     " + fg(accent) + "│" + RST + " " + inner + " "
              + fg(accent) + "│" + RST)

    section("ANTES x DEPOIS")
    blank()

    # ---- panel ANTES (estado antigo: dim/coral, vermelho) ----
    panel_top(title_old, "dim", data.get("antes_badge") or "MANUAL")
    antes_itens = data.get("antes") or []
    if not antes_itens:
        panel_row("(sem dados)", "dim", "dim", "")
    for it in antes_itens[:6]:
        if isinstance(it, dict):
            panel_row(it.get("texto", ""), "dim", "white", it.get("icone") or "✗")
        else:
            panel_row(it, "dim", "white", "✗")
    abars = data.get("antes_metricas") or []
    if abars:
        panel_blank("dim")
    for mt in abars[:3]:
        if isinstance(mt, dict):
            bar_row(mt.get("rotulo", ""), mt.get("valor", 0), mt.get("max", 100),
                    "coral", mt.get("sufixo", ""), "dim")
    panel_bot("dim")

    # ---- conector de transformacao (cotovelo coral + legenda ambar) ----
    arrow = data.get("transformacao") or "IA assume o trabalho bracal"
    knee = box_w // 2
    print("     " + " " * knee + fg("coral") + BOLD + "│" + RST)
    conn = fg("coral") + BOLD + "╰──▶ " + RST
    arrow_budget = box_w - (knee - 3) - 5
    if arrow_budget < 8:
        arrow_budget = 8
    print("     " + " " * (knee - 3) + conn + fg("amber") + BOLD
          + clip(arrow, arrow_budget) + RST)

    # ---- panel DEPOIS (estado novo: green) ----
    panel_top(title_new, "green", data.get("depois_badge") or "COM IA")
    depois_itens = data.get("depois") or []
    if not depois_itens:
        panel_row("(sem dados)", "green", "dim", "")
    for it in depois_itens[:6]:
        if isinstance(it, dict):
            panel_row(it.get("texto", ""), "green", "white", it.get("icone") or "✓")
        else:
            panel_row(it, "green", "white", "✓")
    dbars = data.get("depois_metricas") or []
    if dbars:
        panel_blank("green")
    for mt in dbars[:3]:
        if isinstance(mt, dict):
            bar_row(mt.get("rotulo", ""), mt.get("valor", 0), mt.get("max", 100),
                    "green", mt.get("sufixo", ""), "green")
    panel_bot("green")

    # ---- ganho destacado (chip coral + manchete ice) ----
    ganho = data.get("ganho")
    if ganho:
        blank()
        section("GANHO")
        chip = data.get("ganho_chip") or ""
        used = 0
        line = ""
        if chip:
            chip_txt = " " + clip(chip, 18) + " "
            line += bg("coral") + fg("white") + BOLD + chip_txt + RST + " "
            used = dwidth(chip_txt) + 1
        line += fg("ice") + BOLD + clip(ganho, (W - 6) - used) + RST
        print("     " + line)
def render_tree(data):
    def trunc(s, width):
        s = str(s)
        if width <= 0:
            return ""
        if dwidth(s) <= width:
            return s
        out = ""
        for ch in s:
            if dwidth(out) + dwidth(ch) + 1 > width:
                break
            out += ch
        return out + "."

    def pad(s, width):
        return s + " " * max(0, width - dwidth(s))

    def fit_row(left, val, avail):
        # Compose "name <dots> value" inside `avail` cols, measured in plain
        # display width so the printed row can never overflow W.
        left = str(left)
        val = "" if val == "" else str(val)
        if val:
            vshow = trunc(val, max(3, avail // 2))
            vw = dwidth(vshow)
            namew = max(3, avail - vw - 4)
            nshow = trunc(left, namew)
            gap = avail - dwidth(nshow) - vw - 2
            if gap < 1:
                nshow = trunc(left, max(1, avail - vw - 2))
                gap = avail - dwidth(nshow) - vw - 2
            dots = "." * gap if gap >= 1 else ""
            return nshow, dots, vshow
        return trunc(left, avail), "", ""

    STAT = {
        "ok":     (fg("green"), "●", "OK"),
        "done":   (fg("green"), "●", "OK"),
        "warn":   (fg("amber"), "◆", "REVISAR"),
        "review": (fg("amber"), "◆", "REVISAR"),
        "fail":   (fg("coral"), "●", "GAP"),
        "gap":    (fg("coral"), "●", "GAP"),
        "root":   (fg("coral"), "◈", ""),
        "info":   (fg("ice"),   "▸", ""),
        "":       (fg("dim"),   "▸", ""),
    }

    EL = "└─"   # last elbow
    TEE = "├─"  # branch elbow
    PIPE = "│"       # vertical guide
    ARR = "↳ "       # detail arrow

    title = data.get("title", "") or ""
    root = data.get("root", "") or title or "Decomposicao"
    summary = data.get("summary", "") or ""
    nodes = data.get("nodes", []) or []
    if not isinstance(nodes, list):
        nodes = []

    # ---- ROOT BANNER ----
    section("RAIZ")
    inner = W - 6
    label = trunc(root, inner - 4)
    print("     " + fg("coral") + "┌" + "─" * (inner - 2) + "┐" + RST)
    print("     " + fg("coral") + "│ " + RST
          + fg("ice") + BOLD + pad(label, inner - 4) + RST
          + fg("coral") + " │" + RST)
    print("     " + fg("coral") + "└┬" + "─" * (inner - 3) + "┘" + RST)
    print("     " + fg("dim") + " " + PIPE + RST)

    # ---- TREE ----
    blank()
    section("DECOMPOSICAO")

    n = len(nodes)
    for i, node in enumerate(nodes):
        if not isinstance(node, dict):
            node = {"name": str(node)}
        last = (i == n - 1)
        elbow = EL if last else TEE
        name = node.get("name", "") or ""
        detail = node.get("detail", "") or ""
        rawval = node.get("value", "")
        rawval = "" if rawval is None else rawval
        st = str(node.get("status", "") or "").lower()
        col, dot, badge = STAT.get(st, STAT[""])
        children = node.get("children", []) or []
        if not isinstance(children, list):
            children = []

        # If value merely echoes the status token, show the human badge instead.
        val = rawval
        if isinstance(val, str) and val.strip().lower() == st and badge:
            val = badge

        # prefix plain width: 1(space)+2(elbow)+1(space)+1(dot)+1(space) = 6
        prefix = ("     " + fg("dim") + " " + elbow + RST + " "
                  + col + dot + RST + " ")
        avail = (W - 5) - 6

        nshow, dots, vshow = fit_row(name, val, avail)
        if vshow:
            line = (prefix + fg("ice") + BOLD + nshow + RST + " "
                    + fg("dim") + dots + RST + " " + col + BOLD + vshow + RST)
        else:
            line = prefix + fg("ice") + BOLD + nshow + RST
            if badge and dwidth(nshow) < avail - dwidth(badge) - 3:
                lead = max(1, avail - dwidth(nshow) - dwidth(badge) - 2)
                line += " " + fg("dim") + "." * lead + RST
                line += " " + col + badge + RST
        print(line)

        guide = " " + PIPE + " " if not last else "   "

        if detail:
            dw = (W - 5) - dwidth(guide) - 4
            for j, dl in enumerate(wrap(detail, max(8, dw))):
                tick = ARR if j == 0 else "  "
                print("     " + fg("dim") + guide + RST + "  "
                      + fg("dim") + tick + RST + fg("white") + trunc(dl, dw) + RST)

        cn = len(children)
        for k, child in enumerate(children):
            if not isinstance(child, dict):
                child = {"name": str(child)}
            clast = (k == cn - 1)
            celbow = EL if clast else TEE
            cname = child.get("name", "") or ""
            crawval = child.get("value", "")
            crawval = "" if crawval is None else crawval
            cst = str(child.get("status", "") or "").lower()
            ccol, cdot, cbadge = STAT.get(cst, STAT[""])
            cval = crawval
            if isinstance(cval, str) and cval.strip().lower() == cst and cbadge:
                cval = cbadge
            cprefix = ("     " + fg("dim") + guide + RST
                       + fg("dim") + celbow + RST + " " + ccol + cdot + RST + " ")
            # child prefix plain width = dwidth(guide)+2(elbow)+1+1(dot)+1 = +5
            cused = dwidth(guide) + 2 + 1 + 1 + 1
            cavail = (W - 5) - cused
            cnshow, cdots, cvshow = fit_row(cname, cval, cavail)
            if cvshow:
                print(cprefix + fg("white") + cnshow + RST + " "
                      + fg("dim") + cdots + RST + " " + ccol + cvshow + RST)
            else:
                print(cprefix + fg("white") + cnshow + RST)

    # ---- SUMMARY / RESOLUTION ----
    if summary:
        blank()
        section("RESOLUCAO")
        first = True
        for ln in wrap(summary, W - 8):
            mark = fg("coral") + "▸" + RST if first else " "
            print("     " + mark + " " + fg("white") + trunc(ln, W - 8) + RST)
            first = False

# ============================ DISPATCH ============================
MODES = {
    "process": render_process,
    "pipeline": render_pipeline,
    "dashboard": render_dashboard,
    "timeline": render_timeline,
    "comparison": render_comparison,
    "tree": render_tree,
}

def _auto_mode(data):
    # escolhe um modo plausivel pelos campos presentes (com leve variacao)
    cands = []
    if data.get("stages"): cands.append("pipeline")
    if data.get("kpis") or data.get("bars"): cands.append("dashboard")
    if data.get("events"): cands.append("timeline")
    if data.get("antes") or data.get("depois"): cands.append("comparison")
    if data.get("nodes") or data.get("root"): cands.append("tree")
    if data.get("etapas"): cands.append("process")
    if not cands:
        cands = ["process"]
    return random.choice(cands)

def main():
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    # limita o tamanho das listas pra altura do cartao caber na janela (~monitor)
    CAPS = {"stages": 5, "events": 6, "nodes": 7, "kpis": 4, "bars": 5,
            "etapas": 5, "componentes": 6, "fluxo": 6, "impacto": 4,
            "antes": 6, "depois": 6, "antes_metricas": 4, "depois_metricas": 4,
            "metrics": 4}
    for k, lim in CAPS.items():
        if isinstance(data.get(k), list):
            data[k] = data[k][:lim]
    blank()
    title = f"  ⚙ {data.get('title', 'ia-rats · síntese da sessão')}"
    date = data.get("date", "")
    head = title + " " * max(1, W - dwidth(title) - dwidth(date) - 2) + date + "  "
    band(head, "coral", "navy")
    blank()
    mode = data.get("mode") or _auto_mode(data)
    fn = MODES.get(mode, render_process)
    try:
        fn(data)
    except Exception as e:
        section("ERRO AO RENDERIZAR")
        body(f"modo={mode}: {e}", "amber"); blank()
    print("  " + fg("coral") + "─" * W + RST)
    rod = data.get("rodape", "feito com Claude Code")
    if rod:
        print(f"  {fg('dim')}{rod}{RST}")
    blank()

if __name__ == "__main__":
    main()
