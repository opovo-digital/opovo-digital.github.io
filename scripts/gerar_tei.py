#!/usr/bin/env python3
"""Gera o TEI do N.º 1 de O Povo a partir do texto corrigido (txt) e das linhas do ALTO.

Entrada:  texto corrigido (um arquivo com blocos '===== OPOVO_NNN ====='),
          linhas do ALTO com coordenadas (alto_lines.json) e o alinhamento (map.json).
Saída:    opovo_n001.xml
Convenções seguidas (inspiradas no formato base do DTA):
  - <pb facs> por página, <cb n> por coluna, <lb n facs> por linha, ligada a uma <zone>;
  - hífen de fim de linha: <pc force="weak">-</pc><lb break="no"/> (hífen real: texto + <lb break="no"/>);
  - cabeçalho corrido e paginação: <fw type="header|pageNum" place="top|bottom">;
  - nota de rodapé no ponto da chamada, com @place="foot", @n e @facs (suas linhas têm zonas próprias);
  - aspecto tipográfico por @rendition, declarado em <tagsDecl>.
"""
import json, re, sys, html, os, argparse, difflib, unicodedata
from lxml import etree
CORR = []  # o texto da coordenadora (16/12/2026) já é a versão conferida no volume

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(description='Gera o TEI de um número de O Povo (esboço: N.º 1).')
ap.add_argument('--txt', default=os.path.join(HERE, '..', 'transcricoes', 'opovo_n001.txt'),
                help='transcrição conferida, com blocos "===== OPOVO_NNN ====="')
ap.add_argument('--alto', default=os.path.join(HERE, '..', 'ocr', 'alto'),
                help='pasta com o ALTO do Kraken de cada página (OPOVO_NNN.xml)')
ap.add_argument('--out', default=os.path.join(HERE, '..', 'textos', 'opovo_n001.xml'))
args = ap.parse_args()

TEI = 'http://www.tei-c.org/ns/1.0'
XML = 'http://www.w3.org/XML/1998/namespace'

raw = unicodedata.normalize('NFC', open(args.txt, encoding='utf-8').read())
lines = raw.split('\n')
T = {i + 1: (l if l.strip() else None) for i, l in enumerate(lines)}

# ---------- 0. linhas do ALTO e alinhamento com a transcrição ----------
gt, cur = {}, None
for i, l in enumerate(lines, 1):
    m = re.match(r'===== OPOVO_(\d{3})', l)
    if m: cur = m.group(1); gt[cur] = []; continue
    if cur: gt[cur].append((i, l))
PAGES = list(gt)

def alto_lines(fn):
    t = etree.parse(fn)
    pg = next(t.iter('{*}Page'))
    size = (int(float(pg.get('WIDTH'))), int(float(pg.get('HEIGHT'))))
    out = []
    for tl in t.iter('{*}TextLine'):
        s = ' '.join(x.get('CONTENT') for x in tl.iter('{*}String'))
        g = lambda k: int(float(tl.get(k)))
        out.append(dict(text=s, box=(g('HPOS'), g('VPOS'), g('HPOS') + g('WIDTH'), g('VPOS') + g('HEIGHT'))))
    return out, size

al, SIZE = {}, {}
for n in PAGES:
    al[n], SIZE[n] = alto_lines(os.path.join(args.alto, f'OPOVO_{n}.xml'))

def align(G, A):
    """Alinhamento monotônico (programação dinâmica) entre linhas transcritas e linhas do ALTO."""
    sim = lambda a, b: difflib.SequenceMatcher(None, a, b).ratio()
    m, k = len(G), len(A)
    S = [[sim(G[i][1], A[j]['text']) for j in range(k)] for i in range(m)]
    D = [[0.0] * (k + 1) for _ in range(m + 1)]; B = {}
    for i in range(1, m + 1):
        for j in range(1, k + 1):
            D[i][j], B[i, j] = max((D[i-1][j-1] + S[i-1][j-1], 'd'), (D[i-1][j], 'u'), (D[i][j-1], 'l'))
    res, i, j = {}, m, k
    while i > 0 and j > 0:
        b = B[i, j]
        if b == 'd':
            if S[i-1][j-1] > 0.4: res[G[i-1][0]] = j - 1
            i -= 1; j -= 1
        elif b == 'u': i -= 1
        else: j -= 1
    return res

