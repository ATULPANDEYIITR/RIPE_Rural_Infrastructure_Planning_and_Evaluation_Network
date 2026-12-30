'use strict';
const $ = (id) => document.getElementById(id);
const state = { projects: [], categories: {}, statuses: {}, criteria: [], dashboard: null, regions: null, lifecycle: null, scenario: null };
const fmt = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 });
const inr = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(Number(n || 0));
const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const compact = (n) => Number(n) >= 10000000 ? '₹' + (Number(n) / 10000000).toFixed(2) + ' Cr' : Number(n) >= 100000 ? '₹' + (Number(n) / 100000).toFixed(1) + ' L' : inr(n);
function notify(message, error) {
  const el = document.createElement('div');
  el.className = 'toast' + (error ? ' toast-error' : '');
  el.textContent = message;
  $('toast-region').append(el);
  window.setTimeout(() => el.remove(), 4200);
}
async function api(path, options) {
  const opts = options || {};
  const response = await fetch(path, Object.assign({}, opts, { headers: Object.assign({}, opts.body ? {'Content-Type':'application/json'} : {}, opts.headers || {}) }));
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(payload.error && payload.error.message || 'Request failed (' + response.status + ').');
  return payload;
}
function section(name) {
  document.querySelectorAll('.page-section').forEach((el) => { el.hidden = el.id !== 'section-' + name; });
  document.querySelectorAll('.nav-item').forEach((el) => {
    const active = el.dataset.section === name;
    el.classList.toggle('is-active', active);
    if (active) el.setAttribute('aria-current', 'page'); else el.removeAttribute('aria-current');
  });
  $('page-context').textContent = ({overview:'Overview',portfolio:'Project portfolio',budget:'Budget simulator',methodology:'Methodology'})[name] || 'Overview';
  $('main-content').focus({preventScroll:true});
}
function fillOptions() {
  const categories = Object.entries(state.categories).map(([k,v]) => '<option value="' + esc(k) + '">' + esc(v) + '</option>').join('');
  const statuses = Object.entries(state.statuses).map(([k,v]) => '<option value="' + esc(k) + '">' + esc(v) + '</option>').join('');
  $('category-filter').insertAdjacentHTML('beforeend', categories);
  $('status-filter').insertAdjacentHTML('beforeend', statuses);
  $('field-category').innerHTML = categories;
  $('field-status').innerHTML = statuses;
  $('weight-list').innerHTML = state.criteria.map((c) => '<div class="weight-row"><div class="weight-row-title"><span>' + esc(c.label) + '</span><strong>' + c.weight_percent + '%</strong></div><div class="weight-track"><span style="width:' + c.weight_percent + '%"></span></div><small>Rate from 1 (low) to 5 (high)</small></div>').join('');
  $('score-fields').innerHTML = state.criteria.map((c) => '<label class="score-field"><span><strong>' + esc(c.label) + '</strong><small>' + c.weight_percent + '% weight</small></span><select name="factor-' + esc(c.key) + '" aria-label="' + esc(c.label) + ' rating">' + [1,2,3,4,5].map((v) => '<option value="' + v + '"' + (v === 3 ? ' selected' : '') + '>' + v + ' / 5</option>').join('') + '</select></label>').join('');
}
function drawRegional() {
  const data = state.regions || {};
  const regions = data.regions || [];
  const kpis = [
    [fmt.format(data.state_count || 0), 'States'],
    [fmt.format(data.district_count || 0), 'Districts'],
    [Number(data.largest_district_share_percent || 0).toFixed(1) + '%', 'Largest district share']
  ];
  $('regional-kpis').innerHTML = kpis.map(([value,label]) => '<span class="regional-kpi"><strong>' + esc(value) + '</strong><small>' + esc(label) + '</small></span>').join('');
  const maxInvestment = Math.max(1, ...regions.map((region) => Number(region.investment || 0)));
  $('region-chart').innerHTML = regions.length ? regions.map((region) => {
    const share = Number(region.investment_share_percent || 0);
    const width = Math.max(2, Number(region.investment || 0) / maxInvestment * 100);
    return '<div class="region-row"><div class="region-row-head"><div class="region-name"><strong>' + esc(region.district) + '</strong><small>' + esc(region.state) + ' · ' + fmt.format(region.project_count) + (region.project_count === 1 ? ' project' : ' projects') + '</small></div><div class="region-investment"><strong>' + compact(region.investment) + '</strong><small>' + share.toFixed(1) + '% of portfolio</small></div></div><div class="region-track"><span style="width:' + width.toFixed(1) + '%"></span></div></div>';
  }).join('') : '<div class="empty-inline">Add projects with state and district details to see regional investment distribution.</div>';
  $('regional-note').textContent = data.notice || 'Regional groupings use the state and district labels entered in project records.';
}
function drawLifecycle() {
  const data = state.lifecycle || {};
  const horizon = Number(data.horizon_years || 5);
  const metrics = [
    ['Capital cost', compact(data.capital_cost_total)],
    ['Annual operating cost', compact(data.annual_operating_cost_total)],
    [horizon + '-year operating cost', compact(data.operating_cost_over_horizon)],
    ['Lifecycle cost estimate', compact(data.lifecycle_cost_total)],
    ['Operating-cost share', Number(data.operating_cost_share_percent || 0).toFixed(1) + '%']
  ];
  $('lifecycle-summary').innerHTML = metrics.map(([label,value],index) => '<div class="lifecycle-metric' + (index === 3 ? ' lifecycle-metric-primary' : '') + '"><span>' + esc(label) + '</span><strong>' + esc(value) + '</strong></div>').join('');
  const projects = data.top_projects || [];
  const maxCost = Math.max(1, ...projects.map((project) => Number(project.lifecycle_cost || 0)));
  $('lifecycle-projects').innerHTML = projects.length ? projects.map((project) => {
    const width = Math.max(2, Number(project.lifecycle_cost || 0) / maxCost * 100);
    return '<div class="lifecycle-project-row"><div class="lifecycle-project-meta"><div><strong>' + esc(project.name) + '</strong><small>' + esc(project.district) + ', ' + esc(project.state) + ' · ' + esc(state.categories[project.category] || project.category) + '</small></div><strong>' + compact(project.lifecycle_cost) + '</strong></div><div class="lifecycle-track"><span style="width:' + width.toFixed(1) + '%"></span></div></div>';
  }).join('') : '<div class="empty-inline">Add project records to calculate lifecycle cost exposure.</div>';
  $('lifecycle-note').textContent = data.notice || 'Undiscounted estimate using constant annual operating costs.';
}
async function loadLifecycle() {
  const years = $('lifecycle-years').value || '5';
  try {
    state.lifecycle = await api('/api/analytics/lifecycle?years=' + encodeURIComponent(years));
    drawLifecycle();
  } catch (error) {
    notify('Could not refresh lifecycle estimate: ' + error.message, true);
  }
}
function draw() {
  drawRegional();
  drawLifecycle();
  const d = state.dashboard || {};
  $('metric-projects').textContent = fmt.format(d.project_count || 0);
  $('metric-active').textContent = fmt.format(d.active_count || 0) + ' active';
  $('metric-investment').textContent = compact(d.total_estimated_cost);
  $('metric-beneficiaries').textContent = fmt.format(d.total_beneficiaries || 0);
  $('metric-priority').textContent = Number(d.average_priority_score || 0).toFixed(1) + '%';
  $('snapshot-date').textContent = new Intl.DateTimeFormat('en-IN',{day:'2-digit',month:'short',year:'numeric'}).format(new Date());
  const top = d.top_projects || [];
  $('priority-list').innerHTML = top.length ? top.slice(0,4).map((p,i) => '<div class="priority-row"><span class="priority-rank">0' + (i+1) + '</span><div class="priority-project"><strong>' + esc(p.name) + '</strong><span>' + esc(p.village) + ', ' + esc(p.district) + ' · ' + esc(state.categories[p.category] || p.category) + '</span></div><div class="priority-score"><strong>' + Number(p.priority.score).toFixed(1) + '</strong><small>/ 100</small></div></div>').join('') : '<div class="empty-inline">Add proposals to see the priority watchlist.</div>';
  const sectors = Object.entries(state.categories).map(([k,v]) => ({label:v,count:Number((d.category_counts || {})[k] || 0)})).filter((x) => x.count).sort((a,b) => b.count-a.count).slice(0,7);
  const max = Math.max(1, ...sectors.map((x) => x.count));
  $('sector-chart').innerHTML = sectors.length ? sectors.map((x) => '<div class="sector-row"><div class="sector-label"><span>' + esc(x.label) + '</span><strong>' + x.count + '</strong></div><div class="sector-track"><span style="width:' + Math.max(5,x.count/max*100) + '%"></span></div></div>').join('') : '<div class="empty-inline">Sector data will appear after your first project is added.</div>';
  const statuses = Object.entries(state.statuses).map(([k,v]) => ({key:k,label:v,count:Number((d.status_counts || {})[k] || 0)}));
  $('status-strip').innerHTML = d.project_count ? '<div class="status-bar" role="img" aria-label="Project status distribution">' + statuses.filter(x=>x.count).map(x=>'<span class="bar-' + esc(x.key) + '" style="width:' + x.count/d.project_count*100 + '%"></span>').join('') + '</div><div class="status-legend">' + statuses.map(x=>'<div class="status-legend-item"><span class="status-swatch bar-' + esc(x.key) + '"></span><span>' + esc(x.label) + '</span><strong>' + x.count + '</strong></div>').join('') + '</div>' : '<div class="empty-inline">Status distribution will appear after your first project is added.</div>';
  const search = $('project-search').value.trim().toLowerCase(), category = $('category-filter').value, status = $('status-filter').value;
  const filtered = state.projects.filter((p) => (!search || [p.name,p.state,p.district,p.block,p.village].join(' ').toLowerCase().includes(search)) && (!category || p.category===category) && (!status || p.status===status));
  $('portfolio-count').textContent = filtered.length + (filtered.length===1 ? ' project' : ' projects');
  $('portfolio-empty').hidden = state.projects.length > 0;
  $('project-table-body').closest('table').hidden = state.projects.length === 0;
  $('project-table-body').innerHTML = filtered.length ? filtered.map((p) => '<tr><td><div class="project-cell"><strong>' + esc(p.name) + '</strong><span>' + esc(p.village) + ', ' + esc(p.block) + ', ' + esc(p.district) + '</span></div></td><td><span class="sector-pill">' + esc(state.categories[p.category] || p.category) + '</span></td><td class="numeric-cell">' + fmt.format(p.beneficiaries) + '</td><td class="numeric-cell">' + inr(p.estimated_cost) + '</td><td><span class="status-badge status-' + esc(p.status) + '">' + esc(state.statuses[p.status] || p.status) + '</span></td><td><span class="score-pill">' + Number(p.priority.score).toFixed(1) + '</span></td><td><div class="row-actions"><button type="button" class="row-action" data-edit="' + esc(p.id) + '" aria-label="Edit ' + esc(p.name) + '">Edit</button><button type="button" class="row-action row-action-danger" data-delete="' + esc(p.id) + '" aria-label="Delete ' + esc(p.name) + '">Delete</button></div></td></tr>').join('') : '<tr><td colspan="7" class="table-empty">' + (state.projects.length ? 'No projects match these filters.' : 'No project records yet.') + '</td></tr>';
}
async function refresh() {
  const pair = await Promise.all([api('/api/projects'),api('/api/dashboard'),api('/api/analytics/regions'),api('/api/analytics/lifecycle?years=' + encodeURIComponent($('lifecycle-years').value || '5'))]);
  state.projects = pair[0].projects || []; state.categories = pair[0].categories || state.categories; state.statuses = pair[0].statuses || state.statuses; state.dashboard = pair[1]; state.regions = pair[2]; state.lifecycle = pair[3]; draw();
}
function openProject(project) {
  const form = $('project-form'); form.reset();
  $('project-id').value = project ? project.id : '';
  $('dialog-title').textContent = project ? 'Edit infrastructure project' : 'Add an infrastructure project';
  $('save-project').textContent = project ? 'Save changes' : 'Save project'; $('form-feedback').textContent = '';
  const year = new Date().getFullYear();
  const defaults = {name:'',category:Object.keys(state.categories)[0] || 'roads',status:'proposed',state:'',district:'',block:'',village:'',description:'',beneficiaries:0,estimated_cost:'',annual_operating_cost:0,start_year:year,target_year:year+1};
  const values = Object.assign({}, defaults, project || {});
  const ids = {name:'field-name',category:'field-category',status:'field-status',state:'field-state',district:'field-district',block:'field-block',village:'field-village',description:'field-description',beneficiaries:'field-beneficiaries',estimated_cost:'field-cost',annual_operating_cost:'field-opex',start_year:'field-start-year',target_year:'field-target-year'};
  Object.entries(ids).forEach(([key,id]) => { $(id).value = values[key] == null ? '' : values[key]; });
  state.criteria.forEach((c) => { const el = form.elements.namedItem('factor-' + c.key); if (el) el.value = String(project ? project[c.key] : 3); });
  $('project-dialog').showModal(); $('field-name').focus();
}
function readForm() {
  const val = (id) => $(id).value;
  const p = {name:val('field-name'),category:val('field-category'),status:val('field-status'),state:val('field-state'),district:val('field-district'),block:val('field-block'),village:val('field-village'),description:val('field-description'),beneficiaries:Number(val('field-beneficiaries')),estimated_cost:Number(val('field-cost')),annual_operating_cost:Number(val('field-opex') || 0),start_year:Number(val('field-start-year')),target_year:Number(val('field-target-year'))};
  state.criteria.forEach((c) => { p[c.key] = Number($('project-form').elements.namedItem('factor-' + c.key).value); }); return p;
}
async function saveProject(event) {
  event.preventDefault(); const form=$('project-form'); if (!form.reportValidity()) return;
  const id=$('project-id').value, button=$('save-project'); button.disabled=true; button.textContent='Saving…';
  try { await api(id ? '/api/projects/' + encodeURIComponent(id) : '/api/projects',{method:id?'PUT':'POST',body:JSON.stringify(readForm())}); $('project-dialog').close(); await refresh(); notify(id?'Project updated.':'Project added to the portfolio.'); }
  catch(e) { $('form-feedback').textContent=e.message; notify(e.message,true); }
  finally { button.disabled=false; button.textContent=id?'Save changes':'Save project'; }
}
async function removeProject(id) {
  const p=state.projects.find(x=>x.id===id); if(!p || !window.confirm('Delete “'+p.name+'”? This action cannot be undone.')) return;
  try { await api('/api/projects/'+encodeURIComponent(id),{method:'DELETE'}); await refresh(); notify('Project deleted.'); } catch(e) { notify(e.message,true); }
}
function showScenario(result) {
  $('scenario-summary').innerHTML = '<div class="scenario-summary-top"><div><p class="eyebrow">SCENARIO SUMMARY</p><h2>'+esc(result.method_label)+'</h2></div><span class="scenario-status">Ready to review</span></div><div class="scenario-budget-row"><div><span>Budget envelope</span><strong>'+inr(result.budget)+'</strong></div><div><span>Selected investment</span><strong>'+inr(result.committed)+'</strong></div></div><div class="budget-progress-label"><span>Budget utilisation</span><strong>'+Number(result.utilization_percent).toFixed(1)+'%</strong></div><div class="budget-progress"><span style="width:'+Math.min(100,result.utilization_percent)+'%"></span></div><div class="scenario-mini-grid"><div><span>Remaining balance</span><strong>'+inr(result.remaining)+'</strong></div><div><span>Beneficiaries represented</span><strong>'+fmt.format(result.selected_beneficiaries)+'</strong></div><div><span>Projects selected</span><strong>'+result.selected_count+' / '+result.eligible_count+'</strong></div></div><p class="scenario-notice"><span class="info-mark">i</span>'+esc(result.notice)+'</p>';
  const selected=result.selected || [];
  $('scenario-projects').innerHTML='<div class="panel-heading"><div><p class="eyebrow">PROPOSED PORTFOLIO</p><h2>Selected projects</h2><p>Projects that fit within the scenario envelope.</p></div><span class="selected-count">'+selected.length+' selected</span></div>'+(selected.length?'<div class="scenario-list">'+selected.map((p,i)=>'<div class="scenario-project-row"><span class="scenario-rank">'+String(i+1).padStart(2,'0')+'</span><div><strong>'+esc(p.name)+'</strong><small>'+esc(p.village)+', '+esc(p.district)+' · '+esc(state.categories[p.category]||p.category)+'</small></div><div class="scenario-project-values"><strong>'+inr(p.estimated_cost)+'</strong><small>'+Number(p.priority.score).toFixed(1)+' priority</small></div></div>').join('')+'</div>':'<div class="empty-inline">No eligible proposals fit this budget. Increase the envelope or review project estimates.</div>')+'<div class="deferred-summary">'+result.deferred.length+' eligible project(s) did not fit the remaining budget. '+result.excluded_count+' project(s) were excluded by status.</div>';
}
async function runScenario(event) {
  event.preventDefault(); const budget=Number($('budget-amount').value);
  if(!Number.isFinite(budget)||budget<0){notify('Enter a valid budget amount.');return;}
  const button=$('budget-form').querySelector('[type=submit]'); button.disabled=true; button.textContent='Building scenario…';
  try { state.scenario=await api('/api/scenarios',{method:'POST',body:JSON.stringify({budget})}); showScenario(state.scenario); }
  catch(e){notify(e.message,true);} finally {button.disabled=false;button.innerHTML='Build scenario <span aria-hidden="true">→</span>';}
}
function csvCell(value) { let s=String(value==null?'':value); if(/^[\s]*[=+\-@]/.test(s)) s="'"+s; return '"'+s.replace(/"/g,'""')+'"'; }
function exportCsv() {
  const cols=[['Project','name'],['Sector','category'],['State','state'],['District','district'],['Block','block'],['Village','village'],['Beneficiaries','beneficiaries'],['Capital cost INR','estimated_cost'],['Annual operating cost INR','annual_operating_cost'],['Status','status'],['Priority score',null]];
  const rows=[cols.map(c=>csvCell(c[0])).join(',')];
  state.projects.forEach(p=>rows.push(cols.map(c=>csvCell(c[1]===null?p.priority.score:p[c[1]])).join(',')));
  const blob=new Blob(['\uFEFF'+rows.join('\r\n')],{type:'text/csv;charset=utf-8'}), url=URL.createObjectURL(blob), a=document.createElement('a');
  a.href=url; a.download='ripe-project-portfolio.csv'; document.body.append(a); a.click(); a.remove(); URL.revokeObjectURL(url); notify('Portfolio CSV exported.');
}
async function initialize() {
  try {
    const results=await Promise.all([api('/api/projects'),api('/api/dashboard'),api('/api/methodology'),api('/api/analytics/regions'),api('/api/analytics/lifecycle?years=' + encodeURIComponent($('lifecycle-years').value || '5'))]);
    state.projects=results[0].projects||[]; state.categories=results[0].categories||{}; state.statuses=results[0].statuses||{}; state.dashboard=results[1]; state.criteria=results[2].criteria||[]; state.regions=results[3]; state.lifecycle=results[4];
    fillOptions(); draw();
  } catch(e) { notify('Could not load RIPE data: '+e.message,true); $('priority-list').textContent='The local API is unavailable. Restart the server and refresh this page.'; }
}
document.querySelectorAll('[data-section]').forEach(el=>el.addEventListener('click',()=>section(el.dataset.section)));
document.querySelectorAll('[data-go]').forEach(el=>el.addEventListener('click',()=>section(el.dataset.go)));
['header-add-project','portfolio-add-project','empty-add-project'].forEach(id=>$(id).addEventListener('click',()=>openProject(null)));
['dialog-close','dialog-cancel'].forEach(id=>$(id).addEventListener('click',()=> $('project-dialog').close()));
$('project-form').addEventListener('submit',saveProject);
['project-search','category-filter','status-filter'].forEach(id=>$(id).addEventListener(id==='project-search'?'input':'change',draw));
$('project-table-body').addEventListener('click',e=>{const edit=e.target.closest('[data-edit]'), del=e.target.closest('[data-delete]'); if(edit){const p=state.projects.find(x=>x.id===edit.dataset.edit);if(p)openProject(p);} if(del)removeProject(del.dataset.delete);});
$('export-csv').addEventListener('click',exportCsv);
$('budget-form').addEventListener('submit',runScenario);
$('lifecycle-years').addEventListener('change',loadLifecycle);
document.querySelectorAll('[data-budget]').forEach(el=>el.addEventListener('click',()=>{$('budget-amount').value=el.dataset.budget;}));
$('project-dialog').addEventListener('click',e=>{if(e.target===$('project-dialog'))$('project-dialog').close();});
initialize();
