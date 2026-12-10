const $ = (s, root=document) => root.querySelector(s);
const $$ = (s, root=document) => [...root.querySelectorAll(s)];
const state = {students:[], schema:null, page:0, pageSize:12, charts:{}};
const esc = (v) => String(v ?? '—').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function api(url, options={}) {
  const res = await fetch(url, {headers:{'Content-Type':'application/json', ...(options.headers||{})}, ...options});
  let body; try { body = await res.json(); } catch { body = {}; }
  if (!res.ok) throw new Error(body.error || `Request failed (${res.status})`);
  return body;
}
function notify(message) { const el=$('#toast'); if(!el)return; el.textContent=message; el.classList.add('show'); setTimeout(()=>el.classList.remove('show'),3200); }
function showNotice(el, message, kind='neutral') { if(!el)return; el.textContent=message; el.className=`notice notice-${kind}`; }
function chart(id, config) { const el=$(`#${id}`); if(!el || !window.Chart)return; if(state.charts[id])state.charts[id].destroy(); state.charts[id]=new Chart(el,config); }
const colors=['#57728b','#689b96','#c99751','#a8615f','#8997a0','#7d8f72','#a98d74','#7b78a4'];
const baseOptions={responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{backgroundColor:'#293a48',padding:11,displayColors:false}},scales:{x:{grid:{display:false},ticks:{color:'#77838b'}},y:{grid:{color:'#e9e7e0'},ticks:{color:'#77838b'}}}};

async function loadDashboard(){
 const notice=$('#datasetNotice');
 try { const d=await api('/api/dashboard');
  if(!d.available){showNotice(notice,d.message,'warning');return;}
  $('#metricStudents').textContent=d.rows.toLocaleString(); $('#metricRows').textContent=`${Object.keys(d.columns).length} dataset fields`;
  $('#metricLow').textContent=d.risk_label_mapping_configured?d.low_risk_count:'—'; $('#metricHigh').textContent=d.risk_label_mapping_configured?d.high_risk_count:'—';
  $('#observations').innerHTML=(d.observations.length?d.observations:['No notable data observations can be calculated from the available fields.']).map(x=>`<li>${esc(x)}</li>`).join('');
  $('#recentPredictions').innerHTML=d.recent_predictions.length?d.recent_predictions.map(p=>`<div class="compact-row"><div><strong>${esc(outcomeText(p.predicted_label))}</strong><small>${esc(p.created_at)}</small></div><span class="risk-tag ${riskClass(p.predicted_label)}">${esc(p.model_name)}</span></div>`).join(''):'<p class="muted">No saved predictions yet.</p>';
  const fields=Object.keys(d.distributions||{}); const select=$('#distributionField'); select.innerHTML=fields.map(f=>`<option>${esc(f)}</option>`).join('');
  const drawDist=()=>{const f=select.value; chart('distributionChart',{type:'bar',data:{labels:Object.keys(d.distributions[f]||{}),datasets:[{data:Object.values(d.distributions[f]||{}),backgroundColor:colors[0],borderRadius:3,maxBarThickness:34}]},options:{...baseOptions,scales:{...baseOptions.scales,x:{...baseOptions.scales.x,ticks:{...baseOptions.scales.x.ticks,maxRotation:0,autoSkip:true}},y:{...baseOptions.scales.y,beginAtZero:true}}}})};
  select.addEventListener('change',drawDist);drawDist();
  const entries=Object.entries(d.averages||{}); chart('indicatorChart',{type:'bar',data:{labels:entries.map(x=>x[0]),datasets:[{data:entries.map(x=>x[1]),backgroundColor:entries.map((_,i)=>colors[i%colors.length]),borderRadius:3,maxBarThickness:32}]},options:{...baseOptions,indexAxis:'y',scales:{x:{...baseOptions.scales.y,beginAtZero:true},y:{...baseOptions.scales.x}}}});
 } catch(e){showNotice(notice,e.message,'error');}
}

