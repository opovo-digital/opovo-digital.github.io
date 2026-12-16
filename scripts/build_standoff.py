#!/usr/bin/env python3
"""Gera os arquivos de entidades (standoff) de O Povo, um por tipo, alinhados à Varela Digital."""
import html, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'standoff')
os.makedirs(OUT, exist_ok=True)
VD = 'https://carlamenegat.github.io/VarelaDigital/'
E = lambda s: html.escape(s, quote=True)

# (id, nome normalizado, formas impressas, idnos [(type,url)], sameAs Varela (path) ou None, nota, resp, cert)
PESSOAS = [
 ('francisco_xavier_ferreira', 'Francisco Xavier Ferreira', ['Francisco Xavier Ferreira', 'Xavier Ferreira', 'Ferreira'], [], None,
  'Objeto da Necrologia do N.º 1: preso após a reação de 15 de junho de 1836 em Porto Alegre, morto na Fortaleza de Villegaignon (Rio de Janeiro) em 1838, segundo o jornal. Identificação externa a pesquisar.', '#claude', 'high'),
 ('francisco_antonio_avila', 'Francisco Antonio de Avila', ['Francisco Antonio d’Avila', 'Francisco Antonio de Avila'], [], None,
  'Segundo a nota do N.º 1: preso em outubro de 1836, morto a bordo de uma canhoneira em 20 de setembro de 1837.', '#claude', 'high'),
 ('jeronimo_gomes_jardim', 'Jeronimo Gomes Jardim', ['Jeronimo Gomes Jardim'], [], None,
  'Segundo a nota do N.º 1: preso em 6 de setembro de 1836 após render a Colônia de São Leopoldo. Não confundir com José Gomes de Vasconcelos Jardim (gomes_jardim, na Varela Digital).', '#claude', 'high'),
 ('jose_clemente_pereira', 'José Clemente Pereira', ['José Clemente Pereira'], [], None,
  'Citado na carta do Rio de Janeiro (N.º 1) como "portuguez" à frente dos que governam o Brasil. Identificadores externos a acrescentar.', '#claude', 'high'),
 ('vasconcellos', 'Vasconcellos', ['Vasconcellos'], [], None,
  'Ministro citado no N.º 1 ("o Ministerio, á frente do qual está o perfido e corrupto Vasconcellos"). Hipótese: Bernardo Pereira de Vasconcelos — a confirmar.', '#claude', 'medium'),
 ('calmon', 'Calmaó', ['Calmaó', 'Calmóes'], [], None,
  'Citado no N.º 1 como "outra influencia" no governo imperial e como comandante de uma coluna. Hipótese: Miguel Calmon du Pin e Almeida (ministro) — a confirmar; as duas menções podem não ser a mesma pessoa.', '#claude', 'low'),
 ('torres', 'Torres', ['Torres'], [], None,
  'Citado com "os Calmóes, Vasconcellos" (N.º 1). Identificação a fazer.', '#claude', 'low'),
 ('francisco_chagas_santos', 'Francisco das Chagas Santos', ['Chagas'], [('wikidata', 'https://www.wikidata.org/wiki/Q8962587')], 'person/francisco_chagas_santos',
  '"o General Chagas", Comandante das Armas no Rio de Janeiro segundo o N.º 1. Identificação com a entrada da Varela Digital a confirmar.', '#claude', 'low'),
 ('meirelles_medico', 'Meirelles', ['Meirelles'], [], None,
  'Médico ("os Doutores Meirelles e Jacinto", N.º 1). Identificação a fazer.', '#claude', 'low'),
 ('jacinto_medico', 'Jacinto', ['Jacinto'], [], None,
  'Médico ("os Doutores Meirelles e Jacinto", N.º 1). Identificação a fazer.', '#claude', 'low'),
 ('marechal_barreto', 'Sebastião Barreto Pereira Pinto', ['Sebastiaó Barreto'],
  [('wikidata', 'https://www.wikidata.org/wiki/Q10369073'), ('viaf', 'https://viaf.org/en/viaf/9947173669188307660004')], 'person/marechal_barreto',
  'Comandante imperial; o N.º 1 noticia sua derrota.', '#claude', 'high'),
 ('zambeccari', 'Tito Livio Zambeccari', ['Zambeccari'],
  [('wikidata', 'https://www.wikidata.org/wiki/Q3529584'), ('viaf', 'https://viaf.org/en/viaf/67521090')], 'person/zambeccari',
  'Preso na Fortaleza de Santa Cruz segundo o N.º 1.', '#claude', 'high'),
 ('marques_lisboa', 'Marques Lisbóa', ['Marques Lisbóa'], [], None,
  'Nomeado comandante das forças navais na Província do Rio Grande (N.º 1). Hipótese: Joaquim Marques Lisboa — a confirmar.', '#claude', 'medium'),
]
LUGARES = [
 ('piratini', 'Piratini', ['Piratini', 'PIRATINI'], [('geonames', 'https://www.geonames.org/3453524/piratini.html')], 'place/piratini', '-31.4474 -53.0963', 'Primeira capital da República Rio-Grandense; local de publicação de O Povo até o N.º 45.', '#claude', 'high'),
 ('europa', 'Europa', ['Europa'], [], None, None, '', '#claude', 'high'),
 ('brasil', 'Brasil', ['Brasil', 'Brazil'], [('geonames', 'https://www.geonames.org/3469034/brazil.html')], 'place/brasil', '-10 -55', 'Império do Brasil.', '#claude', 'high'),
 ('rio_grande_sul', 'Rio Grande do Sul', ['Rio-Grande', 'Rio Grande'], [('geonames', 'https://www.geonames.org/3451133/rio-grande-do-sul.html')], 'place/rio_grande_sul', None, 'A Província. Em "Barcos de Rio-Grande" (N.º 1) pode ser o porto de Rio Grande (rio_grande na Varela Digital).', '#claude', 'high'),
 ('rio_de_janeiro', 'Rio de Janeiro', ['Rio de Janeiro'], [('geonames', 'https://www.geonames.org/3451190/rio-de-janeiro.html')], 'place/rio_de_janeiro', None, 'Capital do Império.', '#claude', 'high'),
 ('porto_alegre', 'Porto Alegre', ['Porto Alegre'], [('geonames', 'https://www.geonames.org/3452925/porto-alegre.html')], 'place/porto_alegre', None, '', '#claude', 'high'),
 ('bahia', 'Bahia', ['Bahia'], [], None, None, 'Província.', '#claude', 'high'),
 ('pernambuco', 'Pernambuco', ['Pernambuco'], [], None, None, 'Província.', '#claude', 'high'),
 ('sao_leopoldo', 'São Leopoldo', ['Saó Leopoldo'], [('geonames', 'https://www.geonames.org/3448622/sao-leopoldo.html')], 'place/sao_leopoldo', None, '"Colonia de Saó Leopoldo".', '#claude', 'high'),
 ('fortaleza_santa_cruz', 'Fortaleza de Santa Cruz', ['fortaleza de Santa Cruz', 'Fortaleza da Santa Cruz', 'Santa Cruz'], [], None, None, 'Fortaleza da barra do Rio de Janeiro, usada como prisão. Não confundir com santa_cruz (Santa Cruz do Sul) da Varela Digital.', '#claude', 'high'),
 ('fortaleza_villegaignon', 'Fortaleza de Villegaignon', ['Villegaignon', 'Vil-leganignon', 'Ville-gaignon'], [], None, None, 'Fortaleza na baía de Guanabara, usada como prisão.', '#claude', 'high'),
 ('cadeia_aljube', 'Cadeia do Aljube', ['Cadéa do Aljube'], [], None, None, 'Prisão no Rio de Janeiro.', '#claude', 'high'),
 ('hospital_campo_honra', 'Hospital do Campo da Honra', ['Hospital do Campo da Honra'], [], None, None, 'Rio de Janeiro.', '#claude', 'medium'),
 ('praia_d_manoel', 'Praia de D. Manoel', ['praia de D. Manoel'], [], None, None, 'Rio de Janeiro.', '#claude', 'medium'),
]
ORGS = [
 ('periodico_povo', 'periodical', 'O Povo', ['O POVO'], [('wikidata', 'https://www.wikidata.org/wiki/Q10339599')], 'org/periodico_povo', 'O próprio jornal.', '#claude', 'high'),
 ('typographia_republicana', 'printingHouse', 'Typographia Republicana Rio-Grandense', ['TYPOGRAPHIA REPUBLICANA RIO-GRANDENSE', 'Typographia Republicana Rio-Grandense'], [], None, 'Tipografia oficial da República Rio-Grandense, em Piratini.', '#claude', 'high'),
 ('exercito_farroupilha', 'military', 'Exército Republicano Rio-Grandense', ['Exercito Republicano Rio Grandense'], [], 'org/exercito_farroupilha', '', '#claude', 'high'),
 ('giovine_italia', 'periodical', 'Joven Italia', ['Joven Italia'], [], None, 'Citada como "folheto que se imprime na Europa", Vol. V (epígrafe e Prospecto do N.º 1). Hipótese: La Giovine Italia, de Giuseppe Mazzini — a confirmar.', '#claude', 'medium'),
 ('o_parlamentar', 'periodical', 'O Parlamentar', ['Parlamentar'], [], None, 'Periódico citado como fonte de notícia no N.º 1. A identificar.', '#claude', 'low'),
]

