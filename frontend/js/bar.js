'use strict'
const $ = id => document.getElementById(id)
const make = (tag, text, cls) => {
  const el=document.createElement(tag)
  if(text!==undefined) el.textContent=text
  if(cls) el.className=cls
  return el
}
function button(label, action, cls){
  const b=make('button',label,cls)
  b.type='button'
  b.onclick=action
  return b
}
const selected=new Set(), tastes=new Set(), aliases=new Map()
let ingredients=[], classics=[], origin='bar', saved=[], busy=false
const parked=new Set(), alcohol=new Set()
const zero=()=>$('zero').getAttribute('aria-pressed')==='true'
function setMode(on){
  if(zero()!==on)$('flavor').value=''
  $('zero').setAttribute('aria-pressed',on)
  $('mode').firstElementChild.setAttribute('aria-pressed',!on)
  $('level').hidden=$('estimate').hidden=on
  if(on){
    for(const n of selected)if(alcohol.has(n)){parked.add(n);selected.delete(n)}
  }else{
    for(const n of parked)selected.add(n)
    parked.clear()
  }
  closeOptions()
  $('hint').textContent=$('notice').textContent=''
  paint()
}
$('zero').onclick=()=>setMode(true)
$('mode').firstElementChild.onclick=()=>setMode(false)
const key=s=>s.normalize('NFKC').trim().toLowerCase().replace(/\s+/g,' ')
const post=body=>({method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
async function api(path, options={}){
  let response
  try { response=await fetch('/api/'+path,{...options,signal:AbortSignal.timeout(135000)}) }
  catch { throw Error('連線中斷或等待過久，請確認啟動視窗仍開著。') }
  const data=await response.json()
  if(!response.ok){
    if(data.error?.code==='invalid_recipe') throw Error('這次的配方沒有通過檢查。請換個口味或調整材料。')
    throw Error(data.error?.message || (typeof data.detail==='string'?data.detail:'請檢查材料與偏好。'))
  }
  return data
}
function panel(name){
  for(const id of ['bar','menu','records','results']) $(id).hidden=id!==name
  document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+origin))
  if(name==='menu') menu()
  if(name==='records') records()
  closeOptions()
  window.scrollTo(0,0)
}
function route(){
  const state=history.state
  if(location.hash==='#recipe'&&state?.items){
    origin=state.origin
    show(state.items,state.index)
    return
  }
  origin=location.hash==='#records'?'records':location.hash==='#menu'?'menu':'bar'
  panel(origin)
  if(origin!=='bar')window.scrollTo(0,state?.scroll||0)
}
onhashchange=route
$('back').onclick=()=>history.back()
let aiReady=false
const isLocal=()=>$('engine').value==='local'
function syncEngine(){
  $('occasion').parentElement.hidden=isLocal()
  $('submit').textContent=isLocal()?'比對現有酒譜':'推薦酒譜'
  $('access').textContent=isLocal()?'依材料、風味和酒感比對固定酒譜，不呼叫 AI。'+(aiReady?'':' 要使用 AI，請在 .env 填入自己的 LLM_API_KEY，再重啟服務。'):'AI 會參考飲用情境，最多推薦三杯。'
}
$('engine').onchange=syncEngine
$('examples').onclick=()=>{
  const grid=make('div',undefined,'choices')
  for(const name of ['Pic-small','Pic-large']){
    const fig=make('figure'),img=make('img')
    img.src='/examples/'+name+'.png'
    img.alt=name+' 伏特加通寧水'
    fig.append(img,make('figcaption',name+' · 伏特加通寧水'))
    grid.append(fig)
  }
  dialog('AI 生成範例',make('p','以下是用相同提示詞事先生成的圖片，與本次選擇的材料無關。'),grid)
}
async function removeRow(row){
  const label=row?row.items.join('、'):'全部紀錄（含未顯示的舊紀錄）'
  if(!confirm('移除'+label+'？檔案會移至本機 outputs/removed，原始 API 佐證仍會保留。'))return
  try{
    await api('history/'+(row?row.key+'?photo='+row.photo:'all'),{method:'DELETE',headers:{'X-Bar-Action':'remove'}})
    for(const key of Object.keys(sessionStorage))if(key.startsWith('versions-'))sessionStorage.removeItem(key)
  }catch(e){dialog('無法移除',make('p',e.message))}
  await records()
}
$('purge').onclick=()=>removeRow(null)
async function records(){
  const log=$('log')
  log.textContent='讀取中…'
  try{
    const rows=await api('history')
    $('purge').hidden=!rows.length
    log.replaceChildren(...rows.map(row=>{
      const b=button('',async()=>{
        try{
          const items=await api('history/'+row.key+'?photo='+row.photo)
          if(origin==='records')openRecipes(items)
        }catch(e){dialog('無法開啟紀錄',make('p',e.message))}
      })
      const date=new Date(row.created).toLocaleString('zh-TW',{hour12:false})
      b.append(make('small',date),make('span',row.items.join('、')),make('small',row.photo?'成品圖':'推薦'))
      const group=make('div',undefined,'record')
      const remove=button('移除',()=>removeRow(row),'link')
      remove.setAttribute('aria-label','移除 '+row.items.join('、'))
      group.append(b,remove)
      return group
    }))
    if(!rows.length)log.textContent='推薦酒譜或生成圖片後，就能在這裡查看。'
  }catch(e){log.textContent=e.message==='Not Found'?'請關閉舊的啟動視窗，再雙擊 Bartender.bat 載入新版紀錄功能。':e.message}
}
function openRecipes(items){
  history.replaceState({scroll:scrollY},'')
  const index=items.length>1?-1:0
  history.pushState({items,origin,index},'','#recipe')
  show(items,index)
}
function dialog(title,...nodes){
  $('contents').replaceChildren(make('h2',title),...nodes)
  $('dialog').showModal()
}
$('close').onclick=()=>$('dialog').close()
$('how').onclick=()=>dialog('怎麼調一杯？',
  make('p','先選手邊的材料，也可以用英文輸入，多項用逗號隔開。酒感依含酒精材料的體積占比分級，並非實際酒精濃度。'),
  make('p','無酒精模式只選用已知的無酒精材料。冰塊和選用裝飾不計入材料符合度。想直接看標準做法，可以翻閱經典酒單。'),
  make('p','推薦與重新推薦會把材料及偏好送至高科大 iAI。生成或重新生成圖片會使用圖片額度。推薦及原圖會保存在本機，可從「紀錄」查看。'))
