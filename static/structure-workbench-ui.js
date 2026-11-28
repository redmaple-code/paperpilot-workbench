import {StructureSession} from './structure/session.js';
import {StructureEditor} from './structure/editor.js?v=20261124-outline-chat';

/* PaperPilot native structure tools. Domain writes use the existing reviewable action service. */
(() => {
  const pp = window.paperpilot;
  if (!pp) return;
  const uid = () => crypto.randomUUID();
  const host = document.querySelector('#outlineStructureWorkbench');
  if (!host) return;
  const shell = document.createElement('section');
  shell.className = 'structure-workbench';
  shell.innerHTML = `
    <div class="structure-toolbar">
      <div class="structure-review" hidden><div><strong>AI 草稿待审</strong><p></p></div><button class="primary" data-structure-action="accept-draft">采用到大纲</button><button data-structure-action="close-draft">返回当前大纲</button><details hidden><summary>查看章节改动</summary><ul></ul></details></div>
      <button data-structure-action="resolve" hidden>比较并发修改</button>
      <details class="structure-management"><summary>大纲管理</summary><div class="structure-management-actions">
        <label>当前大纲<select aria-label="结构工作区" id="structureWorkspace"></select></label>
        <p class="structure-origin-summary" hidden></p>
        <button data-structure-action="idea">使用前序构思</button><button data-structure-action="import">更换论文来源</button>
        <button data-structure-action="text">手工编辑文本大纲</button><button data-structure-action="formal">查看正式章节</button>
        <div class="structure-manage-active" hidden><button data-structure-action="save">立即保存</button><button data-structure-action="history">版本历史</button><button data-structure-action="reload">重新载入</button>
        <button data-structure-action="proposal">同步到正式章节</button><label class="structure-replace-label"><input id="structureReplace" type="checkbox">同步时替换现有正式章节</label></div>
      </div></details>
    </div>
    <p class="structure-status" role="status"></p>
    <div class="structure-import" hidden>
      <div class="structure-imported" hidden><label>已导入的论文<select id="structureImportedManuscript"></select></label><button data-structure-action="use-imported">使用已导入原稿</button></div>
      <div class="structure-new-source"><label>论文名称<input id="structureImportTitle" value="导入论文"></label><label>选择论文文件<input id="structureImportFile" type="file" accept=".pdf,.txt,.md,.tex,.markdown,.html"></label><label>公开论文地址<input id="structureImportUrl" type="url" placeholder="https://…"></label><button data-structure-action="read-url">读取公开论文</button><label>论文文本<textarea id="structureImportText" rows="8" placeholder="粘贴已有论文，或选择PDF、文本、Markdown、LaTeX 文件"></textarea></label><button data-structure-action="import-submit">导入并查看结构</button></div></div>
    <section class="structure-active" hidden>
      <details class="structure-module-inputs" hidden><summary>查看草稿使用的模块与版本</summary><ul></ul></details>
      <section class="structure-native" aria-label="论文结构编辑"></section>
      <section class="structure-history" hidden></section>
    </section>
    <dialog class="structure-apply-dialog"><h3>审阅章节变更</h3><div class="structure-apply-rows"></div><pre></pre><label><input class="structure-revise" type="checkbox">接受修订已确认阶段并将相关阶段恢复待审</label><div><button data-structure-action="apply">应用所选章节与目标</button><button data-structure-action="close-apply">保留待审</button></div></dialog>`;
  host.replaceChildren(shell);
  const $ = selector => shell.querySelector(selector);
  let pid = '', wid = '', draftId = '', current, draft, action, session, epoch = 0, loaded = false, imports = [];
  const editor = new StructureEditor($('.structure-native'), {onStatus: message => status(message)});
  let importSource = {pages: [], status: 'complete', warnings: [], locator: ''};
  const status = message => {
    $('.structure-status').textContent = message;
    $('[data-structure-action="resolve"]').hidden = !session?.conflicted;
  };
  const base = (project = pid, workspace = wid) => `/api/projects/${encodeURIComponent(project)}/structure-workspaces${workspace ? '/' + encodeURIComponent(workspace) : ''}`;
  const isCurrent = token => token === epoch && pp.current?.project?.id === pid;
  async function api(path, body, method = 'POST') {
    const response = await fetch(path, {method, headers: {'Content-Type': 'application/json'}, ...(body === undefined ? {} : {body: JSON.stringify(body)})});
    const data = await response.json();
    if (!response.ok) { const error = new Error(data.detail?.message || JSON.stringify(data.detail || data)); error.status = response.status; error.code = data.detail?.code; throw error; }
    return data;
  }
  const workspace = () => session?.workspace;
  async function saveSections() {
    const active = session;
    if (!active) return;
    await active.save();
    if (session !== active) throw new Error('当前论文已切换，本次保存已留在原论文。');
    current = active.current; draft = draftId ? active.record : null;
  }
  async function resolveChanges() {
    const active = session;
    if (!active) return;
    const compared = await active.compare();
    if (session !== active) return;
    const dialog = document.createElement('dialog'); dialog.className = 'structure-apply-dialog';
    const title = document.createElement('h3'); title.textContent = '比较结构修改'; dialog.append(title);
    const choices = [];
    for (const conflict of compared.comparison.conflicts) {
      const label = document.createElement('h4'), text = document.createElement('pre'), select = document.createElement('select');
      label.textContent = conflict.label; text.textContent = `共同基线\n${JSON.stringify(conflict.before)}\n本地\n${JSON.stringify(conflict.left)}\n远端\n${JSON.stringify(conflict.right)}`;
      for (const [value, name] of [['local', '采用本地修改'], ['remote', '采用远端修改']]) { const option = document.createElement('option'); option.value = value; option.textContent = name; select.append(option); }
      dialog.append(label, text, select); choices.push(select);
    }
    if (!choices.length) { const p = document.createElement('p'); p.textContent = '修改可以合并，保存后会再次校验章节与关系。'; dialog.append(p); }
    const save = document.createElement('button'), cancel = document.createElement('button'); save.textContent = '保存合并结果'; cancel.textContent = '保留待处理'; dialog.append(save, cancel); shell.append(dialog); dialog.showModal();
    const accepted = await new Promise(resolve => { save.onclick = () => resolve(true); cancel.onclick = () => resolve(false); dialog.oncancel = () => resolve(false); }); dialog.remove();
    if (!accepted || session !== active) return;
    compared.comparison.conflicts.forEach((conflict, index) => { conflict.object[conflict.field] = choices[index].value === 'local' ? conflict.left : conflict.right; });
    await active.resolve(compared);
    if (session === active) editor.render();
  }
  async function open(workspaceId, selectedDraft = '') {
    const token = ++epoch, targetPid = pid;
    session?.close(); session = null; $('.structure-native').hidden = true;
    resetTransient();
    const next = new StructureSession({projectId: targetPid, workspaceId, draftId: selectedDraft,
      onStatus: message => { if (isCurrent(token)) status(message); }});
    await next.load();
    if (!isCurrent(token)) { next.close(); return; }
    if (selectedDraft && !['partial', 'ready'].includes(next.record.state)) {
      next.close();
      await open(workspaceId);
      status('这份草稿已处理，当前显示工作大纲。');
      return;
    }
    session = next; wid = workspaceId; draftId = selectedDraft; current = next.current; draft = selectedDraft ? next.record : null;
    pp.structureWorkspaceId = wid;
    $('#structureWorkspace').value = wid;
    localStorage.setItem('paperpilot.structure.' + pid, wid);
    $('.structure-active').hidden = false; $('.structure-native').hidden = false;
    $('.structure-manage-active').hidden = false;
    $('.structure-origin-summary').hidden = false;
    $('.structure-origin-summary').textContent = `${current.host.entry_mode === 'idea_from_stage01' ? '承接研究构思' : '导入论文'} · ${workspace().source.segments.length} 个来源片段${draft ? ' · 生成草稿待审' : ''}`;
    const sourceDetails = $('.structure-module-inputs');
    const used = draft?.module_inputs || [];
    sourceDetails.hidden = !used.length;
    const sources = sourceDetails.querySelector('ul');
    sources.replaceChildren();
    for (const module of used) {
      const line = document.createElement('li');
      line.append(document.createTextNode(module.label + ' · '));
      for (const [index, ref] of module.references.entries()) {
        if (index) line.append(document.createTextNode('，'));
        const node = document.createElement(ref.url ? 'a' : 'span');
        if (ref.url) node.href = ref.url;
        const id = ref.id || Object.entries(ref).find(([key]) => key.endsWith('_id'))?.[1];
        node.textContent = [ref.label || id, 'v' + ref.version].filter(Boolean).join(' ');
        line.append(node);
      }
      sources.append(line);
    }
    $('.structure-review').hidden = !draftId;
    $('[data-structure-action="accept-draft"]').hidden = false;
    $('[data-structure-action="accept-draft"]').disabled = Boolean(draft?.module_review_required);
    $('.structure-review strong').textContent = draft?.state === 'partial' ? 'AI 草稿有待补充内容' : 'AI 草稿待审';
    let focusSection = '';
    if (draft) {
      const before = new Map(current.workspace.paper_outline.map(section => [section.section_id, section]));
      const after = new Map(workspace().paper_outline.map(section => [section.section_id, section]));
      const amended = [...after.values()].filter(section => {
        const prior = before.get(section.section_id);
        return prior && ['title', 'purpose', 'scope', 'position', 'parent_id'].some(field => prior[field] !== section[field]);
      });
      const added = [...after.values()].filter(section => !before.has(section.section_id));
      const removed = [...before.values()].filter(section => !after.has(section.section_id));
      const summary = [amended.length && `调整 ${amended.length} 节`, added.length && `新增 ${added.length} 节`, removed.length && `移除 ${removed.length} 节`].filter(Boolean);
      $('.structure-review p').textContent = draft.review_reason || (summary.length ? summary.join('，') : '可在图谱中核对论点与来源。');
      const details = $('.structure-review details');
      details.hidden = !summary.length; details.open = false;
      const list = details.querySelector('ul');
      list.replaceChildren();
      for (const [name, sections] of [['调整', amended], ['新增', added], ['移除', removed]]) {
        for (const section of sections) {
          const item = document.createElement('li');
          const prior = before.get(section.section_id);
          item.textContent = name + ' ' + (name === '调整' && prior.title !== section.title ? `${prior.title} → ${section.title}` : section.title);
          list.append(item);
        }
      }
      focusSection = (amended[0] || added[0])?.section_id || '';
    }
    const url = new URL(location.href);
    if (draftId) { url.searchParams.set('structure', wid); url.searchParams.set('draft', draftId); }
    else if (url.searchParams.has('draft')) { url.searchParams.delete('draft'); url.searchParams.set('structure', wid); }
    if (url.href !== location.href) history.replaceState(null, '', url);
    status(next.dirty ? '已恢复本机修改。' : current.host.context_changed ? '前序构思已更新，可在大纲管理中使用最新构思。' : '');
    editor.setSession(next);
    if (focusSection) editor.openSection(focusSection);
  }
  function resetTransient() {
    action = null;
    $('.structure-apply-dialog').close();
    $('.structure-history').hidden = true; $('.structure-history').replaceChildren();
    $('.structure-review').hidden = true;
  }
  async function refresh(preferredWorkspace = '') {
    const project = pp.current?.project;
    if (!project) return;
    session?.close(); session = null; loaded = false; imports = []; $('.structure-active').hidden = true;
    $('.structure-manage-active').hidden = true; $('.structure-origin-summary').hidden = true;
    resetTransient();
    $('.structure-import').hidden = true;
    $('#structureImportText').value = ''; $('#structureImportUrl').value = ''; $('#structureImportFile').value = '';
    importSource = {pages: [], status: 'complete', warnings: [], locator: ''};
    pid = project.id; wid = ''; draftId = ''; current = null; draft = null; status('');
    const token = ++epoch;
    const result = await api(base(pid, ''), undefined, 'GET');
    if (!isCurrent(token)) return;
    imports = result.imported_manuscripts || [];
    $('.structure-imported').hidden = !imports.length;
    const imported = $('#structureImportedManuscript');
    imported.replaceChildren(new Option('请选择原稿', ''), ...imports.map(item => new Option(item.name, item.id)));
    if (imports.length === 1) imported.value = imports[0].id;
    $('[data-structure-action="use-imported"]').disabled = !imported.value;
    const select = $('#structureWorkspace'); select.replaceChildren();
    const empty = document.createElement('option'); empty.value = ''; empty.textContent = '选择工作区'; select.append(empty);
    for (const item of result.workspaces) { const option = document.createElement('option'); option.value = item.id; option.textContent = `${item.title} · v${item.revision}`; select.append(option); }
    const params = new URLSearchParams(location.search);
    const requested = preferredWorkspace || params.get('structure');
    const remembered = localStorage.getItem('paperpilot.structure.' + pid);
    const choice = result.workspaces.find(w => w.id === requested || (!requested && w.id === remembered)) || result.workspaces[0];
    if (choice) await open(choice.id, !preferredWorkspace && choice.id === requested ? params.get('draft') || '' : '');
    else status('还没有大纲。可以先和 Agent 讨论，再生成草稿。');
    if (pp.current?.project?.id === project.id) loaded = true;
  }
  async function create(mode) {
    const token = epoch, targetPid = pid;
    const data = {request_id: uid(), entry_mode: mode};
    if (mode === 'paper_import') Object.assign(data, {content: $('#structureImportText').value, title: $('#structureImportTitle').value,
      locator: importSource.locator || $('#structureImportFile').files[0]?.name || $('#structureImportUrl').value || '粘贴论文', pages: importSource.pages,
      source_status: importSource.status, source_warnings: importSource.warnings});
    const result = await api(base(targetPid, ''), data);
    if (!isCurrent(token)) return;
    localStorage.setItem('paperpilot.structure.' + pid, result.workspace.id);
    $('.structure-import').hidden = true;
    await refresh(result.workspace.id);
    if (pp.current?.project?.id === targetPid && session?.workspaceId === result.workspace.id && mode === 'idea_from_stage01') document.querySelector('#agentInput')?.focus();
  }
  pp.outlineAgentContext = () => session ? {stage_id: 'STAGE-02', structure_workspace_id: wid, structure_draft_id: draftId} : {};
  pp.prepareOutlineAgentContext = async mode => {
    if (!loaded || pp.current?.project?.id !== pid) throw new Error('大纲正在载入，请稍后发送。输入已保留。');
    if (mode === 'discussion') return;
    const project = pid;
    if (!session) {
      if (imports.length > 1) {
        $('.structure-import').hidden = false;
        $('.structure-new-source').hidden = true;
        pp.closeOutlineAgentOverlay?.();
        status('请选择要用于生成草稿的原稿。');
        $('#structureImportedManuscript').focus();
        throw new Error('这篇论文有多个已导入版本。请选择要调整的原稿，输入已保留。');
      }
      if (imports.length === 1) {
        const token = epoch;
        const result = await api(`${base(project, '')}/from-manuscript/${encodeURIComponent(imports[0].id)}`, {});
        if (isCurrent(token)) await refresh(result.workspace.id);
      } else await create('idea_from_stage01');
    }
    if (pid !== project || !session) throw new Error('大纲已切换，请核对后再次发送。');
    await saveSections();
  };
  shell.addEventListener('click', async event => {
    const task = event.target.closest('[data-structure-action]')?.dataset.structureAction;
    if (!task) return;
    const active = session, token = epoch, targetPid = pid, targetWid = wid, targetDraft = draftId;
    try {
      if (task === 'save') await saveSections();
      if (task === 'resolve') await resolveChanges();
      if (task === 'idea') await create('idea_from_stage01');
      if (task === 'text' || task === 'formal') pp.openWorkspace?.('outline/' + task);
      if (task === 'import') {
        const form = $('.structure-import'), extra = $('.structure-new-source');
        form.hidden = !form.hidden && !extra.hidden;
        extra.hidden = false;
      }
      if (task === 'use-imported') {
        const batch = $('#structureImportedManuscript').value;
        if (!batch) return;
        const button = event.target.closest('[data-structure-action]');
        button.disabled = true;
        try {
          const result = await api(`${base(targetPid, '')}/from-manuscript/${encodeURIComponent(batch)}`, {});
          if (isCurrent(token)) await refresh(result.workspace.id);
        } finally {
          button.disabled = !$('#structureImportedManuscript').value;
        }
      }
      if (task === 'import-submit') await create('paper_import');
      if (task === 'read-url') {
        const url = $('#structureImportUrl').value.trim();
        importSource = {pages: [], status: 'failed', warnings: ['公开来源尚未读取成功'], locator: url};
        const token = epoch, result = await api(`${base(pid, '')}/import-url/preview`, {url});
        if (!isCurrent(token)) return;
        importSource = result; $('#structureImportText').value = result.content; status('来源已读取，请核对正文及提取范围后导入。');
      }
      if (task === 'reload') await open(wid, draftId);
      if (task === 'close-draft') {
        await saveSections();
        if (isCurrent(token)) await open(targetWid);
      }
      if (task === 'accept-draft') {
        await saveSections();
        if (!isCurrent(token) || session !== active) return;
        await api(`${active.path}/accept`, {request_id: uid(), expected_workspace_revision: active.current.version, source_hash: active.current.workspace.source.content_hash});
        if (!isCurrent(token) || session !== active) return;
        await open(targetWid);
        status('已采用 AI 草稿到当前大纲。');
      }
      if (task === 'proposal') {
        await saveSections();
        if (!isCurrent(token) || session !== active) return;
        const result = await api(`${active.root}/outline-proposal`, {request_id: uid(), draft_id: targetDraft || null, replace_outline: $('#structureReplace').checked});
        if (!isCurrent(token) || session !== active) return;
        action = {...result, session: active};
        const rows = $('.structure-apply-rows'); rows.replaceChildren();
        action.payload.operations.forEach((op, index) => { const label = document.createElement('label'), input = document.createElement('input'); input.type = 'checkbox'; input.checked = true; input.value = index; label.append(input, document.createTextNode(`${op.op} · ${op.node?.title || op.changes?.title || op.id}`)); rows.append(label); });
        $('.structure-apply-dialog pre').textContent = '请选择章节。父子依赖、当前工作区、大纲和阶段版本将在预览及应用时再次校验。';
        $('.structure-apply-dialog').showModal();
      }
      if (task === 'close-apply') $('.structure-apply-dialog').close();
      if (task === 'apply') {
        const selectedAction = action;
        if (!selectedAction || selectedAction.session !== active) return;
        const path = `/api/projects/${targetPid}/agent/actions/${selectedAction.id}`;
        const indices = Array.from(shell.querySelectorAll('.structure-apply-rows input:checked'), input => Number(input.value));
        const diff = await api(path + '/preview', {selected_indices: indices, acknowledge_revision: $('.structure-revise').checked});
        if (!isCurrent(token) || session !== active || action !== selectedAction) return;
        $('.structure-apply-dialog pre').textContent = JSON.stringify(diff.diff, null, 2);
        if (!confirm('已展示所选章节差异。确认应用章节、目标和阶段草稿？')) return;
        const result = await api(path + '/apply', {request_id: uid(), expected_version: selectedAction.base_version, action_fingerprint: diff.action_fingerprint, accepted: true});
        if (!isCurrent(token) || session !== active) return;
        $('.structure-apply-dialog').close(); document.dispatchEvent(new CustomEvent('paperpilot:resource-updated', {detail: result.event}));
        await open(targetWid);
      }
      if (task === 'history') {
        if (!active) return;
        const result = await api(`${active.root}/history`, undefined, 'GET');
        if (!isCurrent(token) || session !== active) return;
        const list = $('.structure-history'); list.hidden = false; list.replaceChildren();
        for (const item of result.versions) {
          const button = document.createElement('button'); button.textContent = `恢复为新版本 · v${item.revision} · ${item.operation}`;
          button.onclick = async () => {
            if (!isCurrent(token) || session !== active) return;
            try {
              await saveSections();
              if (!isCurrent(token) || session !== active) return;
              await api(`${active.root}/restore`, {request_id: uid(), expected_workspace_revision: active.current.version,
                source_hash: active.current.workspace.source.content_hash, revision: item.revision});
              if (isCurrent(token) && session === active) await open(targetWid);
            } catch (error) { if (isCurrent(token)) status(error.message); }
          }; list.append(button);
        }
      }
    } catch (error) {
      if (!isCurrent(token)) return;
      if (task === 'accept-draft' && error.code === 'workspace_stale') {
        $('[data-structure-action="accept-draft"]').hidden = true;
        status('工作大纲已有新版本。返回当前大纲后，可请 AI 基于新版本再调整。');
      } else status(error.message);
    }
  });
  $('#structureWorkspace').onchange = () => { if ($('#structureWorkspace').value) void open($('#structureWorkspace').value).catch(error => status(error.message)); };
  $('#structureImportedManuscript').onchange = event => { $('[data-structure-action="use-imported"]').disabled = !event.target.value; };
  $('#structureImportFile').onchange = async () => {
    const file = $('#structureImportFile').files[0];
    if (!file) return;
    const token = epoch, targetPid = pid;
    importSource = {pages: [], status: 'failed', warnings: ['文件尚未读取成功'], locator: file.name};
    $('#structureImportTitle').value = file.name;
    try {
      const response = await fetch(`${base(targetPid, '')}/import-file/preview?filename=${encodeURIComponent(file.name)}`, {method: 'POST', headers: {'Content-Type': file.type || 'application/octet-stream'}, body: file});
      const result = await response.json();
      if (!isCurrent(token)) return;
      if (!response.ok) throw new Error(result.detail?.message || '论文文件读取失败。');
      importSource = result; $('#structureImportText').value = result.content; status(result.warnings?.join('；') || '论文已读取，来源页码会随快照保存。');
    } catch (error) { status(error.message); }
  };
  $('#structureImportText').oninput = () => { importSource = {pages: [], status: 'complete', warnings: [], locator: '作者提供的论文文本'}; };
  const loadProject = () => {
    if (pp.standaloneOutline && pp.current?.project?.id !== pid) void refresh().catch(error => status(error.message));
  };
  document.addEventListener('paperpilot:project-loaded', loadProject);
  window.addEventListener('pagehide', () => session?.close());
  if (pp.current?.project) loadProject();
  pp.agentCards?.register('structure_preview', card => {
    const article = document.createElement('article'), title = document.createElement('h4'), button = document.createElement('button');
    article.className = 'agent-card';
    title.textContent = '大纲草稿'; button.textContent = '查看大纲草稿';
    button.onclick = async () => {
      if (card.project_id !== pp.current?.project?.id) { status('请返回该草稿所属论文。'); return; }
      if (pp.standaloneOutline) {
        button.disabled = true;
        try {
          await saveSections();
          if (card.project_id !== pp.current?.project?.id) return;
          pp.openWorkspace?.('outline/nodes');
          await open(card.workspace_id, card.draft_id);
          $('[data-structure-action="accept-draft"]').focus();
        } catch (error) { status(error.message); }
        finally { button.disabled = false; }
        return;
      }
      const url = new URL(pp.paperWorkspaceUrl('/outline', 'outline/nodes'), location.origin);
      url.searchParams.set('structure', card.workspace_id);
      if (card.draft_id) url.searchParams.set('draft', card.draft_id);
      location.assign(url);
    };
    article.append(title, button); return article;
  });
})();