HEAD = '''<?xml version="1.0" encoding="UTF-8"?>
<?xml-model href="https://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng" type="application/xml" schematypens="http://relaxng.org/ns/structure/1.0"?>
<TEI xmlns="http://www.tei-c.org/ns/1.0" xml:lang="pt-BR">
  <teiHeader>
    <fileDesc>
      <titleStmt>
        <title>O Povo – Edição Digital Acadêmica — Standoff de {titulo}</title>
        <respStmt>
          <resp>Identificação, anotação e curadoria das entidades</resp>
          <persName xml:id="cm">Carla Menegat</persName>
        </respStmt>
        <respStmt>
          <resp>Propostas iniciais de identificação (a validar pela coordenadora; marcadas com @resp="#claude")</resp>
          <name xml:id="claude">Claude (Anthropic)</name>
        </respStmt>
      </titleStmt>
      <publicationStmt>
        <publisher>Projeto O Povo – Edição Digital Acadêmica, IFSul – Câmpus Gravataí</publisher>
        <availability status="unknown"><p>Documento de trabalho.</p></availability>
      </publicationStmt>
      <sourceDesc>
        <p>Arquivo auxiliar com as {titulo_lc} mencionadas nos números de <title>O Povo</title> (1838–1840),
          modeladas em TEI P5 por standoff markup. Um único arquivo por tipo de entidade serve a todos
          os números do jornal; os textos apontam para cá com <att>ref</att>.</p>
      </sourceDesc>
    </fileDesc>
    <encodingDesc>
      <editorialDecl>
        <p>Modelo alinhado ao da Varela Digital: identificadores legíveis em <att>xml:id</att>, iguais aos da
          Varela Digital quando a entidade é a mesma (com <att>sameAs</att> apontando para o URI da Varela);
          <gi>idno</gi> com <att>type</att>="wikidata", "viaf" ou "geonames" quando houver, e
          <att>type</att>="project" com o URI do projeto. As formas impressas nos números do jornal são
          registradas com <att>type</att>="attested". Quem fez cada identificação é registrado em
          <att>resp</att>, com grau de certeza em <att>cert</att>.</p>
      </editorialDecl>
    </encodingDesc>
    <revisionDesc>
      <change when="2026-12-16" who="#claude">Arquivo criado a partir das entidades do N.º 1.</change>
    </revisionDesc>
  </teiHeader>
  <standOff>
'''
FOOT = '''  </standOff>
</TEI>
'''
OP = 'https://opovo-digital.github.io/'   # base de URI provisória do projeto (a definir)