function toggle(name){
  if(selected.has(name)) selected.delete(name)
  else if(selected.size+parked.size<40) selected.add(name)
  else { $('notice').textContent='一次最多選 40 種材料。'; return }
  $('notice').textContent=''
  paint()
}
function paint(){
  $('excluded').textContent=parked.size?'已暫停使用'+[...parked].join('、')+'。切回不限酒精即可恢復。':''
  remember()
  $('count').textContent=selected.size?' · '+selected.size+' 種':''
  $('clear').disabled=!selected.size&&!parked.size&&!field.value
  $('chosen').replaceChildren(...[...selected].map(n=>button(n+'  ×',()=>toggle(n),'selected')))
  if(!selected.size) $('chosen').append(make('p','尚未選擇材料'))
  const quick=zero()?['柳橙汁','蔓越莓汁','萊姆汁','蘇打水','糖漿','鳳梨汁','椰子水','蘋果汁']:
    ['琴酒','伏特加','白蘭姆酒','橙皮酒','檸檬汁','萊姆汁','通寧水','蘇打水']
  $('quick').replaceChildren(...quick.filter(n=>!selected.has(n)).map(n=>button('＋ '+n,()=>toggle(n))))
}
function add(){
  closeOptions()
  $('hint').textContent=''
  const names=$('ingredient').value.split(/[,，、;；]/).map(x=>x.trim()).filter(Boolean)
  const unknown=names.filter(x=>!aliases.has(key(x)))
  if(unknown.length){$('hint').textContent='找不到「'+unknown.join('、')+'」，請從所有材料中選擇。';return false}
  if(zero()&&names.some(n=>alcohol.has(aliases.get(key(n))))){
    $('hint').textContent='無酒精模式只能加入無酒精材料。';return false
  }
  const next=new Set([...selected,...names.map(x=>aliases.get(key(x)))])
  if(next.size+parked.size>40){$('notice').textContent='一次最多選 40 種材料。';return false}
  for(const n of next) selected.add(n)
  $('ingredient').value=''
  $('notice').textContent=''
  paint()
  return true
}
$('add').onclick=add
const field=$('ingredient'), options=$('options')
let active=-1, matches=[]
function closeOptions(){
  options.hidden=true
  field.setAttribute('aria-expanded','false')
  field.removeAttribute('aria-activedescendant')
  active=-1
}
function selectOption(name){
  const prefix=field.value.replace(/[^,，、;；]*$/,'')
  field.value=prefix+name
  add()
}
function suggest(){
  closeOptions()
  $('hint').textContent=''
  $('clear').disabled=!selected.size&&!parked.size&&!field.value
  const parts=field.value.split(/[,，、;；]/)
  const query=key(parts.pop())
  const skip=new Set([...selected,...parts.map(n=>aliases.get(key(n)))])
  matches=ingredients.filter(({aliases:names,alcohol})=>(!zero()||!alcohol)&&!skip.has(names[0])&&names.some(n=>key(n).includes(query)))
    .map(x=>x.aliases[0])
  options.replaceChildren(...matches.map((name,i)=>{
    const item=make('div',name)
    item.id='option-'+i
    item.setAttribute('role','option')
    item.setAttribute('aria-selected','false')
    item.onclick=()=>selectOption(name)
    return item
  }))
  if(!matches.length) options.append(make('p','沒有其他符合的材料'))
  options.hidden=false
  options.scrollTop=0
  field.setAttribute('aria-expanded','true')
}
field.onfocus=field.oninput=field.onclick=suggest
options.onmousedown=e=>e.preventDefault()
document.addEventListener('pointerdown',e=>{if(!e.target.closest('.search'))closeOptions()})
field.onkeydown=e=>{
  if(e.isComposing)return
  if(e.key==='Escape'||e.key==='Tab')return closeOptions()
  if(e.key==='Enter'){
    e.preventDefault()
    if(active>=0)selectOption(matches[active])
    else if(!options.hidden&&matches.length===1&&field.value.trim())selectOption(matches[0])
    else add()
    return
  }
  if(!['ArrowDown','ArrowUp'].includes(e.key))return
  e.preventDefault()
  if(options.hidden)suggest()
  if(!matches.length)return
  const down=e.key==='ArrowDown'
  active=active<0?(down?0:matches.length-1):(active+(down?1:-1)+matches.length)%matches.length
  Array.from(options.children).forEach((item,i)=>item.setAttribute('aria-selected',i===active))
  field.setAttribute('aria-activedescendant',options.children[active].id)
  options.children[active].scrollIntoView({block:'nearest'})
}
$('mix').addEventListener('change',remember)
$('clear').onclick=()=>{$('hint').textContent='';parked.clear();selected.clear();$('ingredient').value='';$('notice').textContent='';paint()}
$('demo').onclick=()=>{
  $('hint').textContent=''
  for(const n of (zero()?['蘋果汁','蘇打水','無糖紅茶','檸檬水']:['琴酒','橙皮酒','檸檬汁','金巴利','甜紅香艾酒','乾香艾酒']))if(selected.size+parked.size<40)selected.add(n)
  paint()
}
$('more').onclick=()=>{
  const sections=[]
  const groups=new Map()
  for(const {aliases:[n],alcohol} of ingredients){
    if(zero()&&alcohol)continue
    const group=alcohol?(/威士忌|伏特加|琴酒|蘭姆酒|干邑|梅斯卡爾|龍舌蘭酒/.test(n)?'烈酒':/香艾酒|氣泡酒/.test(n)?'葡萄酒與香艾酒':'利口酒與開胃酒'):
      /汁|泥/.test(n)?'果汁與果泥':/蘇打水|通寧水/.test(n)?'氣泡飲料':'其他材料'
    if(!groups.has(group))groups.set(group,[])
    groups.get(group).push(n)
  }
  for(const [group,names] of groups){
    const choices=make('div',undefined,'chips')
    names.forEach(n=>{
      const b=button(n,()=>{toggle(n);b.setAttribute('aria-pressed',selected.has(n))})
      b.setAttribute('aria-pressed',selected.has(n))
      choices.append(b)
    })
    sections.push(make('h3',group),choices)
  }
  dialog('所有材料',...sections,button('完成',()=>$('dialog').close(),'primary'))
}
for(const taste of ['清爽','酸甜','果香','微苦','草本','濃郁']){
  const b=button(taste,()=>{
    if(tastes.has(taste)) tastes.delete(taste);else tastes.add(taste)
    b.setAttribute('aria-pressed',tastes.has(taste));remember()
  })
  b.setAttribute('aria-pressed','false')
  $('tastes').append(b)
}
const fields=['maxExtra','occasion','strength','filter','base','flavor','stock','sort']
function remember(){
  $('limit').hidden=!$('extra').checked
  if(!ingredients.length)return
  try{
    sessionStorage.setItem('bar-v3',JSON.stringify({items:[...selected,...parked],zero:zero(),tastes:[...tastes],
      extra:$('extra').checked,values:fields.map(id=>$(id).value)}))
  }catch{}
}
function restore(){
  let state
  try{state=JSON.parse(sessionStorage.getItem('bar-v3'))}catch{}
  if(!state)return paint()
  for(const n of state.items)if(aliases.has(key(n)))selected.add(n)
  $('zero').setAttribute('aria-pressed',state.zero)
  fields.forEach((id,i)=>$(id).value=state.values[i])
  $('extra').checked=state.extra
  $('strict').checked=!state.extra
  for(const b of $('tastes').children)if(state.tastes.includes(b.textContent)){
    tastes.add(b.textContent);b.setAttribute('aria-pressed',true)
  }
  setMode(state.zero)
}
function menu(){
  remember()
  const search=key($('filter').value)
  const query=aliases.get(search)||search
  const compare=selected.size>0
  $('stock').disabled=$('sort').disabled=!compare
  $('base').hidden=zero()
  $('filter').hidden=false
  $('inventory').hidden=false
  $('inventory').textContent=compare?'已選 '+[...selected].join('、')+'。只比對必要材料種類，不計分量、冰塊和裝飾。':'在調酒台選擇材料，就能查看每杯還缺什麼。'
  const list=[]
  for(const c of classics){
    if(zero()&&c.ingredients.some(n=>alcohol.has(n)))continue
    if(!zero()&&$('base').value&&!c.ingredients.includes($('base').value))continue
    if($('flavor').value&&c.flavor!==$('flavor').value)continue
    if(!key([c.name,c.english,c.flavor,...c.ingredients].join(' ')).includes(query))continue
    const missing=c.ingredients.filter(n=>!selected.has(n))
    if(compare&&$('stock').value!=='all'&&missing.length!==Number($('stock').value==='one'))continue
    list.push({c,missing,ratio:missing.length/c.ingredients.length})
  }
  if(compare&&$('sort').value==='match')list.sort((a,b)=>a.ratio-b.ratio)
  $('list').replaceChildren(...list.map(({c,missing})=>{
    const b=button('',()=>showClassic(c.id))
    const label=make('span',c.name)
    label.append(make('em',c.english),make('small',c.flavor+' · '+c.ingredients.join('、')))
    b.append(label)
    if(compare){
      const total=c.ingredients.length
      const status=make('small',missing.length?'已備 '+(total-missing.length)+'/'+total+' 種':'材料齊全',missing.length?'missing':'ready')
      if(missing.length)status.append(make('span','尚缺'+missing.join('、')))
      b.append(status)
    }
    return b
  }))
  if(!list.length){
    $('list').append(make('p','找不到符合條件的酒譜，請調整搜尋或篩選條件。','message'),
      button('清除篩選',()=>{
        for(const id of ['filter','base','flavor'])$(id).value=''
        $('stock').value='all';menu()
      },'link'))
  }
}
for(const id of ['filter','stock','sort','base','flavor'])$(id).oninput=menu
async function showClassic(id){
  if(busy)return
  busy=true
  try{
    // The existing endpoint requires a nonempty list even for browsing.
    const r=await api('classics/'+id,post({ingredients:selected.size?[...selected]:['未選取']}))
    if(origin==='menu'&&!$('menu').hidden)openRecipes([{...r,compare:!!selected.size}])
  }catch(e){dialog('無法開啟酒譜',make('p',e.message))}
  finally{busy=false}
}
$('mix').onsubmit=async e=>{
  e.preventDefault()
  if(busy||!add()) return
  if(isLocal())$('occasion').value='不限'
  const strength=zero()?'none':$('strength').value
  const items=ingredients.filter(x=>selected.has(x.aliases[0])&&(strength!=='none'||!x.alcohol)).map(x=>x.aliases[0])
  if(!items.length){$('notice').textContent=strength==='none'?'請選擇無酒精的材料。':'請先選擇手邊的材料。';return}
  const payload={ingredients:items,flavor:[...tastes].join('、')||'不限',occasion:$('occasion').value,
                 strength,non_alcoholic:strength==='none',allow_extra:$('extra').checked,max_extra:$('extra').checked?Number($('maxExtra').value):null}
  busy=true
  $('submit').disabled=$('engine').disabled=true
  for(const el of document.querySelectorAll('#mode button,#mix button,#mix input,#mix select'))el.disabled=true
  $('notice').textContent='正在查找酒譜…'
  try{
    const offline=isLocal()
    const results=await api(offline?'recommend/local':'recommend',post(payload))
    $('notice').textContent=results.length?'':'沒有符合條件的酒譜，試著增加材料或放寬酒感。'
    if(results.length&&origin==='bar') openRecipes(results.map(r=>({...r,pref:payload,offline})))
  }catch(e){$('notice').textContent=e.message}
  finally{
    busy=false
    $('engine').disabled=false
    for(const el of document.querySelectorAll('#mode button,#mix button,#mix input,#mix select'))el.disabled=false
    paint()
  }
}
const levels={none:'無酒精',light:'輕盈',medium:'適中',strong:'濃烈'}
function show(items,index){
  saved=items.map(render)
  const back={menu:'經典酒單',bar:'調酒台',records:'本機紀錄'}
  $('back').textContent='← 返回'+back[origin]
  const compare=$('compare')
  compare.replaceChildren()
  const tabs=$('tabs')
  tabs.replaceChildren()
  if(items.length>1){
    tabs.append(button('比較酒譜',()=>choose(-1),'link'))
    compare.append(make('h1','推薦酒譜'))
    const grid=make('div',undefined,'choices')
    for(const [i,r] of items.entries()){
      const card=make('section',undefined,'pane')
      card.append(make('small',r.kind,'match'),make('h2',r.name),make('em',r.english,'eng'),
        make('p',r.flavor+' · '+levels[r.strength]),make('p',r.reason,'why'),
        make('p',r.missing.length?'尚缺'+r.missing.join('、'):'材料齊全',r.missing.length?'missing':'ready'),
        button('查看酒譜',()=>choose(i),'primary'))
      grid.append(card)
    }
    compare.append(grid)
  }
  if(items[0].pref&&(items[0].offline||aiReady)){
    const again=button('重新推薦',async()=>{
      if(busy)return
      busy=again.disabled=true
      again.textContent='推薦中…'
      const pref={...items[0].pref,avoid:items.map(r=>r.id||r.english)}
      try{
        const next=await api(items[0].offline?'recommend/local':'recommend',post(pref))
        if(!again.isConnected||$('results').hidden)return
        if(!next.length)dialog('沒有其他符合條件的酒譜',make('p','可回調酒台增加材料或調整偏好。'))
        else{
          const rows=next.map(r=>({...r,pref,offline:items[0].offline}))
          const i=rows.length>1?-1:0
          history.replaceState({origin,items:rows,index:i},'')
          show(rows,i)
        }
      }catch(e){dialog('重新推薦失敗',make('p',e.message))}
      finally{busy=again.disabled=false;again.textContent='重新推薦'}
    })
    tabs.append(again)
  }
  choose(index)
  panel('results')
}
function choose(i){
  history.replaceState({...history.state,index:i},'')
  $('compare').hidden=i!==-1
  $('detail').replaceChildren(...(i<0?[]:[saved[i]]))
  if(saved.length>1)$('tabs').firstElementChild.hidden=i<0
  window.scrollTo(0,0)
}
function amounts(box,r){
  const picker=make('div',undefined,'chips')
  const total=make('small'),lines=[],inputs=new Map()
  const settings=make('details')
  settings.append(make('summary','調整瓶身酒精濃度'),make('p','預填值是估算範例。請依瓶身標示修改，未計融冰或其他稀釋。'))
  let cups=1
  function update(){
    let volume=0,pure=0,valid=true
    r.parts.forEach(({name,ml},i)=>{
      lines[i].textContent=Number((ml*cups).toFixed(3))+' ml'
      volume+=ml
      const input=inputs.get(name)
      if(input){
        valid=valid&&input.checkValidity()
        pure+=ml*input.valueAsNumber
      }
    })
    total.textContent='共 '+Number((volume*cups).toFixed(3))+' ml · '+(!inputs.size?'無酒精':valid?'預估 '+(pure/volume).toFixed(1)+'% ABV（未計融冰）':'請填寫各瓶濃度（0–100%）')
    for(const b of picker.children)b.setAttribute('aria-pressed',Number(b.value)===cups)
  }
  for(const n of [1,2,4]){
    const b=button(n+' 杯',()=>{cups=n;update()})
    b.value=n
    picker.append(b)
  }
  box.append(picker,total)
  for(const p of r.parts){
    const absent=r.compare!==false&&r.missing.includes(p.name)
    const line=make('div',p.name+(absent?'　缺料':''),'part'+(absent?' missing':''))
    const amount=make('span')
    lines.push(amount)
    line.append(amount)
    box.append(line)
    const data=ingredients.find(x=>x.aliases[0]===p.name)
    if(data?.alcohol){
      const label=make('label',p.name+' (%)'),input=make('input')
      Object.assign(input,{type:'number',min:'0',max:'100',step:'any',required:true,value:data.abv??'',oninput:update})
      inputs.set(p.name,input)
      label.append(input)
      settings.append(label)
    }
  }
  if(inputs.size)box.append(settings)
  update()
}
function render(r){
  const layout=make('article',undefined,'layout')
  const box=make('div',undefined,'recipe')
  const ice=r.method==='直調'?r.ice:r.ice==='不加冰'?'不加冰':'調製用冰，出杯不留冰'
  box.append(make('div',r.kind+(r.compare===false?'':'　材料符合度 '+r.match+'%'),'match'),make('h1',r.name),make('em',r.english,'eng'),
    make('p',r.flavor+'　·　'+({none:'無酒精',light:'輕盈',medium:'適中',strong:'濃烈'})[r.strength]+'　·　'+r.method),
    make('small',r.strength==='none'?'無酒精配方':'酒感依酒類分量占比粗估，不代表實際酒精濃度。'))
  if(r.pref){
    const context=[r.offline?'不限':r.pref.occasion,r.pref.flavor].filter(x=>x&&x!=='不限')
    if(context.length)box.append(make('small','這次的偏好 · '+context.join('、')))
    box.append(make('p',r.reason,'why'))
  }
  box.append(make('h2','材料與分量'))
  if(r.compare!==false)box.append(make('small','已備 '+r.available.length+'/'+r.parts.length+' 種必要材料，不計分量、冰塊及裝飾。'))
  amounts(box,r)
  const steps=make('ol')
  r.steps.forEach(step=>steps.append(make('li',step)))
  box.append(make('h2','調製方式'),steps,make('p',r.glass+'　·　'+ice+'　·　'+(r.garnish==='無'?'無裝飾':'裝飾用'+r.garnish)))
  if(r.source){
    const link=make('a','查看 '+(r.source.publisher==='International Bartenders Association'?'IBA':r.source.publisher)+' 原始配方 ↗')
    link.href=r.source.url;link.target='_blank';link.rel='noopener noreferrer'
    box.append(link)
  }
  const photo=make('section',undefined,'pane photo')
  const controls=make('details'),model=make('select')
  const label=make('label','圖片模型')
  label.append(model)
  controls.append(make('summary','進階設定'),label)
  model.setAttribute('aria-label','圖片模型')
  for(const id of ['Pic-small','Pic-large']) model.add(new Option(id==='Pic-small'?'Pic-small · 快速生成（預設）':'Pic-large · 精細構圖',id))
  const output=make('div',undefined,'output'),msg=make('p','','message')
  msg.setAttribute('role','status')
  const cacheKey='versions-'+JSON.stringify([r.name,r.parts,r.visual,r.glass,r.ice,r.garnish,r.image_prompt])
  let versions=[]
  try{versions=JSON.parse(sessionStorage.getItem(cacheKey))||[]}catch{}
  versions=[...new Map([...(r.versions||[]),...versions].map(j=>[j.job_id,j])).values()]
  const picture=(job)=>{
    const img=make('img')
    img.src=job.url
    img.alt=r.name+' · '+job.model
    return img
  }
  const duration=j=>((Date.parse(j.finished)-Date.parse(j.created))/1000).toFixed(1)+' 秒'
  function display(job=versions.find(j=>j.model===model.value)){
    output.replaceChildren()
    generate.textContent=job?'重新生成（使用額度）':'生成成品圖'
    msg.textContent=''
    if(!job)return
    const others=versions.filter(v=>v.job_id!==job.job_id)
    const actions=make('div',undefined,'chips')
    if(others.length){
      const select=make('select')
      select.setAttribute('aria-label','查看圖片版本')
      for(const v of versions)select.add(new Option(v.model+' · '+new Date(v.created).toLocaleString('zh-TW'),v.job_id))
      select.value=job.job_id
      select.onchange=()=>{
        const v=versions.find(x=>x.job_id===select.value)
        model.value=v.model
        display(v)
      }
      output.append(select)
      const other=others.find(x=>x.model!==job.model)||others[0]
      actions.append(button('比較圖片',()=>{
        const grid=make('div',undefined,'choices')
        for(const v of [job,other]){
          const f=make('figure')
          f.append(picture(v),make('figcaption',v.model+' · '+duration(v)))
          grid.append(f)
        }
        dialog('圖片比較',grid)
      }))
    }
    actions.append(button('放大查看',()=>dialog(r.name,picture(job))))
    const img=make('img'),link=make('a','下載原圖 ↓')
    img.src=link.href=job.url
    img.alt=r.name+' · '+job.label
    link.download=r.english+'.'+job.format
    img.onerror=()=>{msg.textContent='圖片無法載入，請確認本機服務仍在執行。'}
    const figure=make('figure'),caption=make('figcaption',job.label+' · '+job.model+' · '+duration(job))
    caption.append(link)
    figure.append(img,caption)
    const info=make('details')
    info.append(make('summary','查看 Image Prompt'),make('p',job.prompt))
    output.append(figure,actions,info)
  }
  const generate=button('生成成品圖',async()=>{
    const regenerate=versions.some(v=>v.model===model.value)
    if(regenerate&&!confirm('會使用一次圖片額度，原圖會保留。確定重新生成？'))return
    const previous=generate.textContent
    const selector=output.querySelector('select')
    if(selector)selector.disabled=true
    generate.disabled=model.disabled=true
    photo.setAttribute('aria-busy','true')
    const start=Date.now()
    const timer=setInterval(()=>generate.textContent='已等待 '+Math.floor((Date.now()-start)/1000)+' 秒',1000)
    msg.textContent='正在送出生成請求…'
    try{
      let job=await api('images',post({recipe_id:r.recipe_id,model:model.value,regenerate}))
      while(!['success','error'].includes(job.status)){
        msg.textContent=job.status==='saving'?'正在儲存…':'正在生成圖片…'
        await new Promise(resolve=>setTimeout(resolve,1800))
        job=await api('images/'+job.job_id)
      }
      if(job.status==='error')throw Error(({timeout:'等待圖片逾時，請稍後再試。',http_429:'圖片額度或頻率已達上限。',invalid_response:'無法讀取圖片格式。'})[job.error]||'圖片生成失敗（'+job.error+'）。')
      versions=[job,...versions.filter(v=>v.job_id!==job.job_id)]
      try{sessionStorage.setItem(cacheKey,JSON.stringify(versions))}catch{}
      display(job)
      if(innerWidth<761&&photo.isConnected)photo.scrollIntoView({block:'start'})
    }catch(e){msg.textContent=e.message+' 酒譜已保留。'}
    finally{
      clearInterval(timer)
      if(selector)selector.disabled=false
      if(msg.textContent)generate.textContent=previous
      generate.disabled=model.disabled=false
      photo.removeAttribute('aria-busy')
    }
  },'primary')
  if(versions[0]&&['Pic-small','Pic-large'].includes(versions[0].model))model.value=versions[0].model
  model.onchange=()=>display()
  display(versions[0])
  photo.append(make('h2','成品圖'),make('small',r.glass+' · '+r.visual+' · '+ice+' · '+(r.garnish==='無'?'無裝飾':r.garnish)),output,msg,generate,controls)
  if(!aiReady){
    controls.hidden=generate.hidden=true
    photo.append(make('p','即時生圖需要 iAI 金鑰。你可以先查看過去的生成範例。','why'),button('看 AI 生成範例',()=>$('examples').click(),'link'))
  }
  layout.append(box,photo)
  return layout
}
async function init(){
  try{
    ;[ingredients,classics]=await Promise.all([api('ingredients'),api('classics')])
    for(const item of ingredients) for(const n of item.aliases){
      aliases.set(key(n),item.aliases[0])
    }
    for(const item of ingredients)if(item.alcohol)alcohol.add(item.aliases[0])
    for(const n of new Set(classics.flatMap(c=>c.ingredients).filter(n=>alcohol.has(n))))$('base').add(new Option(n,n))
    for(const f of new Set(classics.map(c=>c.flavor)))$('flavor').add(new Option(f,f))
    const status=await api('capabilities')
    aiReady=status.ai
    $('engine').options[1].disabled=!aiReady
    $('engine').value=aiReady?'ai':'local'
    $('submit').disabled=false
    syncEngine()
    if(!aiReady&&status.reason!=='missing_key')$('access').textContent='iAI 設定有誤，請檢查 .env。目前可用本機酒譜比對。'
    restore();route()
  }catch(e){$('notice').textContent=e.message}
}
init()
