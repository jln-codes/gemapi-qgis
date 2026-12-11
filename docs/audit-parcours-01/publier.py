"""Assembler uniquement les preuves et livrables documentaires de PARCOURS-01."""
import base64,html,json,re,shutil,sys
from pathlib import Path
from matrice import ROWS,SCENARIOS,PROPOSITIONS

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
source=Path(sys.argv[1]).resolve()
run=Path(sys.argv[2]).resolve()
inventory=json.loads((source/'inventaire-source.json').read_text(encoding='utf-8'))
result=json.loads((run/'resultat.json').read_text(encoding='utf-8'))
assert result['etape']=='termine' and result['contenu_metier_et_schema_identiques']
commit=inventory['commit']

def dump(name,data):
    (HERE/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def ref(module,symbol):
    path='plugin/gemapi_qgis/'+module+'.py'
    line=next(e['ligne'] for e in inventory['symboles'][path] if e['symbole']==symbol)
    return {'fichier':path,'symbole':symbol,'ligne':line,
            'url':f'https://github.com/jln-codes/gemapi-qgis/blob/{commit}/{path}#L{line}'}

rows=[dict(row,references=[ref(*item) for item in row['references']]) for row in ROWS]
dump('matrice.json',rows)
dump('resultats-windows.json',result)
dump('inventaire.json',{k:v for k,v in inventory.items() if k!='empreintes_hors_documents'})

def cell(text):return str(text).replace('|','&#124;').replace('\n',' ')
def refs(items):return ' ; '.join(f"[{i['symbole']}]({i['url']})" for i in items)

matrix=['# Matrice complète des opérations et points d’entrée','',
        'Annexe de [GEMAPI-PARCOURS-01](../GEMAPI-PARCOURS-01.md). '+str(len(rows))+' parcours documentés. Les lignes décrivent le code et la configuration livrée ; seules les opérations identifiées dans le rapport Windows ont été exécutées. Les modes et garanties ci-dessous ne valent pas une requalification de toutes les écritures.','']
matrix+=['| Identifiant | Famille | Opération | Point d’entrée | Interface | Nature |',
         '|---|---|---|---|---|---|']
for row in rows:
    matrix.append('| '+' | '.join(cell(v) for v in [f"[{row['id']}](#{row['id'].lower()})",row['famille'],row['operation'],row['entree'],row['interface'],row['nature']])+' |')
for row in rows:
    matrix+=['',f"## {row['id']}",'',f"**{row['famille']} — {row['operation']}**",'']
    for key,label in [('entree','Entrée'),('interface','Interface'),('etapes','Étapes'),('fenetres','Fenêtres'),('mode','Mode'),('validation','Validation'),('equivalents','Autres entrées'),('difference','Différences'),('nature','Mécanisme'),('preuve','Preuve')]:
        matrix.append(f"- **{label}** : {row[key]}")
    matrix+=['',refs(row['references'])]
(HERE/'matrice.md').write_text('\n'.join(matrix)+'\n',encoding='utf-8')
scenarios=['# Douze scénarios de référence','', 'Annexe de [GEMAPI-PARCOURS-01](../GEMAPI-PARCOURS-01.md). Comparaison des parcours ; aucun changement proposé n’est implémenté.','']
for ident,title,routes,assessment,advice in SCENARIOS:
    scenarios += [f'## {ident} — {title}','',f'**Parcours disponibles.** {routes}','',f'**Comparaison.** {assessment}','',f'**Proposition.** {advice}','']
(HERE/'scenarios.md').write_text('\n'.join(scenarios),encoding='utf-8')
props=['# Propositions soumises à arbitrage','', 'Annexe de [GEMAPI-PARCOURS-01](../GEMAPI-PARCOURS-01.md). Aucune de ces modifications n’est engagée.','']
for p in PROPOSITIONS:
    props += [f"## {p['id']} — {p['titre']}",'',f"**Catégorie : {p['categorie']}**",'']
    for key,label in [('probleme','Problème'),('composants','Composants'),('modification','Modification envisagée'),('acquis','Acquis préservés'),('suppression','Fonctions supprimées éventuellement'),('benefices','Bénéfices'),('risques','Risques'),('dependances','Dépendances'),('complexite','Complexité'),('qfield','QField'),('arbitrage','Validation utilisateur')]:
        props += [f'**{label}.** {p[key]}','']
(HERE/'propositions.md').write_text('\n'.join(props),encoding='utf-8')

captions={
 'se-synthese':'SE : synthèse et liens vers les digues, avec mesures et suivi agrégé.',
 'se-relations':'Même SE : liste des digues et commandes de consultation/création.',
 'liste-native':'Table filtrée : deux digues dans une seule fenêtre. Le rendu étroit observé reste une réserve ergonomique.',
 'historique':'Désordre : historique chronologique, boutons Modifier et Ajouter une observation.',
 'galerie':'Observation photographiée : miniature et accès à la fiche de métadonnées.',
 'surveillance-signalement':'Signalement : parent sélectionné directement dans le module Surveillance.',
 'creation-enfant-direct':'Création depuis la relation directe : parent prérempli dans l’éditeur alternatif.',
 'transfert':'Transfert confirmé : caractéristiques en lecture seule et choix d’un nouveau parent. Ouvert puis annulé.'}
captures=[]
(HERE/'captures').mkdir(exist_ok=True)
for name,caption in captions.items():
    path=run/(name+'.png');shutil.copyfile(path,HERE/'captures'/path.name)
    captures.append({'nom':name,'legende':caption,'image':'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()})

def inline(text):
    text=html.escape(text)
    text=re.sub(r'`([^`]+)`',r'<code>\1</code>',text)
    text=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',text)
    text=re.sub(r'\[([^\]]+)\]\(([^ )]+)\)',r'<a href="\2">\1</a>',text)
    return text

def markdown(text):
    # Petit convertisseur documentaire : paragraphes, listes, titres, tableaux, blocs.
    lines=text.splitlines();parts=[];i=0
    while i<len(lines):
        line=lines[i]
        if not line.strip():i+=1;continue
        if line.startswith('```'):
            kind=line[3:];block=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):block.append(lines[i]);i+=1
            if kind!='mermaid':parts.append('<pre>'+html.escape('\n'.join(block))+'</pre>')
            else:parts.append('<p class="muted">Diagramme consultable dans la cartographie interactive ci-dessus et dans le rapport Markdown.</p>')
            i+=1;continue
        match=re.match(r'^(#{1,6}) (.*)',line)
        if match:
            level=min(len(match[1])+1,6);parts.append(f'<h{level}>'+inline(match[2])+f'</h{level}>');i+=1;continue
        if line.startswith('|'):
            table=[]
            while i<len(lines) and lines[i].startswith('|'):table.append(lines[i]);i+=1
            parts.append('<div class="scroll"><table><thead><tr>'+''.join('<th>'+inline(c.strip())+'</th>' for c in table[0].strip('|').split('|'))+'</tr></thead><tbody>')
            for record in table[2:]:parts.append('<tr>'+''.join('<td>'+inline(c.strip())+'</td>' for c in record.strip('|').split('|'))+'</tr>')
            parts.append('</tbody></table></div>');continue
        if re.match(r'^(- |\d+\. )',line):
            ordered=not line.startswith('- ');tag='ol' if ordered else 'ul';parts.append('<'+tag+'>')
            while i<len(lines) and re.match(r'^(- |\d+\. )',lines[i]):
                parts.append('<li>'+inline(re.sub(r'^(- |\d+\. )','',lines[i]))+'</li>');i+=1
            parts.append('</'+tag+'>');continue
        paragraph=[line];i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\||```|- |\d+\. )',lines[i]):paragraph.append(lines[i]);i+=1
        parts.append('<p>'+inline(' '.join(paragraph))+'</p>')
    return '\n'.join(parts)

payload=json.dumps({'parcours':rows,'scenarios':SCENARIOS,'propositions':PROPOSITIONS,'resultats':result,'captures':captures},ensure_ascii=False).replace('</','<\\/')
template=(HERE/'rapport.html.in').read_text(encoding='utf-8')
page=template.replace('@@DATA@@',payload).replace('@@REPORT@@',markdown((ROOT/'docs/GEMAPI-PARCOURS-01.md').read_text(encoding='utf-8')))
assert '@@' not in page
(ROOT/'docs/GEMAPI-PARCOURS-01.html').write_text(page,encoding='utf-8')
print(f'{len(rows)} parcours, {len(SCENARIOS)} scénarios, {len(PROPOSITIONS)} propositions, {len(captures)} captures ; rapport autonome produit.')