mp = {}
for n in PAGES:
    for ln, j in align([(i, t) for i, t in gt[n] if t.strip()], al[n]).items():
        mp[str(ln)] = (n, j, None)

# ---------- 1. correções ----------
for ln, old, new, *_ in CORR:
    old = unicodedata.normalize('NFC', old); new = new and unicodedata.normalize('NFC', new)
    if new is None:
        T[ln] = None
        continue
    assert old in T[ln], (ln, old, T[ln])
    T[ln] = T[ln].replace(old, new, 1)

def page_of(ln):
    return mp[str(ln)][0] if str(ln) in mp else None

def zone_id(ln):
    if str(ln) not in mp: return None
    n, j, _ = mp[str(ln)]
    return f'OPOVO_{n}_z{j+1:03d}'

# ---------- 2. marcação em linha (escapada antes) ----------
def esc(s): return html.escape(s, quote=False)

INLINE = {}   # ln -> list of (texto, xml) substituições, aplicadas sobre o texto escapado
def sub(ln, a, b): INLINE.setdefault(ln, []).append((a, b))

P = lambda r, t: f'<persName ref="#{r}">{t}</persName>'
L = lambda r, t: f'<placeName ref="#{r}">{t}</placeName>'
O = lambda r, t: f'<orgName ref="#{r}">{t}</orgName>'
I = lambda t: f'<hi rendition="#it">{t}</hi>'

# cabeçalho do número
sub(2, 'N. 1.', '<num type="issue" value="1">N. 1.</num>')
sub(2, 'PIRATINI, SABBADO 1 DE SETEMBRO DE 1838.', L('pl_piratini', 'PIRATINI') + ', <date when="1838-09-01">SABBADO 1 DE SETEMBRO DE 1838</date>.')
sub(2, 'V. I.', '<num type="volume" value="1">V. I.</num>')
sub(8, 'Piratini', L('pl_piratini', 'Piratini'))
sub(16, 'PIRATINI', L('pl_piratini', 'PIRATINI'))
sub(16, 'TYPOGRAPHIA REPUBLICANA RIO-GRANDENSE', O('org_typographia', 'TYPOGRAPHIA REPUBLICANA RIO-GRANDENSE'))
sub(16, 'ANNO DE 1838', '<date when="1838">ANNO DE 1838</date>')
sub(15, 'Joven Italia', '<title ref="#bib_giovine_italia">Joven Italia</title>')
sub(31, 'Joven Italia', I('<title ref="#bib_giovine_italia">Joven Italia</title>'))
sub(32, 'Europa', L('pl_europa', 'Europa'))
# pág. 2
sub(108, 'Edu-', '<hi rendition="#it">Edu-')
sub(109, 'cador', 'cador</hi>')
sub(142, 'Rio-Grandenses', 'Rio-Grandenses')
for ln in (168, 192, 207):
    sub(ln, 'Francisco Xavier Ferreira', P('pers_ferreira', 'Francisco Xavier Ferreira'))
sub(170, 'Vil-', '<placeName ref="#pl_villegaignon"><choice><sic>Vil-')
sub(171, 'leganignon', 'leganignon</sic><corr resp="#claude" cert="high">Villegaignon</corr></choice></placeName>')
sub(176, 'Brasil', L('pl_brasil', 'Brasil'))
sub(183, 'Brazil', L('pl_brasil', 'Brazil'))
sub(192, 'Brasil', L('pl_brasil', 'Brasil'))
sub(200, '20 de Setembro', '<date when="1835-09-20">20 de Setembro</date>')
sub(202, 'Santa Causa da Independencia e Liber-', '<hi rendition="#it">Santa Causa da Independencia e Liber-')
sub(203, 'dade Nacional', 'dade Nacional</hi>')
sub(205, 'Porto Alegre', L('pl_porto_alegre', 'Porto Alegre'))
sub(206, '15 de Junho de 1836', '<date when="1836-06-15">15 de Junho de 1836</date>')
sub(222, 'Habeas Corpus', '<foreign xml:lang="la">Habeas Corpus</foreign>')
# pág. 3
sub(234, 'Rio de Janeiro', L('pl_rio_janeiro', 'Rio de Janeiro'))
sub(239, 'Hospital do Campo', '<placeName ref="#pl_hospital_campo_honra">Hospital do Campo')
sub(240, 'da Honra', 'da Honra</placeName>')
sub(246, 'praia de D. Manoel', L('pl_praia_d_manoel', 'praia de D. Manoel'))
sub(247, 'fortaleza de Santa Cruz', L('pl_fortaleza_santa_cruz', 'fortaleza de Santa Cruz'))
sub(260, 'Fortaleza da Santa Cruz', L('pl_fortaleza_santa_cruz', 'Fortaleza da Santa Cruz'))
for ln in (263, 275, 297):
    sub(ln, 'Villegaignon', L('pl_villegaignon', 'Villegaignon'))