async function loadStudents(){
 try {const data=await api('/api/students'); if(!data.available){$('#studentBody').innerHTML='<tr><td colspan="6" class="empty-cell">Add the Kaggle CSV to view records.</td></tr>';return;}
  state.students=data.rows; state.schema=data.schema; const cols=data.schema.columns;
  $('#studentHead').innerHTML=`<tr>${cols.slice(0,5).map(c=>`<th>${esc(c)}</th>`).join('')}<th></th></tr>`;
  const filter=$('#studentFilter'); filter.innerHTML='<option value="">All records</option>'+cols.map(c=>`<option value="${esc(c)}">${esc(c)}</option>`).join('');
  function draw(){const search=$('#studentSearch').value.toLowerCase(), field=filter.value; let rows=state.students.filter(r=>JSON.stringify(r.data).toLowerCase().includes(search)); if(field) rows=rows.slice().sort((a,b)=>String(a.data[field]??'').localeCompare(String(b.data[field]??''),undefined,{numeric:true}));
   const pages=Math.max(1,Math.ceil(rows.length/state.pageSize)); state.page=Math.min(state.page,pages-1); const shown=rows.slice(state.page*state.pageSize,(state.page+1)*state.pageSize);
   $('#studentBody').innerHTML=shown.length?shown.map(r=>`<tr>${cols.slice(0,5).map(c=>`<td>${esc(r.data[c])}</td>`).join('')}<td><a class="table-link" href="/students/${encodeURIComponent(r.source_id)}">View <i class="bi bi-arrow-up-right"></i></a></td></tr>`).join(''):`<tr><td colspan="6" class="empty-cell">No matching records.</td></tr>`;
   $('#tableCount').textContent=`${rows.length} records · Page ${state.page+1} of ${pages}`; $('#previousPage').disabled=state.page===0;$('#nextPage').disabled=state.page>=pages-1;
  }
  $('#studentSearch').addEventListener('input',()=>{state.page=0;draw()});filter.addEventListener('change',()=>{state.page=0;draw()});$('#previousPage').onclick=()=>{state.page--;draw()};$('#nextPage').onclick=()=>{state.page++;draw()};
  $('#studentSchemaNote').textContent=data.id_notice||'Source fields are read directly from the dataset.';draw();loadOperationalRecords(data.schema);initStudentAccounts();
 } catch(e){$('#studentBody').innerHTML=`<tr><td class="empty-cell">${esc(e.message)}</td></tr>`;}
}

function initStudentAccounts(){
 const form=$('#studentAccountForm'),body=$('#studentAccountBody');if(!form||!body)return;
 async function draw(){try{const result=await api('/api/student-accounts');body.innerHTML=result.accounts.length?result.accounts.map(a=>`<tr><td>${esc(a.username)}</td><td>${esc(a.source_id)}</td><td>${esc(a.created_at)}</td><td><button class="button button-secondary button-small" data-revoke="${a.id}">Revoke access</button></td></tr>`).join(''):'<tr><td colspan="4" class="empty-cell">No student logins have been created.</td></tr>';$$('[data-revoke]',body).forEach(button=>button.onclick=async()=>{if(!window.confirm('Revoke this student login?'))return;try{await api(`/api/student-accounts/${button.dataset.revoke}`,{method:'DELETE'});notify('Student access revoked');draw()}catch(e){notify(e.message)}})}catch(e){body.innerHTML=`<tr><td colspan="4" class="empty-cell">${esc(e.message)}</td></tr>`}}
 form.onsubmit=async event=>{event.preventDefault();const values=Object.fromEntries(new FormData(form));try{await api('/api/student-accounts',{method:'POST',body:JSON.stringify(values)});notify('Student login created. Share the username and initial password privately.');form.reset();draw()}catch(e){notify(e.message)}};
 draw();
}

