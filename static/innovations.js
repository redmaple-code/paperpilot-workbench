(() => {
  const element = (tag, content) => {
    const node = document.createElement(tag);
    if (content !== undefined) node.textContent = content;
    return node;
  };
  const standalonePath = location.pathname === '/modules/innovations' ? location.pathname : '/innovations';
  const pointUrl = (project, id, version) => standalonePath + '?' + new URLSearchParams({
    project, ...(id && { point: id }), ...(version && { version })
  }).toString();
  const conversationPath = (id, version) => ['innovations', id, version].filter(Boolean).map(encodeURIComponent).join('/');
  const conversationUrl = (project, id, version) => '/?' + new URLSearchParams({project}) + '#chat/' + conversationPath(id, version);
  const ask = '请梳理这篇论文的创新点候选。先核对稿件或研究方案，再提炼一条主创新和必要的副创新。说明与已有工作的差异、适用范围，以及章节、论证和待验证工作的支撑关系。请保存为待确认候选。';
  const audit = '请检查这篇论文的章节结构和论证是否围绕创新点展开。给出关键章节位置、表述不充分的地方、证据缺口和可执行的修改顺序。';

  function mount(host, { project, onSelect, onChange, onAsk, embedded = Boolean(onAsk) } = {}) {
    const byId = id => host.querySelector('[data-innovation="' + id + '"]');
    const root = `/api/projects/${encodeURIComponent(project || '')}/innovations`;
    const options = { sources: [], support: [] };
    let list;
    let item;
    let busy = false;
    let dirty = false;
    let detailSequence = 0;
    let selectedVersion = null;
    let initialized;
    host.innerHTML = `
      <div class="innovation-heading">
        ${embedded ? '' : '<h1>论文创新点</h1>'}
        <div class="innovation-actions" data-innovation="toolbar"></div>
      </div>
      <p class="innovation-status" data-innovation="status"></p>
      <p data-innovation="notice" role="status" aria-live="polite" hidden></p>
      <div class="innovation-grid">
        <aside aria-label="创新点列表">
          <nav data-innovation="points" aria-label="创新点"></nav>
          <details data-innovation="extract" hidden>
            <summary>从现有材料提取</summary>
          <label>来源 <select data-innovation="source" aria-label="来源"></select></label>
            <button data-innovation="source-preview" type="button">查看原文候选</button>
            <div data-innovation="extraction"></div>
          </details>
        </aside>
        <section class="innovation-detail" data-innovation="detail" aria-label="创新点详情"></section>
      </div>`;

    const notice = text => {
      const status = byId('notice');
      status.textContent = text;
      status.hidden = !text;
    };
    const route = (id, version) => pointUrl(project, id, version);

    async function call(path, data) {
      const response = await fetch(path, data === undefined ? undefined : {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data)
      });
      const result = await response.json();
      if (!response.ok) {
        const error = new Error(result.detail?.message || (typeof result.detail === 'string' && result.detail)
          || (Array.isArray(result.detail) && '请核对输入字段和长度。') || '暂时无法完成操作。');
        error.code = result.detail?.code;
        throw error;
      }
      return result;
    }

    function button(text, action, emphasis = false) {
      const node = element('button', text);
      node.type = 'button';
      if (emphasis) node.className = 'emphasis';
      node.addEventListener('click', action);
      return node;
    }

    const link = (text, url) => {
      const node = element('a', text);
      node.href = url;
      return node;
    };

    const versionLink = (text, id, version) => {
      const target = link(text, route(id, version));
      target.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        select(id, version);
      });
      return target;
    };

    async function run(action) {
      if (busy) return;
      busy = true;
      try {
        await action();
      } catch (error) {
        notice(error.message);
      } finally {
        busy = false;
      }
    }

    function renderList() {
      const host = byId('points');
      host.replaceChildren();
      const confirmedCount = Number(Boolean(list.primary)) + list.secondary.length;
      byId('status').textContent = confirmedCount
        ? `已确认 ${confirmedCount} 条 · 待审阅 ${list.drafts.length + [list.primary, ...list.secondary].filter(entry => entry?.draft).length} 条`
        : '确认前，大纲、论证和写作照常进行。';
      const suggestedMain = list.drafts.filter(entry => entry.draft?.suggested_role === 'primary');
      const groups = [['主创新', list.primary ? [list.primary] : []], ['副创新', list.secondary],
        ['主创新建议', suggestedMain], ['候选', list.drafts.filter(entry => entry.draft?.suggested_role !== 'primary')]];
      for (const [label, entries] of groups) {
        if (!entries.length) continue;
        host.append(element('h3', label));
        for (const entry of entries) {
          const title = entry.active?.claim || entry.draft?.claim || '未命名草稿';
          const node = button(title.slice(0, 64) + (entry.active ? ` · v${entry.active.version}` : ''), () => select(entry.point_id));
          node.setAttribute('aria-current', String(item?.point_id === entry.point_id));
          host.append(node);
        }
      }
      if (!host.childElementCount) host.append(element('p', '这篇论文还没有创新点。'));
    }

    function readOnlyBody(body) {
      const content = element('div');
      const claim = element('p', body.claim);
      claim.className = 'innovation-claim';
      content.append(claim);
      for (const [label, value] of [['相对已有工作', body.difference], ['适用范围', body.scope]]) {
        if (value) content.append(element('h3', label), element('p', value));
      }
      renderSource(content, body);
      if (body.support.length) {
        content.append(element('h3', '工作支撑与模块关联'), renderSupport(body.support));
      }
      return content;
    }

    const kindLabels = {work: '资源待办', outline: '章节大纲', logic: '论证图', result: '结果数据', asset: '图像'};

    function renderSupport(support) {
      const list = element('ul');
      list.className = 'innovation-support';
      for (const work of support) {
        const row = element('li');
        row.append(element('strong', work.description));
        if (work.expected_output) row.append(element('p', '预期产物 · ' + work.expected_output));
        if (!work.targets?.length) row.append(element('p', '待关联实际工作或产物'));
        for (const target of work.targets || []) {
          const label = target.label || target.id;
          const status = { done: '已完成', pending: '待处理', historical: '引用历史版本', unversioned: '旧记录未固定版本', gap: '论证有缺口', conflict: '论证有冲突' }[target.status] || '已关联';
          const line = element('p');
          const version = ['outline', 'logic'].includes(target.kind) ? ' · v' + target.version : '';
          const meta = element('small', kindLabels[target.kind] + version + ' · ' + status);
          line.append(target.url ? link(label, target.url) : element('span', label), meta);
          row.append(line);
        }
        list.append(row);
      }
      return list;
    }

    function renderSource(host, body) {
      if (!body.source) return;
      const details = element('details');
      const source = body.source;
      details.append(element('summary', body.source_status && body.source_status !== 'current' ? '来源已变化，需重新定位' : '查看原文来源'),
        element('p', `${source.location} · 版本 ${source.version}`), element('blockquote', source.excerpt));
      host.append(details);
    }

    function textarea(label, value, limit = 4000) {
      const wrapper = element('label', label);
      const input = element('textarea');
      input.rows = 2;
      input.maxLength = limit;
      input.value = value || '';
      wrapper.append(input);
      return [wrapper, input];
    }

    function editor(host, entry, body) {
      dirty = false;
      const form = element('form');
      const claim = textarea('创新主张', body.claim);
      const difference = textarea('相对已有工作的差异', body.difference);
      const scope = textarea('适用范围', body.scope);
      form.append(claim[0], difference[0], scope[0]);
      renderSource(form, body);
      const keepSource = element('input');
      keepSource.type = 'checkbox';
      if (body.module_review_required) form.append(element('p', body.review_reason));
      if (body.module_review_required || (body.source && body.source_status !== 'current' && body.source_status)) {
        const label = element('label');
        label.append(keepSource, document.createTextNode(' 以作者录入的主张保存'));
        form.append(label);
      }
      const work = element('div');
      const supportRows = [];
      const addSupport = (item = { refs: [] }) => {
        if (supportRows.length >= 25) return;
        const group = element('fieldset');
        const description = textarea('需要做什么', item.description, 1200);
        const expected = textarea('预期产物', item.expected_output, 1200);
        const select = element('select');
        select.multiple = true;
        select.size = 3;
        const related = new Map(options.support.map(ref => [JSON.stringify([ref.kind, ref.id, ref.version]), ref]));
        for (const ref of item.refs) {
          const key = JSON.stringify([ref.kind, ref.id, ref.version]);
          if (!related.has(key)) related.set(key, ref);
        }
        for (const [key, ref] of related) {
          const option = new Option(`${kindLabels[ref.kind]} · ${ref.label || ref.id}`, key);
          option.selected = item.refs.some(ref => JSON.stringify([ref.kind, ref.id, ref.version]) === key);
          select.add(option);
        }
        const relationship = element('label', '关联已有工作、章节、证据或结果');
        relationship.append(select);
        const row = { description: description[1], expected: expected[1], select };
        group.append(element('legend', '支撑工作'), description[0], expected[0], relationship,
          button('移除这一项', () => { supportRows.splice(supportRows.indexOf(row), 1); group.remove(); dirty = true; }));
        supportRows.push(row);
        work.append(group);
      };
      if (body.support.length) {
        const review = element('details');
        review.append(element('summary', '查看工作支撑与模块关联'), renderSupport(body.support));
        form.append(review);
      }
      body.support.forEach(addSupport);
      const confirm = entry?.draft && button('确认此版本', () => {
        if (dirty) { notice('请先保存更新后的草稿，再确认。'); return; }
        run(() => mutate('confirm', entry));
      }, true);
      const actions = element('div');
      actions.className = 'actions';
      const save = element('button', '保存草稿');
      save.type = 'submit';
      actions.append(save);
      if (confirm) {
        confirm.disabled = !entry.draft.claim.trim() || body.module_review_required || ['changed', 'unavailable'].includes(body.source_status);
        actions.append(confirm);
      }
      form.append(work, button('添加支撑工作', () => { addSupport(); dirty = true; }), actions);
      form.addEventListener('input', () => { dirty = true; });
      form.addEventListener('submit', event => {
        event.preventDefault();
        run(() => mutate(entry ? 'save_draft' : 'create_draft', entry, {
          claim: claim[1].value.trim(), difference: difference[1].value.trim(), scope: scope[1].value.trim(),
          support: supportRows.filter(row => row.description.value.trim()).map(row => ({
            description: row.description.value.trim(), expected_output: row.expected.value.trim(),
            refs: Array.from(row.select.selectedOptions, choice => {
              const [kind, id, version] = JSON.parse(choice.value);
              return { kind, id, version };
            })
          }))
        }, keepSource.checked));
      });
      host.append(form);
      claim[1].focus({preventScroll: true});
    }

    function renderDetail() {
      const host = byId('detail');
      host.replaceChildren();
      if (!item) {
        const empty = element('div');
        empty.className = 'innovation-empty';
        empty.append(element('h2', '把论文的核心贡献定下来'),
          element('p', onAsk ? '让 Agent 从本论文的稿件或研究方案梳理创新点，核对来源和需要补充的支撑。'
            : '可以从现有材料提取候选，也可以直接录入待验证的研究主张。'));
        host.append(empty);
        return;
      }
      const title = item.role === 'primary' ? '主创新' : item.role === 'secondary' ? '副创新' : '候选';
      host.append(element('h2', item.selected ? `${title} · v${item.selected.version}` : title));
      if (!item.active && item.draft?.suggested_role) {
        const suggested = element('p', item.draft.suggested_role === 'primary' ? 'Agent 建议作为主创新。' : 'Agent 建议作为副创新。');
        suggested.className = 'innovation-quiet';
        host.append(suggested);
      }
      if (item.selected) host.append(readOnlyBody(item.selected));
      if (!options.read_only && !selectedVersion) {
        if (item.draft) {
          host.append(element('h3', item.active ? '修订草稿' : '待确认草稿'));
          editor(host, item, item.draft);
        } else if (item.active) {
          const actions = element('div');
          actions.className = 'actions';
          actions.append(button('起草修订', () => {
            actions.remove();
            editor(host, item, item.active);
          }));
          if (item.role === 'secondary') actions.append(button('设为主创新', () => run(() => mutate('set_primary', item))));
          host.append(actions);
        }
      }
      if (item.history.length) {
        const history = element('details');
        history.append(element('summary', '版本历史'));
        const entries = element('ul');
        for (const entry of item.history) {
          const row = element('li');
          row.append(versionLink(`v${entry.version}`, item.point_id, entry.version));
          entries.append(row);
        }
        history.append(entries);
        if (selectedVersion) history.append(versionLink('返回当前版本', item.point_id));
        host.append(history);
      }
      const usages = selectedVersion ? item.usages.filter(ref => ref.version === Number(selectedVersion)) : item.usages;
      if (usages.length) {
        const usage = element('details');
        usage.open = true;
        usage.append(element('summary', '下游引用'));
        const entries = element('ul');
        for (const ref of usages) {
          const row = element('li');
          const label = `${ref.label} · 创新点 v${ref.version}${ref.needs_review ? ' · 待复核' : ''}`;
          row.append(ref.url ? link(label, ref.url) : element('span', label));
          if (ref.version_url) row.append(document.createTextNode(' · '), link('版本记录', ref.version_url));
          entries.append(row);
        }
        usage.append(entries);
        host.append(usage);
      } else if (item.selected) {
        const empty = element('p', '大纲、论证、写作或结果任务采用此主张后，会在这里显示所引用的版本。');
        empty.className = 'innovation-quiet';
        host.append(element('h3', '下游引用'), empty);
      }
    }

    async function open(id, version, notifySelection = true) {
      const sequence = ++detailSequence;
      try {
        const next = await call(`${root}/${encodeURIComponent(id)}${version ? '?version=' + encodeURIComponent(version) : ''}`);
        if (sequence !== detailSequence) return;
        selectedVersion = version || null;
        item = next;
        dirty = false;
        const standalone = byId('standalone');
        if (standalone) standalone.href = route(id, version);
        notice('');
        if (notifySelection) onSelect?.(id, version);
        renderList();
        renderDetail();
      } catch (error) {
        if (sequence === detailSequence) notice(error.message);
      }
    }

    function select(id, version) {
      if (busy || (dirty && !window.confirm('放弃未保存的创新点编辑并切换记录？'))) return;
      open(id, version);
    }

    async function mutate(action, entry, body, detachSource = false) {
      let result;
      try {
        result = await call(root + '/commands', { request_id: crypto.randomUUID(), action,
          point_id: entry?.point_id, draft_revision: entry?.draft_revision, active_revision: list.active_revision,
          ...(body && { body, detach_source: detachSource }) });
      } catch (error) {
        if (entry && ['innovation_draft_stale', 'innovation_set_stale'].includes(error.code)) {
          await compareConflict(entry);
        }
        throw error;
      }
      list = await call(root);
      await open(result.point_id);
      notice({ create_draft: '草稿已保存。', save_draft: '草稿已保存。', confirm: '创新点已确认。', set_primary: '主创新已更新。' }[action]);
      onChange?.(action);
    }

    async function compareConflict(entry) {
      const [latest, current] = await Promise.all([
        call(root + '/' + encodeURIComponent(entry.point_id)), call(root)
      ]);
      if (item?.point_id !== entry.point_id) return;
      host.querySelector('.revision-conflict')?.remove();
      const box = element('details');
      box.className = 'revision-conflict';
      box.open = true;
      box.append(element('summary', '对照当前版本'), element('blockquote', latest.draft?.claim || latest.active?.claim || ''));
      if (latest.draft_revision === entry.draft_revision || dirty) {
        box.append(button('用当前版本作为基线', () => {
          entry.draft_revision = latest.draft_revision;
          list = current;
          renderList();
          box.remove();
          notice('已对齐版本，请复核当前编辑后重新提交。');
        }));
      } else {
        box.append(button('打开新版草稿', () => { list = current; open(entry.point_id); }));
      }
      byId('detail').insertBefore(box, byId('detail').children[1] || null);
    }

    async function previewSource() {
      const source = options.sources[Number(byId('source').value)];
      if (!source) return;
      const result = await call(root + '/extractions/preview', { kind: source.kind, id: source.id });
      const host = byId('extraction');
      host.replaceChildren();
      if (!result.candidates.length) { host.append(element('p', '这份材料中没有可定位的候选，可手工录入。')); return; }
      for (const candidate of result.candidates) {
        const section = element('fieldset');
        section.append(element('legend', candidate.source.location), element('blockquote', candidate.claim));
        const adopt = mode => run(async () => {
          if (dirty) { notice('请先保存正在编辑的草稿。'); return; }
          const saved = await call(root + '/extractions', { request_id: crypto.randomUUID(),
            kind: result.kind, id: result.id, fingerprint: result.fingerprint, keys: [candidate.key],
            ...(mode === 'relocate' && { point_id: item.point_id, draft_revision: item.draft_revision }) });
          list = await call(root);
          await open(saved.point_ids[0]);
          notice(mode === 'relocate' ? '原文来源已重新定位。' : '已加入候选，请审阅后确认。');
        });
        section.append(button('作为候选', () => adopt('create')));
        if (item?.draft?.source) section.append(button('作为当前草稿的来源', () => adopt('relocate')));
        host.append(section);
      }
    }

    async function initialize() {
      if (!project) { notice('请先选择要查看的论文。'); return; }
      notice('正在加载创新点…');
      const [summary, choices] = await Promise.all([call(root), call(root + '/options')]);
      list = summary;
      renderOptions(choices);
      const toolbar = byId('toolbar');
      if (onAsk && !options.read_only) toolbar.append(button('让 Agent 梳理', () => onAsk(ask), true));
      if (onAsk) toolbar.append(button('让 Agent 核对结构', () => onAsk(audit)));
      if (!options.read_only) toolbar.append(button('新建草稿', () => {
        if (busy) return;
        if (dirty && !window.confirm('新建草稿并放弃未保存的编辑？')) return;
        detailSequence++;
        item = null;
        selectedVersion = null;
        const standalone = byId('standalone');
        if (standalone) standalone.href = route();
        onSelect?.();
        renderList();
        const detail = byId('detail');
        detail.replaceChildren(element('h2', '新建草稿'));
        editor(detail, null, { support: [] });
      }));
      if (embedded) {
        const standalone = link('独立页', route());
        standalone.className = 'innovation-standalone-link';
        standalone.dataset.innovation = 'standalone';
        standalone.target = '_blank';
        standalone.rel = 'noopener';
        toolbar.append(standalone);
      }
      byId('source-preview').addEventListener('click', () => run(previewSource));
      renderList();
      renderDetail();
      notice(options.read_only ? '这篇论文当前为只读，可查看版本与来源。' : '');
    }

    function renderOptions(choices) {
      const select = byId('source');
      const selected = options.sources[Number(select.value)];
      Object.assign(options, choices);
      select.replaceChildren(...options.sources.map((source, index) => new Option(source.label, String(index))));
      const index = selected ? options.sources.findIndex(source => source.kind === selected.kind && source.id === selected.id) : -1;
      if (index >= 0) select.value = String(index);
      byId('extract').hidden = options.read_only;
      byId('source-preview').disabled = !options.sources.length;
    }

    return {
      isDirty: () => dirty,
      async show(id, version) {
        try {
          const fresh = !initialized;
          initialized ||= initialize().catch(error => { initialized = null; throw error; });
          await initialized;
          if (!project || busy) return;
          if (!fresh) {
            const [current, choices] = await Promise.all([call(root), call(root + '/options')]);
            if (busy) return;
            list = current;
            renderOptions(choices);
            renderList();
          }
          if (dirty) {
            if (!id || (id === item?.point_id && String(version || '') === String(selectedVersion || ''))) return;
            if (!window.confirm('放弃未保存的创新点编辑并切换记录？')) {
              onSelect?.(item?.point_id, selectedVersion);
              return;
            }
          }
          const recommended = list.drafts.find(entry => entry.draft?.suggested_role === 'primary');
          const target = id || item?.point_id || list.primary?.point_id || recommended?.point_id || list.drafts[0]?.point_id;
          if (target) await open(target, version);
        } catch (error) {
          notice(error.message);
        }
      }
    };
  }

  window.paperpilotInnovations = { mount, ask, audit, conversationPath, conversationUrl };
  const standalone = document.getElementById('standaloneInnovations');
  if (!standalone) return;
  const params = new URLSearchParams(location.search);
  const project = params.get('project');
  document.getElementById('back').href = project ? '/?' + new URLSearchParams({project}) + '#chat' : '/#chat';
  const module = mount(standalone, {
    project, embedded: false,
    onAsk(instruction) {
      const target = new URLSearchParams({project, topic: 'paper', innovation: instruction === audit ? 'audit' : 'propose'});
      window.open('/?' + target + '#chat', '_blank', 'noopener');
    },
    onSelect(id, version) {
      history.replaceState(null, '', pointUrl(project, id, version));
    },
  });
  document.getElementById('back').addEventListener('click', event => {
    if (module.isDirty() && !window.confirm('返回论文并放弃未保存的创新点编辑？')) event.preventDefault();
  });
  module.show(params.get('point'), params.get('version'));
  fetch('/api/projects').then(response => response.json()).then(result => {
    const select = document.getElementById('paper');
    select.add(new Option('选择论文', ''));
    for (const paper of result.projects || result) select.add(new Option(paper.name, paper.id));
    select.value = project || '';
    select.addEventListener('change', () => {
      if (module.isDirty() && !window.confirm('切换论文并放弃未保存的编辑？')) { select.value = project; return; }
      if (select.value) location.assign(pointUrl(select.value));
    });
  }).catch(() => { document.getElementById('paper').disabled = true; });
})();