sub(282, 'Meirelles', P('pers_meirelles', 'Meirelles'))
sub(282, 'Jacinto', P('pers_jacinto', 'Jacinto'))
sub(287, 'Ferreira', P('pers_ferreira', 'Ferreira'))
sub(288, 'Humanidade', I('Humanidade'))
sub(298, 'Xavier Ferreira', P('pers_ferreira', 'Xavier Ferreira'))
sub(299, 'Cadéa do Aljube', L('pl_aljube', 'Cadéa do Aljube'))
sub(319, 'Francisco Xavier Ferreira', P('pers_ferreira', 'Francisco Xavier Ferreira'))
sub(320, 'Ville-', '<placeName ref="#pl_villegaignon">Ville-')
sub(321, 'gaignon', 'gaignon</placeName>')
sub(325, 'Chagas', P('pers_chagas', 'Chagas'))
sub(326, 'Calmóes', P('pers_calmon', 'Calmóes'))
sub(326, 'Vasconcellos', P('pers_vasconcellos', 'Vasconcellos'))
sub(326, 'Torres', P('pers_torres', 'Torres'))
sub(331, 'Ferreira', I(P('pers_ferreira', 'Ferreira')))
sub(332, 'Jeronimo Gomes Jar-', '<hi rendition="#it"><persName ref="#pers_jardim">Jeronimo Gomes Jar-')
sub(333, 'dim, e Francisco Antonio d’Avila. (*):', 'dim</persName>, e <persName ref="#pers_avila">Francisco Antonio d’Avila</persName></hi>. @@NOTA@@:')
sub(335, 'Humanidade', I('Humanidade'))
# nota
sub(340, '(*) ', '')
sub(340, 'Francisco Antonio de Avila', P('pers_avila', 'Francisco Antonio de Avila'))
sub(341, 'Outubro de 1836', '<date when="1836-10">Outubro de 1836</date>')
sub(343, '20 de Setembro de 1837', '<date when="1837-09-20">20 de Setembro de 1837</date>')
sub(345, 'Jeronimo Gomes Jardim', P('pers_jardim', 'Jeronimo Gomes Jardim'))
sub(345, '6 de Setem-', '<date when="1836-09-06">6 de Setem-')
sub(346, 'bro de 1836', 'bro de 1836</date>')
sub(347, 'Saó Leopoldo', L('pl_sao_leopoldo', 'Saó Leopoldo'))
sub(349, 'Porto Alegre', L('pl_porto_alegre', 'Porto Alegre'))
# pág. 4
sub(375, 'Rio de Janeiro', L('pl_rio_janeiro', 'Rio de Janeiro'))
sub(376, '29 de Maio do corrente anno', '<date when="1838-05-29" cert="medium">29 de Maio do corrente anno</date>')
sub(384, 'Rio-Grande', L('pl_rio_grande', 'Rio-Grande'))
sub(387, 'Bahia', L('pl_bahia', 'Bahia'))
sub(388, 'Brazil', L('pl_brasil', 'Brazil'))
sub(389, 'José Clemente Pereira', P('pers_pereira', 'José Clemente Pereira'))
sub(392, 'Calmaó', P('pers_calmon', 'Calmaó'))
sub(394, 'Vasconcellos', P('pers_vasconcellos', 'Vasconcellos'))
sub(398, 'Bahia', L('pl_bahia', 'Bahia'))
sub(409, 'O Exercito Re-', '<orgName ref="#org_exercito">O Exercito Re-')
sub(410, 'publicano Rio Grandense', 'publicano Rio Grandense</orgName>')
sub(411, 'Brasil', L('pl_brasil', 'Brasil'))
sub(415, 'Sebastiaó Barreto', P('pers_barreto', 'Sebastiaó Barreto'))
sub(421, 'Rio-Grande', '<placeName ref="#pl_rio_grande" cert="low">Rio-Grande</placeName>')
sub(438, 'Bahia', L('pl_bahia', 'Bahia'))
sub(438, 'Pernambuco', L('pl_pernambuco', 'Pernambuco'))
sub(441, 'Calmaó', P('pers_calmon', 'Calmaó'))
sub(451, 'Rio Gran-', '<placeName ref="#pl_rio_grande">Rio Gran-')
sub(452, 'de ;', 'de</placeName> ;')
sub(453, 'Brasil', L('pl_brasil', 'Brasil'))
sub(461, 'Zambeccari', P('pers_zambeccari', 'Zambeccari'))
sub(463, 'Santa Cruz', L('pl_fortaleza_santa_cruz', 'Santa Cruz'))
sub(470, 'Rio-Grande', L('pl_rio_grande', 'Rio-Grande'))
sub(472, 'Marques Lisbóa', P('pers_lisboa', 'Marques Lisbóa'))
sub(473, 'Parlamentar', '<title ref="#bib_parlamentar">Parlamentar</title>')
sub(474, 'Piratini', L('pl_piratini', 'Piratini'))
sub(474, 'Typographia Republicana Rio-Grandense', O('org_typographia', 'Typographia Republicana Rio-Grandense'))