async function loadOperationalRecords(schema){
 if(!schema)return;
 const form=$('#recordForm'), fields=$('#recordFields');
 fields.innerHTML=schema.columns.map(name=>{const numeric=/int|float/.test(schema.types[name]||'');const options=schema.options?.[name]||[];const control=schema.flags?.includes(name)?`<select name="${esc(name)}"><option value="">Choose</option>${['No','Yes'].map(v=>`<option>${v}</option>`).join('')}</select>`:options.length?`<select name="${esc(name)}"><option value="">Choose</option>${options.map(v=>`<option value="${esc(v)}">${esc(v)}</option>`).join('')}</select>`:`<input name="${esc(name)}" type="${numeric?'number':'text'}" ${numeric?'step="any"':''}>`;return `<label>${esc(name)}${control}</label>`}).join('');
 let editingId=null;
 function reset(){editingId=null;form.reset();$('#recordEditor summary').textContent='Add application record';$('#cancelEdit').classList.add('hidden');}
 $('#cancelEdit').onclick=reset;
 form.onsubmit=async e=>{e.preventDefault();const data={};for(const [name,val] of new FormData(form)){const el=$(`[name="${CSS.escape(name)}"]`,form);data[name]=val===''?null:(el.type==='number'?Number(val):val)}
  try{await api(editingId?`/api/students/${editingId}`:'/api/students',{method:editingId?'PUT':'POST',body:JSON.stringify({data})});notify(editingId?'Record updated':'Record added');reset();drawRecords();}
  catch(err){notify(err.message);}
 };
 async function drawRecords(){try{const payload=await api('/api/records');const records=payload.records;const cols=schema.columns.slice(0,5);
  $('#appRecordHead').innerHTML=`<tr>${cols.map(c=>`<th>${esc(c)}</th>`).join('')}<th>Updated</th><th></th></tr>`;
  $('#appRecordBody').innerHTML=records.length?records.map(r=>`<tr>${cols.map(c=>`<td>${esc(r.data[c])}</td>`).join('')}<td>${esc(r.updated_at)}</td><td><button class="button button-secondary button-small" data-edit="${r.id}">Edit</button> <button class="button button-secondary button-small" data-delete="${r.id}">Delete</button></td></tr>`).join(''):`<tr><td colspan="${cols.length+2}" class="empty-cell">No application-managed records have been added.</td></tr>`;
  $$('[data-edit]', $('#appRecordBody')).forEach(button=>button.onclick=()=>{const r=records.find(x=>x.id===Number(button.dataset.edit));if(!r)return;editingId=r.id;for(const name of schema.columns){const input=$(`[name="${CSS.escape(name)}"]`,form);input.value=r.data[name]??'';}$('#recordEditor').open=true;$('#recordEditor summary').textContent='Edit application record';$('#cancelEdit').classList.remove('hidden');$('#recordEditor').scrollIntoView({behavior:'smooth',block:'center'});});
  $$('[data-delete]', $('#appRecordBody')).forEach(button=>button.onclick=async()=>{if(!window.confirm('Delete this application-managed record?'))return;try{await api(`/api/students/${button.dataset.delete}`,{method:'DELETE'});notify('Record deleted');drawRecords()}catch(err){notify(err.message)}});
 }catch(err){$('#appRecordBody').innerHTML=`<tr><td class="empty-cell">${esc(err.message)}</td></tr>`}}
 drawRecords();
}

