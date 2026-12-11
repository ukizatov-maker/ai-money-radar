from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import os
HTML = r"""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI MONEY RADAR</title><style>body{background:#101827;color:#e7eef8;font:16px system-ui;margin:0;padding:20px;max-width:800px;margin:auto}section{background:#1c293c;padding:16px;border-radius:16px;margin:16px 0}input,select,button{box-sizing:border-box;width:100%;padding:12px;margin:5px 0 12px;border-radius:8px;border:1px solid #526078;font:inherit}button{background:#50d6a0;color:#10251d;font-weight:bold}a{color:#8ccaff}small{color:#aabbd0}h1{font-size:26px}label{display:block}article{border-top:1px solid #526078;padding:12px 0}</style><h1>◉ AI MONEY RADAR</h1><small>Бюджет $5 000 · минимальная маржа 10% · 7 стран</small><section><h2>Поиск предложений</h2><input id="q" placeholder="Точная модель товара"><div id="links"></div><small>Поиск открывает площадки. Автоматическое получение цен пока не подключено.</small></section><section><h2>Расчёт сделки</h2><form id="f"><label>Товар<input id="name" required></label><label>Страна закупки<select id="buy"></select></label><label>Страна продажи<select id="sell"></select></label><label>Цена закупки, USD<input id="cost" type="number" min=".01" step=".01" required></label><label>Цена продажи, USD<input id="price" type="number" min=".01" step=".01" required></label><label>Доставка, пошлины, налоги и комиссии, USD<input id="fees" type="number" min="0" step=".01" required></label><label>Ссылка на предложение закупки<input id="source" type="url" required></label><label>Ссылка на предложение продажи<input id="target" type="url" required></label><button>Рассчитать и сохранить</button></form><div id="result"></div></section><section><h2>Журнал сделок</h2><div id="journal"></div><button id="clear">Очистить журнал</button></section><script>
const $=id=>document.getElementById(id), countries=['Казахстан','Беларусь','Китай','Польша','Литва','ОАЭ','США'], sites=[['Kaspi','https://kaspi.kz/shop/search/?text='],['Onliner','https://catalog.onliner.by/search?query='],['AliExpress','https://www.aliexpress.com/wholesale?SearchText='],['Allegro','https://allegro.pl/listing?string='],['Pigu','https://pigu.lt/lt/search?q='],['Noon','https://www.noon.com/uae-en/search/?q='],['eBay','https://www.ebay.com/sch/i.html?_nkw=']];
for(const id of ['buy','sell'])for(const c of countries)$(id).add(new Option(c,c));$('sell').selectedIndex=1;
function links(){ $('links').replaceChildren();sites.forEach(([n,u],i)=>{let a=document.createElement('a');a.href=u+encodeURIComponent($('q').value);a.target='_blank';a.rel='noopener noreferrer';a.textContent=countries[i]+' — '+n;let p=document.createElement('p');p.append(a);$('links').append(p)})} $('q').oninput=links;links();
let rows=[];try{rows=JSON.parse(localStorage.getItem('radar')||'[]')}catch(e){}
function render(){ $('journal').replaceChildren();for(const r of rows){let a=document.createElement('article');a.textContent=r.name+' | '+r.route+' | прибыль $'+r.profit.toFixed(2)+' | маржа '+r.margin.toFixed(2)+'% | '+(r.ok?'★ соответствует фильтру':'не соответствует');$('journal').append(a)}}render();
$('f').onsubmit=e=>{e.preventDefault();let cost=Number($('cost').value)+Number($('fees').value),price=Number($('price').value),profit=price-cost,margin=100*profit/price;if($('buy').value===$('sell').value){$('result').textContent='Выберите разные страны';return}let r={name:$('name').value,route:$('buy').value+' → '+$('sell').value,profit,margin,ok:cost<=5000&&margin>=10,source:$('source').value,target:$('target').value};rows.unshift(r);localStorage.setItem('radar',JSON.stringify(rows));$('result').textContent='Полная себестоимость $'+cost.toFixed(2)+'; прибыль $'+profit.toFixed(2)+'; маржа '+margin.toFixed(2)+'%. '+(r.ok?'★ Соответствует фильтру':'Не соответствует фильтру');render()};$('clear').onclick=()=>{if(confirm('Удалить журнал?')){rows=[];localStorage.removeItem('radar');render()}};
</script></html>"""
from urllib.parse import urlsplit
class Handler(BaseHTTPRequestHandler):
 def do_HEAD(self):
  self.respond(False)
 def do_GET(self):
  self.respond(True)
 def respond(self, send_body):
  path=urlsplit(self.path).path
  if path == '/health':
   body=b'{"status":"ok"}'; mime='application/json'
  elif path in ('/','/index.html'):
   body=HTML.encode(); mime='text/html; charset=utf-8'
  elif path == '/favicon.ico':
   self.send_response(204); self.end_headers(); return
  else:
   self.send_error(404); return
  self.send_response(200); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.end_headers()
  if send_body: self.wfile.write(body)
if __name__=='__main__':
 ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','10000'))),Handler).serve_forever()