# erros tipográficos do jornal, confirmados no volume pela coordenadora (16/12/2026)
# (linha, trecho no texto, forma impressa, correção proposta)
SIC = [
 (42, 'salvacáo', 'salvacáo', 'salvaçáo'),
 (64, 'todes', 'todes', 'todas'),
 (64, 'naó so', 'so', 'se'),
 (78, 'couseguil-a', 'couseguil-a', 'conseguil-a'),
 (96, 'confiá', 'confiá', 'confia'),
 (104, 'venarada', 'venarada', 'venerada'),
 (124, 'letigios', 'letigios', 'litigios'),
 (132, 'verdadadeira', 'verdadadeira', 'verdadeira'),
 (176, 'narrar áo', 'áo', 'ao'),
 (200, 'é revoluçaó', 'é', 'á'),
 (265, 'baixamento', 'baixamento', 'baixamente'),
 (268, 'acconteceou', 'acconteceou', 'acconteceu'),
 (270, 'soccoros', 'soccoros', 'soccorros'),
 (270, 'necesserios', 'necesserios', 'necessarios'),
 (272, 'chegaveó', 'chegaveó', 'chegavaó'),
 (280, 'cenhecer', 'cenhecer', 'conhecer'),
 (287, 'afim da', 'da', 'de'),
 (309, 'Fotaleza', 'Fotaleza', 'Fortaleza'),
 (315, 'tironos', 'tironos', 'tiranos'),
 (316, 'Brosileiros', 'Brosileiros', 'Brasileiros'),
 (323, 'presioneiro', 'presioneiro', 'prisioneiro'),
 (332, 'enterno', 'enterno', 'eterno'),
 (351, 'do especiosa', 'especiosa', 'especioso'),
 (365, 'licóes', 'licóes', 'liçóes'),
 (379, 'uos correios', 'uos', 'nos'),
 (455, 'recorsos', 'recorsos', 'recursos'),
]
for ln, ctx, sic_, corr in SIC:
    new = ctx.replace(sic_, f'<choice><sic>{sic_}</sic><corr resp="#claude" cert="high">{corr}</corr></choice>', 1)
    sub(ln, ctx, new)

# hífens reais em fim de linha (não são quebra de palavra)
REAL_HYPHEN = {7, 79, 269}
# fim de linha que continua a palavra sem hífen impresso
BREAK_NO_HYPHEN = {359}
# 'indepen.' (131): o hífen saiu como ponto na impressão
DOT_HYPHEN = {131}

RUNNING_QUOTE = set(range(18, 30))   # linhas com aspas de citação no início

