const state={semaine:'2026-11-30',canal:'Tous'};
const dateFr=s=>new Date(s+'T12:00:00').toLocaleDateString('fr-FR',{day:'numeric',month:'short'});
const signed=x=>x>0?'+'+x:String(x);
const med=a=>{let b=a.map(r=>r.delai).filter(x=>x!=null).sort((x,y)=>x-y);let n=b.length;return n?(b[Math.floor(n/2)]+b[Math.floor((n-1)/2)])/2:null};
function draw(){
 const selected=x=>state.canal==='Tous'||state.canal===x.canal;
 const period=x=>x.semaine===state.semaine&&selected(x);
 const a=D.pilotage.filter(period),series=D.pilotage.filter(selected);
 const late=D.retards.filter(period), issues=D.rejets.filter(period);
 const net=sum(a,'nettes'),goal=sum(a,'objectif'),loss=sum(a,'resiliations'),gross=sum(a,'activations');
 let prior=uniq(series,'semaine').filter(w=>w<state.semaine).pop();
 const prev=sum(series.filter(x=>x.semaine===prior),'nettes');
 const current=D.cohortes.filter(period), mature=current.every(x=>x.mature);
 exported=page===0?a:page===1?current:issues;
 $('filters').innerHTML=select('semaine',page===1?'Semaine de commande':'Semaine du',uniq(series,'semaine').reverse())+select('canal','Canal',['Tous',...uniq(D.pilotage,'canal')])+'<div class="grow">'+btn('Réinitialiser',"state.semaine='2026-11-30';state.canal='Tous';render()")+' '+(exported.length?btn(page===2?'Exporter les rejets':'Exporter la sélection',"download('telecom',exported)",'primary'):'')+'</div>';
 if(page===0){
  const first=a.slice().sort((x,y)=>x.ecart-y.ecart)[0];
  const maxVol=Math.max(...a.map(x=>Math.max(x.nettes,x.objectif)));
  let rows=a.slice().sort((x,y)=>x.ecart-y.ecart).map(x=>'<h3>'+x.canal+' '+tag(signed(x.ecart),x.ecart<0?'alert':'ok')+'</h3>'+bar('Nettes',x.nettes,maxVol,x.nettes)+bar('Objectif',x.objectif,maxVol,x.objectif,'#a8b7cc')).join('');
  const sorted=uniq(series,'semaine').map(w=>series.filter(x=>x.semaine===w));
  $('view').innerHTML=kpis(['Activations nettes',net,prior?signed(net-prev)+' sur une semaine':'Début de série'],['Activations',gross,'Date réelle de mise en service'],['Résiliations',loss,'Date réelle de sortie'],['Objectif',goal,pct(net,goal)+' atteint'],['Écart au plan',signed(net-goal),'Nettes moins objectif'] )+
  notice('<b>'+first.canal+' : '+signed(first.ecart)+' par rapport au plan.</b> '+late.length+' événements reçus en retard restent affectés à leur semaine réelle.',btn('Vérifier les retards','go(2)'))+
  grid(box('Contribution des canaux','Les résiliations sont déduites uniquement sur la semaine de sortie.',rows),box('Évolution hebdomadaire','Périmètre du canal sélectionné, en activations nettes.',table(['Lundi','Nettes','Objectif','Écart'],sorted.map(z=>[btn(dateFr(z[0].semaine),"set('semaine','"+z[0].semaine+"')",'link'),sum(z,'nettes'),sum(z,'objectif'),signed(sum(z,'ecart'))]))+'<h3>Parcours de commande</h3><p>Le délai de mise en service se lit par semaine de commande. Les commandes annulées avant activation sont suivies séparément.</p><div class="tools">'+btn('Étudier les cohortes','go(1)','primary')+'</div>'))+
  box('Détail par produit','La cible étant définie au niveau du canal, aucun objectif produit n’est imputé.',table(['Produit','Activations','Résiliations','Nettes'],uniq(D.flux,'produit').map(p=>{let f=D.flux.filter(x=>period(x)&&x.produit===p),a=f.filter(x=>x.action==='ON').length,r=f.filter(x=>x.action==='OFF').length;return[p,a,r,a-r]})));
 }else if(page===1){
  const groups=uniq(series,'semaine').map(w=>D.cohortes.filter(x=>selected(x)&&x.semaine===w));
  $('view').innerHTML=kpis(['Commandes',current.length,'Cohorte du '+dateFr(state.semaine)],['Activation à J+7',mature?pct(sum(current,'active_j7'),current.length):'N/D',mature?'Cohorte mature':'Suivi encore incomplet'],['Délai médian',fmt(med(current),1)+' j','Sur les activations observées'],['Annulations',sum(current,'annulee'),'Avant activation'] )+
  notice(mature?'La semaine complète dispose de sept jours de recul après le dimanche.':'<b>Cohorte immature.</b> Attendre sept jours après la dernière commande possible avant de publier le taux.', '',!mature)+
  box('Semaines de commande','Chaque commande est comptée une seule fois. La médiane des délais observés peut encore évoluer.',table(['Semaine','Commandes','Activées à J+7','Taux à J+7','Délai médian','Annulées'],groups.map(g=>[dateFr(g[0].semaine),g.length,g[0].mature?sum(g,'active_j7'):'—',g[0].mature?pct(sum(g,'active_j7'),g.length):tag('Immature','alert'),fmt(med(g),1)+' j',sum(g,'annulee')])))+
  box('Trajectoires individuelles','Périmètre de la semaine sélectionnée.',table(['Commande','Canal','Produit','Date','Délai','Annulation'],current.map(x=>[x.id,x.canal,x.produit,x.commande,x.delai==null?'—':x.delai+' j',x.annulee?'Oui':'Non'])));
 }else{
  $('view').innerHTML=kpis(['Reçus en retard',late.length,'Datés d’une semaine antérieure'],['Rejets',issues.length,'Écartés du calcul'],['Offres inconnues',issues.filter(x=>x.offre==='X99').length,'À rapprocher du référentiel'] )+
  notice('Les événements tardifs complètent les semaines antérieures. Les rejets restent hors du calcul. Les commandes absentes ne sont visibles que sur le filtre Tous.')+
  grid(box('Journal de réception','La date métier pilote les volumes publiés.',table(['ID','Canal','Action le','Reçu le','Délai'],late.map(x=>[x.event_id,x.canal,dateFr(x.date_action),dateFr(x.recu),x.delai+' j']))),box('Quarantaine','Contrôler la commande et le référentiel avant de relancer le chargement.',table(['ID','Commande','Offre','Motif'],issues.map(x=>[x.event_id,x.id,x.offre||'—',x.motif]))));
 }
}