async function loadProfile(){
 try{const d=await api(`/api/students/${encodeURIComponent(window.STUDENT_SOURCE_ID)}`); $('#profileFields').innerHTML=Object.entries(d.data).map(([k,v])=>`<div class="field-item"><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join(''); $('#profileRecommendations').innerHTML=d.recommendations.map(x=>`<li>${esc(x)}</li>`).join(''); $('#profileHistory').innerHTML=d.predictions.length?d.predictions.map(p=>`<div class="compact-row"><div><strong>${esc(outcomeText(p.predicted_label))}</strong><small>${esc(p.created_at)}</small></div><span>${esc(p.model_name)}</span></div>`).join(''):'<p class="muted">No prediction history is linked to this source record.</p>'; }catch(e){notify(e.message);}
}

async function loadModel(){
 const note=$('#modelNotice'); try{const m=await api('/api/model');if(!m.available){showNotice(note,m.message,'warning');return;}$('#modelContent').classList.remove('hidden');
 const selector=$('#modelSelector');if(selector){selector.innerHTML=(m.available_models||Object.keys(m.metrics)).map(n=>`<option value="${esc(n)}">${esc(n)}</option>`).join('');selector.value=m.selected_model;selector.disabled=false;selector.onchange=async()=>{selector.disabled=true;try{await api('/api/model/select',{method:'POST',body:JSON.stringify({model_name:selector.value})});notify(`${selector.value} selected for predictions`);await loadModel();}catch(e){notify(e.message);selector.value=m.selected_model;}finally{selector.disabled=false;}};}
 const chosen=m.metrics[m.selected_model];$('#modelMetrics').innerHTML=[['Selected model',m.selected_model],['Training records',m.trained_rows],['Held-out records',m.test_rows]].map(([l,v])=>`<div class="metric"><span class="metric-label">${esc(l)}</span><strong class="metric-text">${esc(v)}</strong></div>`).join('');
 const names=Object.keys(m.metrics);$('#modelTable').innerHTML=`<thead><tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th></tr></thead><tbody>${names.map(n=>{const x=m.metrics[n];return `<tr><td>${esc(n)}${n===m.selected_model?' <span class="selected-tag">Selected</span>':''}</td><td>${(x.accuracy*100).toFixed(1)}%</td><td>${(x.precision_weighted*100).toFixed(1)}%</td><td>${(x.recall_weighted*100).toFixed(1)}%</td><td>${(x.f1_weighted*100).toFixed(1)}%</td></tr>`}).join('')}</tbody>`;
 $('#confusionTable').innerHTML=`<thead><tr><th>Actual / predicted</th>${chosen.labels.map(x=>`<th>${esc(outcomeText(x))}</th>`).join('')}</tr></thead><tbody>${chosen.labels.map((l,i)=>`<tr><th>${esc(outcomeText(l))}</th>${chosen.confusion_matrix[i].map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody>`;
 if(m.feature_importance?.length){const max=Math.max(...m.feature_importance.map(x=>x.value),0.000001);$('#featureImportanceList').innerHTML=m.feature_importance.map(x=>`<div class="importance-row"><span>${esc(x.feature.replace(/^numeric__|^categorical__/,'').replaceAll('_',' '))}</span><div class="importance-track"><i style="width:${(x.value/max*100).toFixed(1)}%"></i></div><strong>${(x.value*100).toFixed(1)}%</strong></div>`).join('');}else $('#importanceEmpty').classList.remove('hidden');
 }catch(e){showNotice(note,e.message,'error');}
}

async function initPrediction(){
 const note=$('#predictionNotice'), form=$('#predictionForm');let model;
 try{model=await api('/api/model');if(!model.available){showNotice(note,model.message,'warning');form.classList.add('hidden');return;}
 const fields=$('#predictionFields'); const typeMap=model.feature_types||{}, optionMap=model.feature_options||{}, bounds=model.feature_bounds||{}, steps=model.feature_steps||{};
 const labels={age:'Student age',weekly_work_hours:'Weekly work hours',course_type:'Course category',study_mode:'Study mode',semester:'Current semester',units_enrolled:'Units enrolled',attendance_rate:'Attendance rate (%)',assignments_submitted_rate:'Assignments submitted (%)',library_visits_per_month:'Library visits per month',extracurricular_activities:'Extracurricular activities',missed_deadlines:'Missed deadlines',stress_level:'Stress level',sleep_hours:'Sleep hours per day'};
 const help={age:'Age in years.',weekly_work_hours:'Hours spent working per week.',course_type:'Choose the student’s course area.',study_mode:'Choose the current study mode.',semester:'Current semester number.',units_enrolled:'Number of units enrolled this semester.',attendance_rate:'Percentage from 0 to 100.',assignments_submitted_rate:'Submitted assignment percentage from 0 to 100.',library_visits_per_month:'Library visits during a typical month.',extracurricular_activities:'Whether the student participates in extracurricular activities.',missed_deadlines:'Number of missed assignments or deadlines.',stress_level:'Recorded stress score from the dataset scale.',sleep_hours:'Average sleep hours per day.'};
 fields.innerHTML=model.features.map(name=>{const numeric=typeMap[name]==='number';const options=optionMap[name]||[];const range=bounds[name]||{};const control=numeric?`<input name="${esc(name)}" type="number" min="${range.min??''}" max="${range.max??''}" step="${steps[name]??'any'}" required>`:`<select name="${esc(name)}" required><option value="">Choose ${esc(labels[name]||name)}</option>${options.map(v=>`<option value="${esc(v)}">${esc(v)}</option>`).join('')}</select>`;return `<label>${esc(labels[name]||name)}${control}<small class="muted">${esc(help[name]||name)}${numeric&&range.min!==undefined?` Observed range: ${range.min}–${range.max}.`:''}</small></label>`}).join('');
 form.onsubmit=async e=>{e.preventDefault();const values={};for(const [k,v] of new FormData(form)){const input=$(`[name="${CSS.escape(k)}"]`,form);values[k]=input.type==='number'?Number(v):v;}
  const result=$('#predictionResult');result.innerHTML='<p class="muted">Calculating estimate…</p>';
  try{const p=await api('/api/predict',{method:'POST',body:JSON.stringify({features:values})});renderPredictionResult(p,values);}
  catch(err){result.innerHTML=`<div class="alert alert-error">${esc(err.message)}</div>`;}
 };
 }catch(e){showNotice(note,e.message,'error');}
}
function outcomeText(label){const key=String(label);if(key==='0')return 'No dropout predicted';if(key==='1')return 'Dropout predicted';return key;}
function riskClass(label){const key=String(label);return key==='1'||/high|dropout predicted/i.test(key)?'risk-high':key==='0'||/low|no dropout/i.test(key)?'risk-low':'risk-neutral';}
function renderPredictionResult(p,values){const result=$('#predictionResult');const dropoutProbability=p.probabilities?.['1'];const probs=Object.entries(p.probabilities||{}).map(([l,v])=>`<div class="prob-row"><span>${esc(outcomeText(l))}</span><div class="prob-track"><i style="width:${Math.max(0,Math.min(v*100,100))}%"></i></div><strong>${(v*100).toFixed(1)}%</strong></div>`).join('');result.innerHTML=`<p class="eyebrow">MODEL ESTIMATE</p><span class="risk-tag ${riskClass(p.label)}">${esc(outcomeText(p.label))}</span><h2 class="result-label">${esc(outcomeText(p.label))}</h2><p class="muted">Estimated outcome: ${esc(p.target)}.</p>${dropoutProbability===undefined?'':`<div class="probability-callout"><span>Estimated dropout probability</span><strong>${(dropoutProbability*100).toFixed(1)}%</strong></div>`}${probs?`<div class="prob-list"><h3>Estimated outcome probabilities</h3>${probs}</div>`:''}<div class="result-section"><h3>Support suggestions</h3><ul class="observation-list">${p.recommendations.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div><p class="footnote">${esc(p.disclaimer)}</p>`;}
async function loadAnalytics(){
 const note=$('#analyticsNotice');try{const d=await api('/api/analytics');if(d.available===false){showNotice(note,'Add the Kaggle CSV to view analytics.','warning');return;}const cols=Object.keys(d.distributions||{}),select=$('#analyticsField');select.innerHTML=cols.map(c=>`<option>${esc(c)}</option>`).join('');const draw=()=>{const f=select.value;chart('analyticsDistribution',{type:'bar',data:{labels:Object.keys(d.distributions[f]||{}),datasets:[{data:Object.values(d.distributions[f]||{}),backgroundColor:colors[1],borderRadius:3}]},options:{...baseOptions,scales:{...baseOptions.scales,y:{...baseOptions.scales.y,beginAtZero:true}}}})};select.onchange=draw;draw();
 const rows=Object.entries(d.missing||{});$('#qualityBody').innerHTML=rows.map(([k,v])=>`<tr><td>${esc(k)}</td><td>${esc(d.numeric.includes(k)?'Numeric':'Categorical')}</td><td>${v}</td><td>${(v/d.rows*100).toFixed(1)}%</td></tr>`).join(''); const corr=Object.keys(d.correlation||{});$('#correlationTable').innerHTML=corr.length?`<thead><tr><th></th>${corr.map(c=>`<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${corr.map(a=>`<tr><th>${esc(a)}</th>${corr.map(b=>`<td>${d.correlation[a][b]===null?'—':d.correlation[a][b]}</td>`).join('')}</tr>`).join('')}</tbody>`:'<tbody><tr><td>No numeric columns available.</td></tr></tbody>';
 }catch(e){showNotice(note,e.message,'error');}}

async function loadRisk(){const body=$('#riskBody');body.innerHTML='<tr><td colspan="5" class="empty-cell">Scoring dataset records…</td></tr>';try{const data=await api('/api/at-risk');if(!data.available){showNotice(document.querySelector('.notice'),data.message,'warning');body.innerHTML='<tr><td colspan="5" class="empty-cell">Risk estimates are not available.</td></tr>';$('#riskCount').textContent='Model unavailable';return;}const filtered=data.rows;$('#riskCount').textContent=`${data.total.toLocaleString()} dropout estimates${data.truncated?' · showing the 1,000 highest probabilities':''}`;function draw(){const q=$('#riskSearch').value.toLowerCase();const list=filtered.filter(p=>`${p.source_id} ${JSON.stringify(p.input)}`.toLowerCase().includes(q));body.innerHTML=list.length?list.map(p=>`<tr><td><a class="table-link" href="/students/${encodeURIComponent(p.source_id)}">${esc(p.source_id)}</a></td><td><span class="risk-tag risk-high">${esc(outcomeText(p.predicted_label))}</span></td><td>${p.probability===null?'Not available':(p.probability*100).toFixed(1)+'%'}</td><td>${esc(p.model_name)}</td><td>${Object.entries(p.input).slice(0,3).map(([k,v])=>`${esc(k)}: ${esc(v)}`).join(' · ')}</td></tr>`).join(''):'<tr><td colspan="5" class="empty-cell">No matching student estimates.</td></tr>'}$('#riskSearch').addEventListener('input',draw);draw();}catch(e){body.innerHTML=`<tr><td colspan="5" class="empty-cell">${esc(e.message)}</td></tr>`;$('#riskCount').textContent='Could not load';}}
$('#reportLookup')?.addEventListener('submit',e=>{e.preventDefault();window.location.href=`/reports/student/${encodeURIComponent($('#reportStudentId').value)}.html`});
$('#menuToggle')?.addEventListener('click',()=>$('#sidebar').classList.toggle('open'));
document.addEventListener('DOMContentLoaded',()=>{if($('#dashboardContent'))loadDashboard();if($('#studentBody'))loadStudents();if($('#profileFields'))loadProfile();if($('#predictionForm'))initPrediction();if($('#analyticsDistribution'))loadAnalytics();if($('#modelContent'))loadModel();if($('#riskBody'))loadRisk();});