def line_xml(ln, nxt_breaks):
    """Devolve (xml da linha, quebra) — quebra 'no' se a palavra continua na próxima linha."""
    s = T[ln]
    pre = ''
    if ln in RUNNING_QUOTE and s.startswith('"'):
        s = s[1:]
        pre = '<pc type="quote" subtype="running">"</pc>'
    x = esc(s)
    for a, b in INLINE.get(ln, []):
        a2 = esc(a)
        assert a2 in x, (ln, a, x)
        x = x.replace(a2, b, 1)
    brk = None
    if ln in BREAK_NO_HYPHEN:
        brk = 'no'
    elif s.endswith('-') and ln not in REAL_HYPHEN:
        assert x.endswith('-'), (ln, x)
        x = x[:-1] + '<pc force="weak">-</pc>'; brk = 'no'
    elif s.endswith('-'):
        brk = 'no'
    elif ln in DOT_HYPHEN:
        assert x.endswith('.'), (ln, x)
        x = x[:-1] + '<pc force="weak">.</pc>'; brk = 'no'
    return pre + x, brk

# ---------- 3. estrutura: geometria (colunas e parágrafos) ----------
def box(ln):
    n, j, _ = mp[str(ln)]
    return al[n][j]['box']

def column(ln):
    n = page_of(ln)
    W = SIZE[n][0]
    return 2 if box(ln)[0] > W * 0.40 else 1

