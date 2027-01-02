// Calculadoras de retiro y de préstamo. Los montos no se guardan ni se envían.
const N=s=>{let t=s.trim().replace(/\s/g,'');if(t.includes(',')&&t.includes('.'))t=t.lastIndexOf(',')>t.lastIndexOf('.')?t.replace(/\./g,'').replace(',','.'):t.replace(/,/g,'');else t=t.replace(',','.');return/^\d*\.?\d+$/.test(t)?+t:NaN},E=s=>{const t=s.trim().replace(/\s/g,'');return/^\d{1,3}([.,]\d{3})+$|^\d+$/.test(t)?+t.replace(/[.,]/g,''):0};
if($('t-btc')){// retiro: mes a mes, precio que crece parejo, con y sin una caída como la de 2021-22 (77 % en 12 meses, 16 para volver) en su peor momento
const TOPEA=40,INF=.03,TASA=.11,LIQ=.8,CAIDA=.77,factor=(k,c)=>c<0||k<c?1:k<=c+12?1-CAIDA*(k-c)/12:k<=c+28?1-CAIDA*(1-(k-c-12)/16):1;
function dura(btc,p0,gasto,g,c,presta){let b=btc,d=0;for(let k=1;k<=TOPEA*12;k++){const p=p0*Math.pow(1+g,k/12)*factor(k,c),x=gasto/12*Math.pow(1+INF,k/12);if(presta){d=d*(1+TASA/12)+x;if(d/(btc*p)>=LIQ)return k/12}else{b-=x/p;if(b<=0)return k/12}}return null}
const peor=(...a)=>{let m=dura(...a.slice(0,4),-1,a[4]);for(let c=0;c<TOPEA*12;c++){const v=dura(...a.slice(0,4),c,a[4]);if(v!=null&&(m==null||v<m))m=v}return m};
function retiro(){const b=N($('t-btc').value),g=E($('t-gasto').value),p=E($('t-precio').value),t=$('t-tab');t.replaceChildren();if(!(b>=1e-8)||b>21e6||!g||!p){pon('t-sal','Llena los tres datos y te hacemos la cuenta.');return}
 const pc=g/(b*p)*100;pon('t-sal','Tendrías '+usd(b*p)+' y gastarías el '+(pc<10?pc.toFixed(1):Math.round(pc)).toString().replace('.',',')+' % el primer año.');
 const A=v=>v==null?'más de 40':(v=v-1/12,v<1)?'menos de 1':Math.floor(v)+(Math.floor(v)===1?' año':' años');[[0,'Nada'],[.05,'5 %'],[.1,'10 %'],[.2,'20 %']].forEach(([r,n])=>{const f=el('tr');f.append(el('td','',n));[false,true].forEach(z=>{const v=dura(b,p,g,r,-1,z),w=peor(b,p,g,r,z),c=el('td','',A(v));c.append(el('small',w!=null&&w<20?'mal':'',A(w)+' con una caída fuerte'));f.append(c)});t.append(f)})}
$('t-precio').value=mil(D.usd);['t-btc','t-gasto','t-precio'].forEach(i=>$(i).oninput=retiro);
retiro();}
if($('g-btc')){// garantía
function garantia(){const b=N($('g-btc').value),q=E($('g-pres').value),u=$('g-casos');u.replaceChildren();if(!(b>=1e-8)||b>21e6||!q){pon('g-sal','Llena los dos datos y te hacemos la cuenta.');return}
 const v=b*D.usd,l=q/v;if(l>.75){pon('g-sal','Eso es el '+Math.round(l*100)+' % de lo que vale tu garantía. Nadie presta tanto: el máximo que vimos es 75 %.');return}
 const av=q/.7/b,li=q/.8/b;pon('g-sal','Pedirías el '+Math.round(l*100)+' % de lo que vale. '+(l>=.7?'Ya estarías en la zona de aviso. ':'Te avisarían si Bitcoin baja a '+usd(av)+', un '+Math.round((1-av/D.usd)*100)+' % menos que hoy. ')+'Y te lo venderían en '+usd(li)+'.');
 M.inviernos.slice().reverse().forEach((c,i)=>{const x=el('li'),n=l*c.max/c.min,m=n>=.8;x.append(el('span','','Una caída como la de '+c.ano+' (−'+Math.abs(c.caida)+' %)'),el('b',m?'mal':'',m?'Te lo vendían':n>=.7?'Te llegaba el aviso':'Aguantaba'));u.append(x)})}
['g-btc','g-pres'].forEach(i=>$(i).oninput=garantia);garantia();
}
document.querySelectorAll('.calc form').forEach(f=>f.onsubmit=e=>e.preventDefault());
