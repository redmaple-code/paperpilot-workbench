(() => {
  const pp=window.paperpilot,$=s=>document.querySelector(s);
  if(!pp||!$('#providerSettings'))return;
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const uid=()=>crypto.randomUUID(),base=()=>'/api/ai/profiles/'+profile.id;
  const statusLabels={draft:'待测试草稿',enabled:'已启用',disabled:'已停用',revoked:'已撤销',queued:'已排队',running:'测试中',ready:'生成测试通过',failed:'测试失败',stale:'结果已失效'};
  const modeNames={chat:'文本生成',stream:'流式文本',image_generation:'图像生成',image_edit:'参考图编辑',vision_analysis:'视觉分析'};
  const errors={credential_unavailable:'密钥不可用，请重新输入并测试。',credential_endpoint_mismatch:'密钥接收方与配置地址不匹配，请使用此服务的独立凭据。',provider_auth_failed:'鉴权失败，请核对密钥；不会换用其他配置。',provider_model_missing:'模型不存在，请核对模型编号。',provider_stream_unsupported:'服务未返回兼容流式响应；文本测试不能代替流式测试。',provider_result_unknown:'远端结果和费用不明，请先核对记录；再次测试可能重复收费。',generation_test_failed:'生成测试未完成，请核对地址、模型或凭据。',provider_redirect_rejected:'服务返回重定向，未转发密钥；请核对准确地址。',interrupted_no_resend:'测试被中断，未自动重发；请核对服务记录后重新明确测试。'};
  let profile=null,profiles=[],versions=[],tests=[],baseVersion=0,busy=false,pid='',bindingSignature='',dirty=false,modelDrafts=new Map(),activeModel='',impact=[],lastPoll=0;
  const message=e=>{try{return JSON.parse(e.message).detail?.message||e.message;}catch{return e.message;}};
  function guide(text,error=false){$('#providerGuidance').textContent=text;$('#providerGuidance').dataset.error=String(error);}
  async function loadAudit() {
    const project=pp.current?.project?.id;
    if (!project) return;
    try {
      const rows=await pp.api(`/api/projects/${project}/ai-audit`);
      if (project!==pp.current?.project?.id) return;
      const host=$('#providerAuditRows'); host.replaceChildren();
      if (!rows.length) host.textContent='本论文暂无调用记录。';
      for (const row of rows) {
        const detail=document.createElement('details'), summary=document.createElement('summary'), body=document.createElement('pre');
        summary.textContent=[row.created_at,row.operation || row.purpose,row.model_id || row.model,row.status].filter(Boolean).join(' · ');
        body.textContent=JSON.stringify(row,null,2); detail.append(summary,body); host.append(detail);
      }
    } catch (error) { if (project===pp.current?.project?.id) guide(message(error),true); }
  }
  $('#loadProviderAudit').onclick=loadAudit;
  $('#clearProviderAudit').onclick=async()=>{
    const project=pp.current?.project;
    if (!project || !window.confirm(`清理「${project.name}」的全部模型调用审计记录？`)) return;
    try {
      await pp.api(`/api/projects/${project.id}/ai-audit`,{method:'DELETE'});
      if (pp.current?.project?.id===project.id) await loadAudit();
    } catch (error) {guide(message(error),true);}
  };
  document.addEventListener('paperpilot:project-changed',()=>$('#providerAuditRows').replaceChildren());
  function selectedVersion(){return versions.find(v=>v.config_revision===Number($('#providerVersion').value));}
  function controls(){
    $('#providerSettings').querySelectorAll('button').forEach(b=>b.disabled=busy);
    for(const id of ['providerTest','providerEnable','providerDisable','providerRevoke','providerDraft','providerDiscover','providerImpactRefresh'])$('#'+id).disabled=busy||!profile;
    const selected=selectedVersion(),purpose=$('#providerBindingPurpose').value,modes=purpose==='writing'?['chat']:purpose==='vision'?['vision_analysis']:['image_generation','image_edit'],ready=selected?.status==='enabled'&&modes.some(m=>(selected.ready_modes[activeModel]||[]).includes(m));
    $('#providerBind').disabled=busy||!ready||!pp.current||pp.current.project.lifecycle_state==='published';
    $('#providerDefault').disabled=busy||!ready||purpose!=='writing'||!selected?.model_limits[activeModel];
    $('#providerApply').disabled=busy||!ready||!$('#providerImpact input:checked');
    $('#providerTest').disabled=busy||!profile||!activeModel||dirty||!$('#providerTestConsent').checked||!$('#providerTestCost').checked;
    const latest=versions.find(v=>v.config_revision===profile?.current_version);
    if(profile)$('#providerVersionStatus').textContent=`${profile.name} · v${profile.current_version} · ${statusLabels[profile.status]}。${activeModel}：${(latest?.ready_modes[activeModel]||[]).map(m=>modeNames[m]).join('、')||'尚未通过生成测试'}。${dirty?'当前有未保存修改，先保存再测试。':!modelDrafts.get(activeModel)?.limits?'容量未知，正式文本/视觉请求会被阻断。':$('#providerVision').checked&&!modelDrafts.get(activeModel)?.limits?.vision?'视觉图片容量未知，请补单图token上界、适用尺寸与来源，保存/测试/启用后绑定视觉用途。':'容量为用户提供，未实测。'}`;
    $('#providerEnable').disabled=busy||!latest||!Object.values(latest.ready_modes).some(m=>m.length)||dirty;
    $('#providerKey').disabled=$('#providerAuth').value!=='api_key';
    $('#providerTemporaryKey').disabled=$('#providerAuth').value!=='temporary';
  }
  $('#providerSettings').addEventListener('input',event=>{if(['providerTextInputPrice','providerTextOutputPrice','providerTextCurrency','providerTextPriceSource'].includes(event.target.id)){dirty=true;controls();}});
  function modelNames(){return [...new Set($('#providerModels').value.split(/\n|,/).map(x=>x.trim()).filter(Boolean))];}
  function stashModel(){if(!activeModel)return;const vision=['providerVisionTokens','providerVisionWidth','providerVisionHeight','providerVisionSource'].some(id=>$('#'+id).value)?{tokens_per_image:Number($('#providerVisionTokens').value),max_width:Number($('#providerVisionWidth').value),max_height:Number($('#providerVisionHeight').value),source:$('#providerVisionSource').value.trim()}:null;const pricing=['providerTextInputPrice','providerTextOutputPrice','providerTextPriceSource'].some(id=>$('#'+id).value!=='')?{input_per_million:Number($('#providerTextInputPrice').value),output_per_million:Number($('#providerTextOutputPrice').value),currency:$('#providerTextCurrency').value,source:$('#providerTextPriceSource').value.trim()}:null;modelDrafts.set(activeModel,{limits:$('#providerInputLimit').value||$('#providerOutputLimit').value||vision||pricing?{input_tokens:Number($('#providerInputLimit').value),output_tokens:Number($('#providerOutputLimit').value),source:$('#providerCapacitySource').value.trim(),...(vision?{vision}:{}),...(pricing?{pricing}:{})}:null,
    cap:{...(modelDrafts.get(activeModel)?.cap||{}),image_generation:$('#providerImageGenerate').checked,image_edit:$('#providerImageEdit').checked,mask:$('#providerImageMask').checked,vision_analysis:$('#providerVision').checked,price_per_image:$('#providerImagePrice').value===''?null:Number($('#providerImagePrice').value),price_per_check:$('#providerVisionPrice').value===''?null:Number($('#providerVisionPrice').value),currency:'USD'}});}
  function showModel(name){activeModel=name;const value=modelDrafts.get(name)||{limits:null,cap:{}};$('#providerInputLimit').value=value.limits?.input_tokens||'';$('#providerOutputLimit').value=value.limits?.output_tokens||'';$('#providerCapacitySource').value=value.limits?.source||'';for(const [id,key] of [['providerVisionTokens','tokens_per_image'],['providerVisionWidth','max_width'],['providerVisionHeight','max_height'],['providerVisionSource','source']])$('#'+id).value=value.limits?.vision?.[key]||'';for(const [id,key] of [['providerTextInputPrice','input_per_million'],['providerTextOutputPrice','output_per_million'],['providerTextPriceSource','source']])$('#'+id).value=value.limits?.pricing?.[key]??'';$('#providerTextCurrency').value=value.limits?.pricing?.currency||'USD';$('#providerImagePrice').value=value.cap.price_per_image??'';$('#providerVisionPrice').value=value.cap.price_per_check??'';for(const [id,key] of [['providerImageGenerate','image_generation'],['providerImageEdit','image_edit'],['providerImageMask','mask'],['providerVision','vision_analysis']])$('#'+id).checked=Boolean(value.cap[key]);controls();}
  function syncModels(){stashModel();const names=modelNames(),old=activeModel;$('#providerModel').innerHTML=names.map(m=>`<option value="${esc(m)}">${esc(m)}</option>`).join('');if(names.includes(old))$('#providerModel').value=old;showModel($('#providerModel').value);}
  function form(){stashModel();const models=modelNames();return {name:$('#providerName').value.trim(),base_url:$('#providerUrl').value.trim(),auth_mode:$('#providerAuth').value,models,
    capabilities:Object.fromEntries(models.map(m=>[m,modelDrafts.get(m)?.cap||{}])),model_limits:Object.fromEntries(models.filter(m=>modelDrafts.get(m)?.limits).map(m=>[m,modelDrafts.get(m).limits]))};}
  function backup(){const value=form();$('#providerDraftText').textContent=JSON.stringify(value,null,2);$('#providerDraftBackup').hidden=false;}
  function fill(value){profile=value;baseVersion=value?.current_version||0;modelDrafts=new Map((value?.models||[]).map(m=>[m,{limits:value.model_limits[m]||null,cap:value.capabilities[m]||{}}]));activeModel='';$('#providerName').value=value?.name||'';$('#providerUrl').value=value?.base_url||'';$('#providerAuth').value=value?.auth_mode||'none';$('#providerModels').value=(value?.models||[]).join('\n');$('#providerKey').value='';$('#providerTemporaryKey').value='';$('#providerModel').innerHTML=(value?.models||[]).map(m=>`<option value="${esc(m)}">${esc(m)}</option>`).join('');showModel($('#providerModel').value);dirty=false;$('#providerConflict').hidden=true;$('#providerTestConsent').checked=false;$('#providerTestCost').checked=false;renderMeta();}
  function renderMeta(){
    $('#providerVersionStatus').textContent=profile?`${profile.name} · v${profile.current_version} · ${statusLabels[profile.status]}。${dirty?'表单有未保存修改，先保存再测试。':'已保存的密钥不会回显。'}`:'新配置尚未保存。';
    const old=$('#providerVersion').value;$('#providerVersion').innerHTML=versions.map(v=>`<option value="${v.config_revision}">v${v.config_revision} · ${esc(statusLabels[v.status])}</option>`).join('');if(versions.some(v=>String(v.config_revision)===old))$('#providerVersion').value=old;
    $('#providerTestResults').innerHTML=tests.slice(0,12).map(t=>`<div class="learning-run">${esc(t.model_id)} · ${esc(t.mode)} · v${t.config_revision} · ${esc(statusLabels[t.status])}<small>${esc(['unknown','dead'].includes(t.recovery_state)?'无法确认原测试进程状态；请先核对其他应用及提供方记录，再明确发起新测试，可能产生重复费用。':errors[t.error_code]||'固定无论文输入；真实云模型质量需要另行核验。')}</small></div>`).join('')||'<p>暂无生成测试。先保存模型，再勾选本次授权与费用确认。</p>';
    controls();
  }
  async function metadata(){if(!profile){versions=[];tests=[];renderMeta();return;}const id=profile.id,[v,t]=await Promise.all([pp.api(base()+'/versions'),pp.api(base()+'/tests')]);if(profile?.id!==id)return;versions=v;tests=t;renderMeta();}
  async function list(keep=true){profiles=await pp.api('/api/ai/profiles');const selected=profile?.id||'';$('#providerChoose').innerHTML='<option value="">新建配置</option>'+profiles.map(p=>`<option value="${esc(p.id)}">${esc(p.name)} · v${p.current_version} · ${esc(statusLabels[p.status])}</option>`).join('');$('#providerChoose').value=selected;if(!keep)fill(profiles.find(p=>p.id===selected)||null);await metadata();}
  async function perform(action,success){if(busy)return;busy=true;controls();try{await action();guide(success);}catch(e){guide(message(e)+' 当前表单输入保留，请按提示修复。',true);if(profile){const remote=(await pp.api('/api/ai/profiles')).find(p=>p.id===profile.id);if(remote&&remote.current_version!==baseVersion){$('#providerRemoteDetails').textContent=`服务端 v${remote.current_version}\n${JSON.stringify({name:remote.name,base_url:remote.base_url,auth_mode:remote.auth_mode,models:remote.models,model_limits:remote.model_limits},null,2)}`;$('#providerConflict').hidden=false;$('#providerConflict').open=true;}}}finally{busy=false;controls();}}
  async function changeStatus(status){profile=await pp.api(base(),{method:'PUT',body:JSON.stringify({base_version:baseVersion,changes:{status}})});baseVersion=profile.current_version;dirty=false;await list();await metadata();$('#providerVersion').value=String(profile.current_version);controls();}
  $('#providerChoose').onchange=()=>perform(async()=>{if(dirty)backup();profile=profiles.find(p=>p.id===$('#providerChoose').value)||null;versions=[];tests=[];fill(profile);await metadata();},'已加载配置。先核对接收方、模型、容量，再测试或明确应用。');
  $('#providerNew').onclick=()=>{if(dirty)backup();profile=null;versions=[];tests=[];$('#providerChoose').value='';fill(null);guide('填写地址、认证、模型和容量来源后保存草稿。容量未知会阻止正式写作。');};
  $('#providerRefresh').onclick=()=>perform(()=>list(true),'列表已刷新，当前输入和保存基线保留；版本冲突时请核对服务端。');
  $('#providerUseRemote').onclick=()=>perform(async()=>{backup();await list(false);},'已采用服务端配置；本地非秘密输入保留在备份。');
  $('#providerRebase').onclick=()=>perform(async()=>{const remote=(await pp.api('/api/ai/profiles')).find(p=>p.id===profile.id);baseVersion=remote.current_version;profile=remote;$('#providerConflict').hidden=true;dirty=true;},'已采用新版本号并保留本地输入；请再保存并按需重测。');
  $('#providerModels').onchange=syncModels;
  $('#providerModel').onchange=()=>{stashModel();showModel($('#providerModel').value);};
  $('#providerSettings').addEventListener('input',e=>{if(['providerName','providerUrl','providerAuth','providerKey','providerModels','providerInputLimit','providerOutputLimit','providerCapacitySource','providerVisionTokens','providerVisionWidth','providerVisionHeight','providerVisionSource','providerImageGenerate','providerImageEdit','providerImageMask','providerVision','providerImagePrice','providerVisionPrice'].includes(e.target.id)){dirty=true;controls();}});
  $('#providerAuth').onchange=()=>{dirty=true;$('#providerKey').value='';$('#providerTemporaryKey').value='';controls();};
  for(const id of ['providerTestConsent','providerTestCost','providerVersion'])$('#'+id).onchange=controls;
  $('#providerBindingPurpose').onchange=()=>{impact=[];$('#providerImpact').replaceChildren();controls();};
  $('#providerSave').onclick=()=>perform(async()=>{syncModels();const value=form(),key=$('#providerKey').value;if(value.auth_mode==='api_key'&&key)value.api_key=key;if(!profile)profile=await pp.api('/api/ai/profiles',{method:'POST',body:JSON.stringify({...value,request_id:uid()})});else profile=await pp.api(base(),{method:'PUT',body:JSON.stringify({base_version:baseVersion,changes:{...value,...(['disabled','revoked'].includes(profile.status)?{status:'draft'}:{})}})});fill(profile);await list();},'配置已保存。调用参数变化会形成待测试草稿；先测试相关生成方式，再启用。');
  pp.takeTemporaryCredential=profileId=>{if(profile?.id!==profileId||$('#providerAuth').value!=='temporary')return '';const value=$('#providerTemporaryKey').value;$('#providerTemporaryKey').value='';return value;};
  pp.openProviderSettings=()=>{$('#providerSettings').open=true;$('#providerSettings').scrollIntoView({behavior:'smooth',block:'start'});$('#providerChoose').focus();};
  pp.selectProviderProfile=async(id,purpose='writing',modelId=null)=>{if(dirty)backup();await list();profile=profiles.find(p=>p.id===id)||null;versions=[];tests=[];fill(profile);if(modelId&&profile?.models.includes(modelId)){$('#providerModel').value=modelId;showModel(modelId);}$('#providerChoose').value=id;$('#providerBindingPurpose').value=purpose;if(purpose==='vision')$('#providerTestMode').value='vision_analysis';else if(purpose==='drawing')$('#providerTestMode').value=profile?.capabilities[activeModel]?.image_generation?'image_generation':'image_edit';await metadata();pp.openProviderSettings();guide('草稿已载入。补齐所选模型容量与来源并保存；勾选本次测试授权与费用确认，相关方式测试通过后启用，再按所选用途明确绑定论文。');};
  $('#openProviderSettings').onclick=pp.openProviderSettings;
  $('#providerTest').onclick=()=>perform(async()=>{const key=pp.takeTemporaryCredential(profile.id);await pp.api(base()+'/test',{method:'POST',body:JSON.stringify({request_id:uid(),expected_version:baseVersion,model_id:activeModel,mode:$('#providerTestMode').value,consent_to_send:true,possible_cost_confirmed:true,temporary_key:key})});$('#providerTestConsent').checked=false;$('#providerTestCost').checked=false;await metadata();},'测试已提交；完成后查看对应模型/方式结果。失败或结果不明时不会自动重发。');
  for(const [id,status] of [['providerEnable','enabled'],['providerDisable','disabled'],['providerRevoke','revoked'],['providerDraft','draft']])$('#'+id).onclick=()=>perform(()=>changeStatus(status),status==='enabled'?'此版本已启用；仍需明确选择并绑定论文。':'配置状态已保存；停用/撤销阻断尚未发送的请求，已外发数据无法召回。');
  $('#providerDiscover').onclick=()=>perform(async()=>{if(!$('#providerDiscoverConsent').checked)throw new Error('请先勾选向此服务发现模型列表。');const result=await pp.api(base()+'/discover',{method:'POST',body:JSON.stringify({expected_version:baseVersion,confirm_network:true,temporary_key:pp.takeTemporaryCredential(profile.id)})});$('#providerDiscovered').textContent=result.candidates.join('；')||'服务未返回候选；可手工登记后测试。';},'候选列表未自动登记或启用。复制所需编号到模型列表，保存后测试。');
  $('#providerBind').onclick=()=>perform(async()=>{const id=pp.current.project.id,current=await pp.api('/api/projects/'+id),purpose=$('#providerBindingPurpose').value;await pp.api(`/api/projects/${id}/`+(purpose==='writing'?'ai-binding':'drawing/provider-binding'),{method:'PUT',body:JSON.stringify({profile_id:profile.id,config_revision:selectedVersion().config_revision,model_id:activeModel,...(purpose==='writing'?{base_project_revision:current.project.project_revision}:{purpose,expected_project_revision:current.project.project_revision})})});await pp.loadProject(id);},'当前论文已明确绑定所选版本与用途；正文和已有排队请求不被改写。');
  $('#providerDefault').onclick=()=>perform(async()=>{const old=await pp.api('/api/ai/default');await pp.api('/api/ai/default',{method:'PUT',body:JSON.stringify({profile_id:profile.id,config_revision:selectedVersion().config_revision,model_id:activeModel,expected_version:old.version})});},'默认已保存，仅用于以后新建的论文，不改已有论文。');
  $('#providerImpactRefresh').onclick=()=>perform(async()=>{const result=await pp.api(base()+'/impact?purpose='+$('#providerBindingPurpose').value);impact=result.papers;$('#providerImpact').innerHTML=impact.map(p=>`<label><input type="checkbox" data-provider-paper="${esc(p.id)}" ${p.lifecycle_state==='published'?'disabled':''}>${esc(p.name)} · 现用 v${p.bound_version}${p.lifecycle_state==='published'?' · 已发布只读':''}</label>`).join('')||'<p>没有论文的此用途使用该配置。</p>';},'请勾选要应用的论文；未选论文与排队请求保持原快照。');
  $('#providerImpact').onchange=controls;
  $('#providerApply').onclick=()=>perform(async()=>{const ids=[...document.querySelectorAll('#providerImpact input:checked')].map(e=>e.dataset.providerPaper);if(!ids.length)throw new Error('请先勾选要应用的论文。');await pp.api(base()+'/apply',{method:'POST',body:JSON.stringify({profile_id:profile.id,config_revision:selectedVersion().config_revision,model_id:activeModel,purpose:$('#providerBindingPurpose').value,project_revisions:Object.fromEntries(ids.map(id=>[id,impact.find(p=>p.id===id).project_revision]))})});$('#providerImpact').replaceChildren();if(pp.current)await pp.loadProject(pp.current.project.id);},'仅所选论文已应用；版本冲突会整批保留，需刷新影响清单后核对。');
  setInterval(async()=>{const id=pp.current?.project.id;if(id!==pid){pid=id;$('#providerTemporaryKey').value='';}const b=pp.current?.ai_binding,signature=JSON.stringify([id,b]);if(signature!==bindingSignature){bindingSignature=signature;$('#providerBindingSummary').textContent=b?`${b.name} v${b.ai_config_revision} · ${statusLabels[b.status]}`:'尚未绑定';}if(!$('#providerSettings').open||busy||Date.now()-lastPoll<1600)return;lastPoll=Date.now();try{if(!profiles.length)await list();else await metadata();}catch(e){guide(message(e)+' 请刷新重试，当前输入保留。',true);}},400);
  fill(null);guide('新配置先保存草稿；若已有绑定，可核对其版本。测试通过后明确启用和应用，未闭合项会在此给出修复原因。');
})();