def indented(ln, colmin=None):
    """Recuo medido contra a mediana das linhas vizinhas da mesma coluna (robusto a página inclinada)."""
    n = page_of(ln); c = column(ln)
    viz = []
    for d in range(-5, 6):
        l2 = ln + d
        if d == 0 or str(l2) not in mp or T.get(l2) is None: continue
        if page_of(l2) == n and column(l2) == c: viz.append(box(l2)[0])
    if not viz: return False
    viz.sort(); ref = viz[len(viz)//2]
    return box(ln)[0] - ref > SIZE[n][0] * 0.0045

# ---------- 4. montar o XML como texto ----------
out = []
lbn = {}       # número da linha na página
def lb(ln, brk_prev):
    n = page_of(ln)
    lbn[n] = lbn.get(n, 0) + 1
    z = zone_id(ln)
    b = ' break="no"' if brk_prev == 'no' else ''
    f = f' facs="#{z}"' if z else ''
    return f'<lb n="{lbn[n]}"{f}{b}/>'

state = {'brk': None, 'col': None, 'page': None}

def page_break(n, pnum):
    state['page'] = n; state['col'] = None
    return f'<pb n="{pnum}" facs="#OPOVO_{n}"/>'

def fw(ln, typ, place, rend=None):
    r = f' rendition="{rend}"' if rend else ''
    z = zone_id(ln)
    f = f' facs="#{z}"' if z else ''
    return f'<fw type="{typ}" place="{place}"{f}{r}>{esc(T[ln])}</fw>'

def emit_lines(lns, cols=True):
    """Linhas corridas de um bloco, com <cb/> quando muda a coluna."""
    s = ''
    for ln in lns:
        if T.get(ln) is None: continue
        if cols:
            c = column(ln)
            if c != state['col']:
                s += f'<cb n="{c}"/>'
                state['col'] = c
        x, brk = line_xml(ln, None)
        s += lb(ln, state['brk']) + x
        if brk is None: s += '\n'
        state['brk'] = brk
    return s

def paragraphs(lns, special=None):
    """Divide em <p> pelo recuo da primeira linha (por página/coluna)."""
    special = special or {}
    groups, cur = [], []
    mins = {}
    for ln in lns:
        if T.get(ln) is None: continue
        if str(ln) not in mp: continue
        k = (page_of(ln), column(ln))
        mins.setdefault(k, min(box(l)[0] for l in lns if str(l) in mp and T.get(l) is not None and (page_of(l), column(l)) == k))
    for ln in lns:
        if T.get(ln) is None: continue
        k = (page_of(ln), column(ln))
        new = indented(ln, mins[k]) and state_prev_complete(cur)
        if ln in special.get('force_new', ()): new = True
        if ln in special.get('force_cont', ()): new = False
        if new and cur:
            groups.append(cur); cur = []
        cur.append(ln)
    if cur: groups.append(cur)
    return groups

def state_prev_complete(cur):
    if not cur: return True
    last = T[cur[-1]]
    return not last.endswith('-')

# ---- página 1 ----
o = []
o.append(page_break('015', 1))
o.append('<titlePage type="masthead">')
o.append('<docEdition rendition="#c">' + emit_lines([2], cols=False) + '</docEdition>')
o.append('<milestone unit="rule" rendition="#rule"/>')
o.append('<docTitle><titlePart type="main" rendition="#c #title">O POVO.</titlePart>')
o.append('<titlePart type="sub" rendition="#c #it #caps">' + emit_lines([4], cols=False) + '</titlePart></docTitle>')
o.append('<milestone unit="rule" rendition="#rule"/>')
state['col'] = None
o.append('<docImprint rendition="#box">' + emit_lines(range(6, 11)) + '</docImprint>')
o.append('<epigraph rendition="#it"><cit><quote>' + emit_lines(range(11, 15)) + '</quote><bibl rendition="#right">' + emit_lines([15]) + '</bibl></cit></epigraph>')
o.append('<docImprint rendition="#c #caps #span">' + emit_lines([16], cols=False) + '</docImprint>')
o.append('<milestone unit="rule" rendition="#rule"/>')
o.append('</titlePage>')
front = '\n'.join(o)

o = []
state['col'] = None
o.append('<div type="article" subtype="prospectus">')
o.append('<head rendition="#c #spaced">' + emit_lines([17]) + '</head>')
o.append('<p><quote rendition="#runningQuotes">' + emit_lines(range(18, 31)) + '</quote></p>')
for g in paragraphs(list(range(31, 97))):
    o.append('<p>' + emit_lines(g) + '</p>')
o.append(fw(97, 'pageNum', 'bottom', '#c'))
# ---- página 2 ----
o.append(page_break('016', 2))
o.append(fw(99, 'pageNum', 'top-left'))
o.append('<fw type="header" place="top" rendition="#c #spaced">O POVO.</fw>')
for g in paragraphs(list(range(101, 154))):
    o.append('<p>' + emit_lines(g) + '</p>')
o.append('</div>')
o.append('<milestone unit="rule" rendition="#rule"/>')
o.append('<div type="section" subtype="necrology">')
o.append('<head rendition="#c #spaced">' + emit_lines([155]) + '</head>')
# parágrafos da Necrologia (atravessam as págs. 2–4); a nota entra no ponto da chamada
body_lines = list(range(156, 224)) + ['PB3'] + list(range(228, 339)) + ['PB4'] + list(range(358, 373))
paras, cur = [], []
lines_only = [l for l in body_lines if isinstance(l, int) and T.get(l) is not None and l not in range(340, 353)]
mins = {}
for l in lines_only:
    k = (page_of(l), column(l)); mins.setdefault(k, []).append(box(l)[0])
mins = {k: min(v) for k, v in mins.items()}
for l in body_lines:
    if not isinstance(l, int):
        cur.append(l); continue
    if T.get(l) is None or l in range(340, 353): continue
    k = (page_of(l), column(l))
    new = indented(l, mins[k]) and (not cur or not any(isinstance(x, int) for x in cur) or not T[[x for x in cur if isinstance(x, int)][-1]].endswith('-'))
    if new and any(isinstance(x, int) for x in cur):
        paras.append(cur); cur = []
    cur.append(l)
paras.append(cur)

def nota():
    s = '<note place="foot" n="(*)" xml:id="n001_nota1" rendition="#it">'
    saved = state['col']
    s += '<milestone unit="rule" rendition="#rule"/>'
    for g in [list(range(340, 353))]:
        s += emit_lines(g, cols=False)
    s += '</note>'
    state['col'] = saved
    return s

for g in paras:
    s = '<p>'
    for l in g:
        if l == 'PB3':
            s += fw(224, 'pageNum', 'bottom', '#c') + page_break('017', 3) + \
                 '<fw type="header" place="top" rendition="#c #spaced"' + (f' facs="#{zone_id(226)}"' if zone_id(226) else '') + '>O POVO.</fw>' + fw(227, 'pageNum', 'top-right')
        elif l == 'PB4':
            s += fw(353, 'pageNum', 'bottom', '#c') + page_break('018', 4) + fw(356, 'pageNum', 'top-left') + \
                 '<fw type="header" place="top" rendition="#c #spaced"' + (f' facs="#{zone_id(357)}"' if zone_id(357) else '') + '>O POVO.</fw>'
        else:
            s += emit_lines([l])
    s += '</p>'
    if '@@NOTA@@' in s:
        s = s.replace('@@NOTA@@', nota())
    if l == 372 or 372 in g:
        s = s.replace('<p>', '<p rendition="#c">', 1)
    o.append(s)
o.append('</div>')
o.append('<milestone unit="rule" rendition="#rule"/>')
# Exterior
o.append('<div type="section" subtype="foreign">')
o.append('<head rendition="#c #spaced">' + emit_lines([374]) + '</head>')
o.append('<div type="article" subtype="letter">')
o.append('<head type="sub" rendition="#c #it">' + emit_lines([375, 376]) + '</head>')
for g in paragraphs(list(range(377, 467))):
    o.append('<p>' + emit_lines(g) + '</p>')
o.append('</div></div>')
o.append('<milestone unit="rule" rendition="#rule"' + (f' facs="#{zone_id(467)}"' if zone_id(467) else '') + '/>')
o.append('<div type="section" subtype="news">')
o.append('<head rendition="#c #spaced">' + emit_lines([468]) + '</head>')
o.append('<p>' + emit_lines(range(469, 473)) + '</p>')
o.append('<bibl rendition="#right #it">' + emit_lines([473]) + '</bibl>')
o.append('</div>')
body = '\n'.join(o)

o = []
o.append('<milestone unit="rule" rendition="#rule"/>')
o.append('<div type="colophon"><p rendition="#c #it">' + emit_lines([474]) + '</p></div>')
o.append(fw(475, 'pageNum', 'bottom', '#c'))
back = '\n'.join(o)

# ---------- 5. facsimile ----------
fac = ['<facsimile>']
for n in PAGES:
    W, H = SIZE[n]
    fac.append(f'<surface xml:id="OPOVO_{n}" ulx="0" uly="0" lrx="{W}" lry="{H}">')
    fac.append(f'<graphic url="OPOVO_{n}.tif" width="{W}px" height="{H}px"/>')
    for j, a in enumerate(al[n]):
        x0, y0, x1, y1 = a['box']
        fac.append(f'<zone xml:id="OPOVO_{n}_z{j+1:03d}" type="line" ulx="{x0}" uly="{y0}" lrx="{x1}" lry="{y1}"/>')
    fac.append('</surface>')
fac.append('</facsimile>')
facsimile = '\n'.join(fac)

header = open(os.path.join(HERE, 'header.xml'), encoding='utf-8').read()
doc = f'''<?xml version="1.0" encoding="UTF-8"?>
<?xml-model href="https://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng" type="application/xml" schematypens="http://relaxng.org/ns/structure/1.0"?>
<TEI xmlns="{TEI}" xml:id="opovo_n001" xml:lang="pt">
{header}
{facsimile}
<text>
<front>
{front}
</front>
<body>
{body}
</body>
<back>
{back}
</back>
</text>
</TEI>
'''

REMAP = {
 'pers_ferreira':'pes:francisco_xavier_ferreira','pers_avila':'pes:francisco_antonio_avila','pers_jardim':'pes:jeronimo_gomes_jardim',
 'pers_pereira':'pes:jose_clemente_pereira','pers_vasconcellos':'pes:vasconcellos','pers_calmon':'pes:calmon','pers_torres':'pes:torres',
 'pers_chagas':'pes:francisco_chagas_santos','pers_meirelles':'pes:meirelles_medico','pers_jacinto':'pes:jacinto_medico',
 'pers_barreto':'pes:marechal_barreto','pers_zambeccari':'pes:zambeccari','pers_lisboa':'pes:marques_lisboa',
 'pl_piratini':'lug:piratini','pl_europa':'lug:europa','pl_brasil':'lug:brasil','pl_rio_grande':'lug:rio_grande_sul',
 'pl_rio_janeiro':'lug:rio_de_janeiro','pl_porto_alegre':'lug:porto_alegre','pl_bahia':'lug:bahia','pl_pernambuco':'lug:pernambuco',
 'pl_sao_leopoldo':'lug:sao_leopoldo','pl_fortaleza_santa_cruz':'lug:fortaleza_santa_cruz','pl_villegaignon':'lug:fortaleza_villegaignon',
 'pl_aljube':'lug:cadeia_aljube','pl_hospital_campo_honra':'lug:hospital_campo_honra','pl_praia_d_manoel':'lug:praia_d_manoel',
 'org_typographia':'org:typographia_republicana','org_exercito':'org:exercito_farroupilha',
 'org_periodico_povo':'org:periodico_povo','bib_giovine_italia':'org:giovine_italia','bib_parlamentar':'org:o_parlamentar',
}
CERT_LOW = {'pes:francisco_chagas_santos','pes:calmon','pes:torres'}
def remap(doc):
    for old, new in REMAP.items():
        c = ' cert="low"' if new in CERT_LOW else ''
        doc = doc.replace(f'ref="#{old}"', f'ref="{new}"{c}')
    return doc
doc = remap(doc)
root = etree.fromstring(doc.encode('utf-8'))

# ---------- 6. camada atualizada (subconjunto seguro de regularizações) ----------
REG = {
    'naó': 'não', 'naò': 'não', 'náo': 'não', 'nao': 'não',
    'saó': 'são', 'saò': 'são', 'entaó': 'então', 'entáo': 'então',
    'taó': 'tão', 'maó': 'mão', 'maós': 'mãos', 'he': 'é',
    'hum': 'um', 'huma': 'uma', 'humas': 'umas',
}
def reg_word(w):
    lw = w.lower()
    r = None
    if lw in REG: r = REG[lw]
    elif re.search(r'ç[aá][óòo]$', lw) and len(lw) > 4: r = re.sub(r'ç[aá][óòo]$', 'ção', lw)
    elif re.search(r'ç[óo][eé]s$', lw): r = re.sub(r'ç[óo][eé]s$', 'ções', lw)
    elif lw in ('cidadaó', 'cidadaós'): r = lw.replace('aó', 'ão')
    if r is None or r == lw: return None
    if w[0].isupper(): r = r[0].upper() + r[1:]
    if w.isupper(): r = r.upper()
    return r

WORD = re.compile(r"[A-Za-zÀ-ÿ]+")
SKIP = {f'{{{TEI}}}{t}' for t in ('fw', 'num', 'pc', 'orig', 'reg', 'choice', 'zone', 'graphic', 'facsimile', 'teiHeader', 'standOff')}
E = lambda t: etree.Element(f'{{{TEI}}}{t}')

def wrap(parent, attr, text, next_is_weakbreak, prev_is_breakno):
    """Divide 'text' em pedaços e devolve lista [str|Element] com <choice> nas palavras regularizáveis."""
    res, pos = [], 0
    ms = list(WORD.finditer(text))
    for i, m in enumerate(ms):
        w = m.group()
        if i == 0 and prev_is_breakno and m.start() == 0: continue
        if i == len(ms) - 1 and next_is_weakbreak and m.end() == len(text): continue
        r = reg_word(w)
        if not r: continue
        res.append(text[pos:m.start()])
        ch = E('choice'); oo = E('orig'); oo.text = w; rr = E('reg'); rr.text = r
        ch.append(oo); ch.append(rr)
        res.append(ch); pos = m.end()
    res.append(text[pos:])
    return res

def is_breakno(el):
    return el is not None and el.tag == f'{{{TEI}}}lb' and el.get('break') == 'no'
def is_weak(el):
    return el is not None and el.tag == f'{{{TEI}}}pc' and el.get('force') == 'weak'

body_el = root.find(f'{{{TEI}}}text')
def process(el):
    if el.tag in SKIP or not isinstance(el.tag, str): return
    for ch in list(el):
        process(ch)
    # text
    if el.text:
        first = el[0] if len(el) else None
        parts = wrap(el, 'text', el.text, is_weak(first), False)
        if len(parts) > 1:
            el.text = parts[0]
            idx = 0
            for p_ in parts[1:]:
                if isinstance(p_, str):
                    if idx == 0: el.text += p_
                    else: el[idx - 1].tail = (el[idx - 1].tail or '') + p_
                else:
                    el.insert(idx, p_); idx += 1
    for ch in list(el):
        if ch.tail and ch.tag not in (f'{{{TEI}}}zone',):
            nxt = ch.getnext()
            parts = wrap(el, 'tail', ch.tail, is_weak(nxt), is_breakno(ch))
            if len(parts) > 1:
                ch.tail = parts[0]
                anchor = ch
                for p_ in parts[1:]:
                    if isinstance(p_, str):
                        anchor.tail = (anchor.tail or '') + p_
                    else:
                        anchor.addnext(p_); anchor = p_
                        anchor.tail = ''
process(body_el)

os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
etree.ElementTree(root).write(args.out, encoding='UTF-8', xml_declaration=True, pretty_print=False)
print('ok')