def names(tag, norm, att):
    s = f'      <{tag}>{E(norm)}</{tag}>\n'
    for a in att:
        if a != norm: s += f'      <{tag} type="attested">{E(a)}</{tag}>\n'
    return s

def idnos(ids, kind, i):
    s = ''.join(f'      <idno type="{t}">{E(u)}</idno>\n' for t, u in ids)
    return s + f'      <idno type="project">{OP}{kind}/{i}</idno>\n'

def same(path): return f' sameAs="{VD}{path}"' if path else ''

out = HEAD.format(titulo='Pessoas', titulo_lc='pessoas') + '    <listPerson>\n'
for i, norm, att, ids, vd, nota, resp, cert in PESSOAS:
    out += f'    <person xml:id="{i}"{same(vd)} resp="{resp}" cert="{cert}">\n' + names('persName', norm, att) + idnos(ids, 'person', i)
    if nota: out += f'      <note>{E(nota)}</note>\n'
    out += '    </person>\n'
open(os.path.join(OUT, 'standoff_persons.xml'), 'w', encoding='utf-8').write(out + '    </listPerson>\n' + FOOT)

out = HEAD.format(titulo='Lugares', titulo_lc='localidades') + '    <listPlace>\n'
for i, norm, att, ids, vd, geo, nota, resp, cert in LUGARES:
    out += f'    <place xml:id="{i}"{same(vd)} resp="{resp}" cert="{cert}">\n' + names('placeName', norm, att)
    if geo: out += f'      <location><geo>{geo}</geo></location>\n'
    out += idnos(ids, 'place', i)
    if nota: out += f'      <note>{E(nota)}</note>\n'
    out += '    </place>\n'
open(os.path.join(OUT, 'standoff_places.xml'), 'w', encoding='utf-8').write(out + '    </listPlace>\n' + FOOT)

out = HEAD.format(titulo='Organizações', titulo_lc='organizações e periódicos') + '    <listOrg>\n'
for i, typ, norm, att, ids, vd, nota, resp, cert in ORGS:
    out += f'    <org xml:id="{i}" type="{typ}"{same(vd)} resp="{resp}" cert="{cert}">\n' + names('orgName', norm, att) + idnos(ids, 'org', i)
    if nota: out += f'      <note>{E(nota)}</note>\n'
    out += '    </org>\n'
open(os.path.join(OUT, 'standoff_orgs.xml'), 'w', encoding='utf-8').write(out + '    </listOrg>\n' + FOOT)
print('ok')
